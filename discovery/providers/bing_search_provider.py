"""Bing Search provider for discovery."""

from __future__ import annotations

import asyncio
import logging
import re
from typing import Any

from discovery.models import Lead
from discovery.providers.base import BaseDiscoveryProvider
from discovery.providers.rate_limiter import RateLimiter, RateLimitError, ProviderError, ProviderTimeoutError, AuthenticationError, retry_on_failure

logger = logging.getLogger(__name__)


class BingSearchProvider(BaseDiscoveryProvider):
    """Discovers leads using Bing Web Search API."""

    name = "bing_search"
    description = "Discovers leads using Bing Web Search API"

    # Bing Web Search API endpoint
    API_ENDPOINT = "https://api.bing.microsoft.com/v7.0/search"

    # Default rate limit: 1000 requests per month for free tier
    # Conservative limit: 3 requests per second
    DEFAULT_RATE_LIMIT = 180  # requests per minute

    def __init__(self, api_key: str | None = None, rate_limit: int | None = None) -> None:
        """Initialize Bing Search provider.

        Args:
            api_key: Bing Search API key. If None, reads from environment.
            rate_limit: Maximum requests per minute.
        """
        self.api_key = api_key or self._get_api_key()
        self.rate_limiter = RateLimiter(
            requests_per_minute=rate_limit or self.DEFAULT_RATE_LIMIT
        )
        self._validate_config()

    def _get_api_key(self) -> str:
        """Get API key from environment or config.

        Returns:
            API key string.

        Raises:
            ValueError: If API key is not configured.
        """
        import os

        api_key = os.environ.get("BING_SEARCH_API_KEY", "")
        if not api_key:
            try:
                from config import settings
                api_key = getattr(settings, "bing_search_api_key", "")
            except Exception:
                pass

        if not api_key:
            raise ValueError(
                "BING_SEARCH_API_KEY environment variable or "
                "bing_search_api_key config setting is required"
            )

        return api_key

    def _validate_config(self) -> None:
        """Validate provider configuration.

        Raises:
            ValueError: If configuration is invalid.
        """
        if not self.api_key:
            raise ValueError("Bing Search API key is required")

    async def discover(self, **kwargs: Any) -> list[Lead]:
        """Discover leads using Bing Search.

        Args:
            **kwargs: Must include 'query' parameter. Optional: 'country', 'language',
                      'niche', 'keywords', 'max_results' (default 50).

        Returns:
            List of discovered leads.
        """
        query = kwargs.get("query")
        if not query:
            raise ValueError("query is required for Bing Search provider")

        country = kwargs.get("country", "")
        language = kwargs.get("language", "")
        niche = kwargs.get("niche", "")
        keywords = kwargs.get("keywords", "")
        max_results = kwargs.get("max_results", 50)

        # Build search query
        search_query = self._build_search_query(query, country, language, niche, keywords)

        logger.info(f"Bing Search: searching for '{search_query}'")

        # Perform search
        results = await self._search(search_query, max_results)

        # Convert to leads
        leads = self._results_to_leads(results, niche, country, language)

        logger.info(f"Bing Search: discovered {len(leads)} leads")
        return leads

    def _build_search_query(
        self,
        query: str,
        country: str = "",
        language: str = "",
        niche: str = "",
        keywords: str = "",
    ) -> str:
        """Build search query from parameters.

        Args:
            query: Base query.
            country: Country code.
            language: Language code.
            niche: Niche keyword.
            keywords: Additional keywords.

        Returns:
            Formatted search query.
        """
        parts = [query]

        if niche:
            parts.append(niche)

        if keywords:
            parts.append(keywords)

        # Add Shopify-specific terms to find Shopify stores
        parts.append("shopify")

        return " ".join(parts)

    @retry_on_failure(max_attempts=3, min_wait=1.0, max_wait=10.0)
    async def _search(self, query: str, max_results: int) -> list[dict[str, Any]]:
        """Perform Bing search.

        Args:
            query: Search query.
            max_results: Maximum number of results to return.

        Returns:
            List of search result dictionaries.

        Raises:
            RateLimitError: If rate limit is exceeded.
            AuthenticationError: If authentication fails.
            ProviderTimeoutError: If request times out.
        """
        import aiohttp

        await self.rate_limiter.acquire()

        headers = {
            "Ocp-Apim-Subscription-Key": self.api_key,
        }

        params = {
            "q": query,
            "count": min(max_results, 50),  # Bing max per request
            "offset": 0,
            "mkt": "en-US",
            "safeSearch": "Moderate",
        }

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    self.API_ENDPOINT,
                    headers=headers,
                    params=params,
                    timeout=aiohttp.ClientTimeout(total=30),
                ) as response:
                    if response.status == 429:
                        retry_after = response.headers.get("Retry-After")
                        wait_time = float(retry_after) if retry_after else 60.0
                        raise RateLimitError(
                            self.name, retry_after=wait_time
                        )

                    if response.status == 401:
                        raise AuthenticationError(
                            self.name, "Invalid API key"
                        )

                    if response.status != 200:
                        raise ProviderError(
                            f"Bing API returned status {response.status}",
                            self.name,
                        )

                    data = await response.json()

                    if "webPages" not in data or "value" not in data["webPages"]:
                        logger.warning("Bing API returned unexpected response format")
                        return []

                    return data["webPages"]["value"]

        except asyncio.TimeoutError:
            raise ProviderTimeoutError(self.name, 30.0)
        except aiohttp.ClientError as e:
            raise ProviderError(f"HTTP client error: {e}", self.name, e)

    def _results_to_leads(
        self,
        results: list[dict[str, Any]],
        niche: str = "",
        country: str = "",
        language: str = "",
    ) -> list[Lead]:
        """Convert search results to leads.

        Args:
            results: Search results from Bing API.
            niche: Niche keyword.
            country: Country code.
            language: Language code.

        Returns:
            List of Lead objects.
        """
        leads: list[Lead] = []
        seen_domains: set[str] = set()

        for result in results:
            url = result.get("url", "")
            if not url:
                continue

            # Normalize domain
            domain = self._normalize_domain(url)
            if domain in seen_domains:
                continue

            seen_domains.add(domain)

            # Extract store name from title or domain
            title = result.get("name", "")
            store_name = self._extract_store_name(title, domain)

            # Extract snippet for additional context
            snippet = result.get("snippet", "")

            lead = Lead(
                store_name=store_name,
                website=url,
                country=country.upper() if country else None,
                language=language.lower() if language else None,
                niche=niche or None,
                discovery_source="bing_search",
                raw_data={
                    "title": title,
                    "snippet": snippet,
                    "search_engine": "bing",
                },
            )

            leads.append(lead)

        return leads

    def _normalize_domain(self, url: str) -> str:
        """Normalize URL to domain.

        Args:
            url: URL to normalize.

        Returns:
            Normalized domain string.
        """
        # Remove protocol
        if "://" in url:
            url = url.split("://", 1)[1]

        # Remove path
        if "/" in url:
            url = url.split("/", 1)[0]

        # Remove www.
        if url.startswith("www."):
            url = url[4:]

        return url.lower()

    def _extract_store_name(self, title: str, domain: str) -> str:
        """Extract store name from title or domain.

        Args:
            title: Page title.
            domain: Website domain.

        Returns:
            Store name.
        """
        if title:
            # Clean up title
            name = title.strip()
            # Remove common suffixes
            for suffix in [" - Official Site", " | Official Website", " - Home"]:
                if name.endswith(suffix):
                    name = name[: -len(suffix)]
            return name[:100]  # Limit length

        # Fallback to domain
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
        if "api_key" in config and not config["api_key"]:
            return False

        if "rate_limit" in config:
            rate_limit = config["rate_limit"]
            if not isinstance(rate_limit, int) or rate_limit <= 0:
                return False

        return True
