"""Base classes for discovery providers."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from discovery.models import Lead


class BaseProvider(ABC):
    """Abstract base class for discovery providers."""

    name: str = "base"
    description: str = "Base provider"

    @abstractmethod
    async def discover(self, **kwargs: Any) -> list[Lead]:
        """Discover leads.

        Args:
            **kwargs: Provider-specific arguments.

        Returns:
            List of discovered leads.
        """
        pass

    def validate_config(self, config: dict[str, Any]) -> bool:
        """Validate provider configuration.

        Args:
            config: Configuration dictionary.

        Returns:
            True if valid, False otherwise.
        """
        return True
