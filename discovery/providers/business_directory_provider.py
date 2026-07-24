"""Public business directories provider for discovery.

This provider discovers leads from public business directories
that permit programmatic access.
"""

from __future__ import annotations

import logging
from typing import Any

from discovery.models import Lead
from discovery.providers.base import BaseDiscoveryProvider
from discovery.providers.rate_limiter import RateLimiter, ProviderError, retry_on_failure

logger = logging.getLogger(__name__)


class BusinessDirectoryProvider(BaseDiscoveryProvider):
    """Discovers leads from public business directories.

    This provider uses publicly available business directory APIs
    and data sources to find potential Shopify stores.
    """

    name = "business_directory"
    description = "Discovers leads from public business directories"

    # Rate limit: be conservative with public APIs
    DEFAULT_RATE_LIMIT = 60  # requests per minute

    def __init__(self, rate_limit: int | None = None) -> None:
        """Initialize business directory provider.

        Args:
            rate_limit: Maximum requests per minute.
        """
        self.rate_limiter = RateLimiter(
            requests_per_minute=rate_limit or self.DEFAULT_RATE_LIMIT
        )

    async def discover(self, **kwargs: Any) -> list[Lead]:
        """Discover leads from business directories.

        Args:
            **kwargs: Must include 'query' parameter. Optional: 'country', 'language',
                      'niche', 'keywords', 'max_results' (default 50).

        Returns:
            List of discovered leads.
        """
        query = kwargs.get("query")
        if not query:
            raise ValueError("query is required for business directory provider")

        country = kwargs.get("country", "")
        language = kwargs.get("language", "")
        niche = kwargs.get("niche", "")
        keywords = kwargs.get("keywords", "")
        max_results = kwargs.get("max_results", 50)

        logger.info(f"Business Directory: searching for '{query}' in niche '{niche}'")

        # Collect leads from multiple directory sources
        all_leads: list[Lead] = []

        # Source 1: BuiltWith technology lookup (if API key available)
        builtwith_leads = await self._search_builtwith(query, niche, country, max_results // 3)
        all_leads.extend(builtwith_leads)

        # Source 2: Public directory listings
        directory_leads = await self._search_public_directories(query, niche, country, max_results // 3)
        all_leads.extend(directory_leads)

        # Source 3: Store-specific directories
        store_dir_leads = await self._search_store_directories(query, niche, country, max_results // 3)
        all_leads.extend(store_dir_leads)

        # Deduplicate
        seen_domains: set[str] = set()
        unique_leads: list[Lead] = []
        for lead in all_leads:
            domain = self._normalize_domain(lead.website)
            if domain not in seen_domains:
                seen_domains.add(domain)
                unique_leads.append(lead)

        logger.info(f"Business Directory: discovered {len(unique_leads)} leads")
        return unique_leads[:max_results]

    @retry_on_failure(max_attempts=2, min_wait=2.0, max_wait=10.0)
    async def _search_builtwith(
        self, query: str, niche: str, country: str, max_results: int
    ) -> list[Lead]:
        """Search BuiltWith for Shopify stores.

        BuiltWith provides technology lookup for websites.
        This can identify Shopify stores by their technology stack.

        Args:
            query: Search query.
            niche: Niche keyword.
            country: Country code.
            max_results: Maximum results.

        Returns:
            List of leads.
        """
        import os

        api_key = os.environ.get("BUILTWITH_API_KEY", "")
        if not api_key:
            logger.debug("BuiltWith API key not configured, skipping")
            return []

        await self.rate_limiter.acquire()

        # BuiltWith API endpoint for technology lookup
        url = f"https://api.builtwith.com/v21/api.json?KEY={api_key}&LOOKUP=shopify"

        try:
            import aiohttp

            async with aiohttp.ClientSession() as session:
                async with session.get(
                    url,
                    timeout=aiohttp.ClientTimeout(total=30),
                ) as response:
                    if response.status != 200:
                        logger.warning(f"BuiltWith API returned status {response.status}")
                        return []

                    data = await response.json()
                    leads = []

                    if "Results" in data:
                        for result in data["Results"][:max_results]:
                            domain = result.get("Domain", "")
                            if not domain:
                                continue

                            lead = Lead(
                                store_name=self._extract_store_name(domain),
                                website=f"https://{domain}",
                                country=country.upper() if country else None,
                                niche=niche or None,
                                discovery_source="business_directory",
                                raw_data={
                                    "directory": "builtwith",
                                    "technology": "shopify",
                                },
                            )
                            leads.append(lead)

                    return leads

        except Exception as e:
            logger.warning(f"BuiltWith search failed: {e}")
            return []

    @retry_on_failure(max_attempts=2, min_wait=2.0, max_wait=10.0)
    async def _search_public_directories(
        self, query: str, niche: str, country: str, max_results: int
    ) -> list[Lead]:
        """Search public business directories.

        Args:
            query: Search query.
            niche: Niche keyword.
            country: Country code.
            max_results: Maximum results.

        Returns:
            List of leads.
        """
        await self.rate_limiter.acquire()

        # This is a placeholder for public directory integration
        # In a real implementation, this would integrate with:
        # - Yelp API
        # - Yellow Pages API
        # - Google Places API
        # - Other public business directories

        # For now, return empty list as these require API keys
        logger.debug("Public directory search requires API configuration")
        return []

    @retry_on_failure(max_attempts=2, min_wait=2.0, max_wait=10.0)
    async def _search_store_directories(
        self, query: str, niche: str, country: str, max_results: int
    ) -> list[Lead]:
        """Search store-specific directories.

        Args:
            query: Search query.
            niche: Niche keyword.
            country: Country code.
            max_results: Maximum results.

        Returns:
            List of leads.
        """
        await self.rate_limiter.acquire()

        # This is a placeholder for store directory integration
        # In a real implementation, this would integrate with:
        # - Shopify App Store
        # - Store listing sites
        # - E-commerce directories

        # For now, return empty list
        logger.debug("Store directory search requires API configuration")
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
