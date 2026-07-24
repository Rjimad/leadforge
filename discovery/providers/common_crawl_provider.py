"""Common Crawl provider for discovery.

This provider uses the Common Crawl Index API to discover websites.
Common Crawl is a free, open repository of web crawl data.
"""

from __future__ import annotations

import asyncio
import logging
import re
from typing import Any

from discovery.models import Lead
from discovery.providers.base import BaseDiscoveryProvider
from discovery.providers.rate_limiter import RateLimiter, ProviderError, retry_on_failure

logger = logging.getLogger(__name__)


class CommonCrawlProvider(BaseDiscoveryProvider):
    """Discovers leads using Common Crawl Index API.

    Common Crawl provides free access to web crawl data.
    This provider queries the index to find websites matching specific criteria.
    """

    name = "common_crawl"
    description = "Discovers leads using Common Crawl Index API (free, no API key required)"

    # Common Crawl Index API endpoint
    API_ENDPOINT = "https://index.commoncrawl.org/CC-MAIN-2024-10-index"

    # Common Crawl is free but has rate limits
    # Be respectful: limit to 5 requests per second
    DEFAULT_RATE_LIMIT = 300  # requests per minute

    # Recent Common Crawl indices
    RECENT_INDICES = [
        "CC-MAIN-2024-10",
        "CC-MAIN-2024-06",
        "CC-MAIN-2024-05",
        "CC-MAIN-2024-03",
        "CC-MAIN-2023-50",
    ]

    def __init__(self, rate_limit: int | None = None) -> None:
        """Initialize Common Crawl provider.

        Args:
            rate_limit: Maximum requests per minute.
        """
        self.rate_limiter = RateLimiter(
            requests_per_minute=rate_limit or self.DEFAULT_RATE_LIMIT
        )

    async def discover(self, **kwargs: Any) -> list[Lead]:
        """Discover leads using Common Crawl.

        Args:
            **kwargs: Must include 'query' parameter. Optional: 'country', 'language',
                      'niche', 'keywords', 'max_results' (default 50).

        Returns:
            List of discovered leads.
        """
        query = kwargs.get("query")
        if not query:
            raise ValueError("query is required for Common Crawl provider")

        country = kwargs.get("country", "")
        language = kwargs.get("language", "")
        niche = kwargs.get("niche", "")
        keywords = kwargs.get("keywords", "")
        max_results = kwargs.get("max_results", 50)

        # Build search query
        search_query = self._build_search_query(query, country, language, niche, keywords)

        logger.info(f"Common Crawl: searching for '{search_query}'")

        # Try recent indices
        all_leads: list[Lead] = []
        seen_domains: set[str] = set()

        for index in self.RECENT_INDICES[:3]:  # Try top 3 most recent
            try:
                results = await self._search(index, search_query, max_results // 3)
                leads = self._results_to_leads(results, niche, country, language)

                # Deduplicate across indices
                for lead in leads:
                    domain = self._normalize_domain(lead.website)
                    if domain not in seen_domains:
                        seen_domains.add(domain)
                        all_leads.append(lead)

                if len(all_leads) >= max_results:
                    break

            except Exception as e:
                logger.warning(f"Common Crawl index {index} failed: {e}")
                continue

        logger.info(f"Common Crawl: discovered {len(all_leads)} leads")
        return all_leads[:max_results]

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

        # Add Shopify-specific terms
        parts.append("shopify")

        return " ".join(parts)

    @retry_on_failure(max_attempts=3, min_wait=2.0, max_wait=15.0)
    async def _search(self, index: str, query: str, max_results: int) -> list[dict[str, Any]]:
        """Search Common Crawl index.

        Args:
            index: Common Crawl index name.
            query: Search query.
            max_results: Maximum results to return.

        Returns:
            List of search result dictionaries.

        Raises:
            ProviderError: If search fails.
            ProviderTimeoutError: If request times out.
        """
        import aiohttp

        await self.rate_limiter.acquire()

        # Common Crawl uses URL-encoded queries
        # The query format is: url:.*keyword.*
        encoded_query = f"url:.*{re.escape(query)}.*"

        params = {
            "url": encoded_query,
            "output": "json",
            "limit": min(max_results, 100),
        }

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f"https://index.commoncrawl.org/{index}-index",
                    params=params,
                    timeout=aiohttp.ClientTimeout(total=60),
                ) as response:
                    if response.status == 429:
                        raise ProviderError(
                            "Common Crawl rate limit exceeded",
                            self.name,
                        )

                    if response.status != 200:
                        raise ProviderError(
                            f"Common Crawl API returned status {response.status}",
                            self.name,
                        )

                    text = await response.text()
                    if not text.strip():
                        return []

                    # Parse JSON lines format
                    results = []
                    for line in text.strip().split("\n"):
                        line = line.strip()
                        if not line:
                            continue
                        try:
                            import json
                            data = json.loads(line)
                            results.append(data)
                        except json.JSONDecodeError:
                            continue

                    return results

        except asyncio.TimeoutError:
            raise ProviderError(
                f"Common Crawl request timed out for index {index}",
                self.name,
            )
        except aiohttp.ClientError as e:
            raise ProviderError(f"HTTP client error: {e}", self.name, e)

    def _results_to_leads(
        self,
        results: list[dict[str, Any]],
        niche: str = "",
        country: str = "",
        language: str = "",
    ) -> list[Lead]:
        """Convert Common Crawl results to leads.

        Args:
            results: Common Crawl search results.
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

            # Extract store name from domain
            store_name = self._extract_store_name(domain)

            lead = Lead(
                store_name=store_name,
                website=f"https://{url}" if not url.startswith("http") else url,
                country=country.upper() if country else None,
                language=language.lower() if language else None,
                niche=niche or None,
                discovery_source="common_crawl",
                raw_data={
                    "index": result.get("index", ""),
                    "timestamp": result.get("timestamp", ""),
                    "source": "common_crawl",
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
