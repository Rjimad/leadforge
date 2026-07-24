"""Base provider for discovery."""

from __future__ import annotations

from abc import abstractmethod
from typing import Any

from discovery.base import BaseProvider
from discovery.models import Lead


class BaseDiscoveryProvider(BaseProvider):
    """Base class for discovery providers."""

    @abstractmethod
    async def discover(self, **kwargs: Any) -> list[Lead]:
        """Discover leads.

        Args:
            **kwargs: Provider-specific arguments.

        Returns:
            List of discovered leads.
        """
        pass
