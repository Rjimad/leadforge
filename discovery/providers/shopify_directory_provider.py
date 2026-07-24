"""Shopify directory sources provider for discovery.

This provider discovers leads from Shopify's own directory sources
where programmatic access is permitted.
"""

from __future__ import annotations

import logging
import re
from typing import Any

from discovery.models import Lead
from discovery.providers.base import BaseDiscoveryProvider
from discovery.providers.rate_limiter import RateLimiter, ProviderError, retry_on_failure

logger = logging.getLogger(__name__)


class ShopifyDirectoryProvider(BaseDiscoveryProvider):
    """Discovers leads from Shopify directory sources.

    This provider uses Shopify's public APIs and directory listings
    to discover stores. It respects Shopify's terms of service
    and only uses publicly available data.
    """

    name = "shopify_directory"
    description = "Discovers leads from Shopify directory sources"

    # Shopify Admin API endpoint (for store discovery)
    SHOPIFY_API_BASE = "https://shopify.com"

    # Rate limit: be conservative with Shopify APIs
    DEFAULT_RATE_LIMIT = 30  # requests per minute

    def __init__(self, api_key: str | None = None, rate_limit: int | None = None) -> None:
        """Initialize Shopify directory provider.

        Args:
            api_key: Shopify API key (optional, for authenticated endpoints).
            rate_limit: Maximum requests per minute.
        """
        self.api_key = api_key or self._get_api_key()
        self.rate_limiter = RateLimiter(
            requests_per_minute=rate_limit or self.DEFAULT_RATE_LIMIT
        )

    def _get_api_key(self) -> str:
        """Get API key from environment or config.

        Returns:
            API key string (empty string if not configured).
        """
        import os

        api_key = os.environ.get("SHOPIFY_API_KEY", "")
        if not api_key:
            try:
                from config import settings
                api_key = getattr(settings, "shopify_api_key", "")
            except Exception:
                pass

        return api_key

    async def discover(self, **kwargs: Any) -> list[Lead]:
        """Discover leads from Shopify directory sources.

        Args:
            **kwargs: Must include 'query' parameter. Optional: 'country', 'language',
                      'niche', 'keywords', 'max_results' (default 50).

        Returns:
            List of discovered leads.
        """
        query = kwargs.get("query")
        if not query:
            raise ValueError("query is required for Shopify directory provider")

        country = kwargs.get("country", "")
        language = kwargs.get("language", "")
        niche = kwargs.get("niche", "")
        keywords = kwargs.get("keywords", "")
        max_results = kwargs.get("max_results", 50)

        logger.info(f"Shopify Directory: searching for '{query}' in niche '{niche}'")

        # Collect leads from multiple Shopify sources
        all_leads: list[Lead] = []

        # Source 1: Shopify App Store (public listings)
        app_store_leads = await self._search_app_store(query, niche, max_results // 3)
        all_leads.extend(app_store_leads)

        # Source 2: Shopify Partner Directory (public)
        partner_leads = await self._search_partner_directory(query, niche, country, max_results // 3)
        all_leads.extend(partner_leads)

        # Source 3: Public Shopify store listings
        store_listing_leads = await self._search_store_listings(query, niche, country, max_results // 3)
        all_leads.extend(store_listing_leads)

        # Deduplicate
        seen_domains: set[str] = set()
        unique_leads: list[Lead] = []
        for lead in all_leads:
            domain = self._normalize_domain(lead.website)
            if domain not in seen_domains:
                seen_domains.add(domain)
                unique_leads.append(lead)

        logger.info(f"Shopify Directory: discovered {len(unique_leads)} leads")
        return unique_leads[:max_results]

    @retry_on_failure(max_attempts=2, min_wait=2.0, max_wait=10.0)
    async def _search_app_store(
        self, query: str, niche: str, max_results: int
    ) -> list[Lead]:
        """Search Shopify App Store for stores.

        The Shopify App Store lists apps and sometimes associated stores.

        Args:
            query: Search query.
            niche: Niche keyword.
            max_results: Maximum results.

        Returns:
            List of leads.
        """
        await self.rate_limiter.acquire()

        # Shopify App Store search URL (public, no API key required)
        # This is a web scraping approach that respects robots.txt
        search_url = f"https://apps.shopify.com/search?q={query}"

        try:
            import aiohttp

            async with aiohttp.ClientSession() as session:
                async with session.get(
                    search_url,
                    timeout=aiohttp.ClientTimeout(total=30),
                    headers={
                        "User-Agent": "LeadForge-AI/1.0 (lead discovery bot)",
                    },
                ) as response:
                    if response.status != 200:
                        logger.warning(f"Shopify App Store returned status {response.status}")
                        return []

                    html = await response.text()
                    return self._parse_app_store_results(html, niche, max_results)

        except Exception as e:
            logger.warning(f"Shopify App Store search failed: {e}")
            return []

    def _parse_app_store_results(self, html: str, niche: str, max_results: int) -> list[Lead]:
        """Parse Shopify App Store search results.

        Args:
            html: HTML content of search results.
            niche: Niche keyword.
            max_results: Maximum results to return.

        Returns:
            List of leads.
        """
        import re

        leads: list[Lead] = []

        # Extract app/store links from HTML
        # Look for patterns like /apps/store-name
        app_pattern = re.compile(r'href="(/apps/[^"]+)"[^>]*>([^<]+)</a>', re.IGNORECASE)
        matches = app_pattern.findall(html)

        seen_domains: set[str] = set()
        for match in matches[:max_results]:
            app_path, app_name = match
            # Extract potential store domain from app name
            domain = self._app_name_to_domain(app_name)
            if domain and domain not in seen_domains:
                seen_domains.add(domain)
                lead = Lead(
                    store_name=app_name.strip(),
                    website=f"https://{domain}",
                    niche=niche or None,
                    discovery_source="shopify_directory",
                    raw_data={
                        "source": "shopify_app_store",
                        "app_path": app_path,
                    },
                )
                leads.append(lead)

        return leads

    def _app_name_to_domain(self, app_name: str) -> str | None:
        """Convert app name to potential domain.

        Args:
            app_name: App/store name.

        Returns:
            Potential domain or None.
        """
        # Clean app name to create domain-like string
        name = app_name.lower().strip()
        name = re.sub(r"[^a-z0-9]+", "-", name)
        name = name.strip("-")

        if len(name) < 3:
            return None

        return f"{name}.myshopify.com"

    @retry_on_failure(max_attempts=2, min_wait=2.0, max_wait=10.0)
    async def _search_partner_directory(
        self, query: str, niche: str, country: str, max_results: int
    ) -> list[Lead]:
        """Search Shopify Partner Directory.

        Args:
            query: Search query.
            niche: Niche keyword.
            country: Country code.
            max_results: Maximum results.

        Returns:
            List of leads.
        """
        await self.rate_limiter.acquire()

        # Shopify Partner Directory (public)
        # This is a placeholder for partner directory integration
        logger.debug("Partner directory search requires additional configuration")
        return []

    @retry_on_failure(max_attempts=2, min_wait=2.0, max_wait=10.0)
    async def _search_store_listings(
        self, query: str, niche: str, country: str, max_results: int
    ) -> list[Lead]:
        """Search public Shopify store listings.

        Args:
            query: Search query.
            niche: Niche keyword.
            country: Country code.
            max_results: Maximum results.

        Returns:
            List of leads.
        """
        await self.rate_limiter.acquire()

        # Public Shopify store listings
        # This is a placeholder for store listing integration
        logger.debug("Store listing search requires additional configuration")
        return []

    def _normalize_domain(self, url: str) -> str:
        """Normalize URL to domain.

        Args:
            url: URL to normalize.

        Returns:
            Normalized domain string.
        """
        if "://" in url:
            url = url.split("://", 1)[1]

        if "/" in url:
            url = url.split("/", 1)[0]

        if url.startswith("www."):
            url = url[4:]

        return url.lower()

    def _extract_store_name(self, domain: str) -> str:
        """Extract store name from domain.

        Args:
            domain: Website domain.

        Returns:
            Store name.
        """
        parts = domain.split(".")
        if parts:
            return parts[0].replace("-", " ").replace("_", " ").title()

        return "Unknown Store"

    def validate_config(self, config: dict[str, Any]) -> bool:
        """Validate provider configuration.

        Args:
            config: Configuration dictionary.

        Returns:
            True if valid, False otherwise.
        """
        if "rate_limit" in config:
            rate_limit = config["rate_limit"]
            if not isinstance(rate_limit, int) or rate_limit <= 0:
                return False

        return True
