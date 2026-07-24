"""Directory provider for discovery."""

from __future__ import annotations

from typing import Any

from discovery.models import Lead
from discovery.providers.base import BaseDiscoveryProvider


class DirectoryProvider(BaseDiscoveryProvider):
    """Discovers leads from business directories.

    This is an interface-only implementation.
    """

    name = "directory"
    description = "Discovers leads from business directories (interface only)"

    def __init__(self) -> None:
        """Initialize directory provider."""
        pass

    async def discover(self, **kwargs: Any) -> list[Lead]:
        """Discover leads from business directories.

        Args:
            **kwargs: Provider-specific arguments.

        Returns:
            List of discovered leads (empty for interface-only implementation).
        """
        # This is an interface-only implementation
        # In a real implementation, this would integrate with
        # directory APIs (e.g., Shopify App Store, BuiltWith, etc.)

        return []
