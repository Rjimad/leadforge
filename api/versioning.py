"""API versioning for LeadForge AI."""

from __future__ import annotations

from fastapi import Request
from fastapi.routing import APIRoute


class VersionedAPIRoute(APIRoute):
    """Custom APIRoute that includes version in OpenAPI tags."""

    def __init__(self, *args, version: str = "v1", **kwargs) -> None:
        """Initialize versioned route.

        Args:
            *args: Positional arguments for APIRoute.
            version: API version string.
            **kwargs: Keyword arguments for APIRoute.
        """
        self.version = version
        super().__init__(*args, **kwargs)

    def get_route_handler(self) -> callable:
        """Get route handler with version in tags."""
        original_handler = super().get_route_handler()

        async def versioned_handler(request: Request):
            # Add version to request state
            request.state.api_version = self.version
            return await original_handler(request)

        return versioned_handler


def get_api_version(request: Request) -> str:
    """Get API version from request state.

    Args:
        request: FastAPI request.

    Returns:
        API version string.
    """
    return getattr(request.state, "api_version", "v1")
