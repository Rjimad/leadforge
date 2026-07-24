"""Search provider for discovery."""

from __future__ import annotations

from typing import Any

from discovery.models import Lead
from discovery.providers.base import BaseDiscoveryProvider


class SearchProvider(BaseDiscoveryProvider):
    """Discovers leads from search engines.

    This is an interface-only implementation.
    Do NOT scrape Google directly.
    """

    name = "search"
    description = "Discovers leads from search engines (interface only)"

    def __init__(self) -> None:
        """Initialize search provider."""
        pass

    async def discover(self, **kwargs: Any) -> list[Lead]:
        """Discover leads from search engines.

        Args:
            **kwargs: Must include 'query' parameter.

        Returns:
            List of discovered leads (empty for interface-only implementation).
        """
        query = kwargs.get("query")
        if not query:
            raise ValueError("query is required for search provider")

        # This is an interface-only implementation
        # In a real implementation, this would use a search API
        # (e.g., Google Custom Search API, Bing API, etc.)
        # Never scrape Google directly

        return []
