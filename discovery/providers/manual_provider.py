"""Manual provider for discovery."""

from __future__ import annotations

from typing import Any

from discovery.models import Lead
from discovery.providers.base import BaseDiscoveryProvider


class ManualProvider(BaseDiscoveryProvider):
    """Discovers leads from manually provided URLs."""

    name = "manual"
    description = "Discovers leads from manually provided URLs"

    def __init__(self) -> None:
        """Initialize manual provider."""
        pass

    async def discover(self, **kwargs: Any) -> list[Lead]:
        """Discover leads from manually provided URLs.

        Args:
            **kwargs: Must include 'urls' parameter (list of URLs).

        Returns:
            List of discovered leads.
        """
        urls = kwargs.get("urls", [])
        if not urls:
            return []

        leads: list[Lead] = []

        for url in urls:
            lead = self._create_lead(url, kwargs)
            if lead:
                leads.append(lead)

        return leads

    def _create_lead(self, url: str, kwargs: dict[str, Any]) -> Lead | None:
        """Create a lead from a URL.

        Args:
            url: URL to create lead from.
            kwargs: Additional arguments.

        Returns:
            Lead instance or None if invalid.
        """
        if not url:
            return None

        # Ensure URL has protocol
        if not url.startswith(("http://", "https://")):
            url = f"https://{url}"

        # Extract store name from URL
        store_name = self._extract_store_name(url)

        return Lead(
            store_name=store_name,
            website=url,
            country=kwargs.get("country"),
            language=kwargs.get("language"),
            niche=kwargs.get("niche"),
            currency=kwargs.get("currency"),
            discovery_source="manual",
            raw_data={"url": url},
        )

    def _extract_store_name(self, url: str) -> str:
        """Extract store name from URL.

        Args:
            url: URL to extract name from.

        Returns:
            Store name.
        """
        try:
            from urllib.parse import urlparse
            parsed = urlparse(url)
            domain = parsed.netloc

            # Remove www.
            if domain.startswith("www."):
                domain = domain[4:]

            # Remove TLD
            parts = domain.split(".")
            if len(parts) > 1:
                return parts[0].capitalize()

            return domain.capitalize()
        except Exception:
            return "Unknown Store"
