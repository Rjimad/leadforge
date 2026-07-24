"""Pagination utilities for LeadForge AI API."""

from __future__ import annotations

from typing import Any, Generic, TypeVar

from pydantic import BaseModel, Field, field_validator

from api.responses import PaginationMeta

T = TypeVar("T")


class PaginationParams(BaseModel):
    """Pagination query parameters."""

    limit: int = Field(default=20, ge=1, le=100, description="Number of items per page")
    cursor: str | None = Field(None, description="Opaque cursor for next page")

    @field_validator("limit")
    @classmethod
    def validate_limit(cls, v: int) -> int:
        """Validate limit is within bounds."""
        if v < 1:
            raise ValueError("Limit must be at least 1")
        if v > 100:
            raise ValueError("Limit cannot exceed 100")
        return v


def paginate(
    items: list[T],
    limit: int,
    cursor: str | None = None,
) -> tuple[list[T], PaginationMeta]:
    """Paginate a list of items.

    Args:
        items: Full list of items to paginate.
        limit: Maximum number of items per page.
        cursor: Opaque cursor (currently unused, reserved for future use).

    Returns:
        Tuple of (paginated items, pagination metadata).
    """
    # For now, simple offset-based pagination
    # Cursor-based pagination can be added later
    paginated_items = items[:limit]
    has_more = len(items) > limit

    meta = PaginationMeta(
        limit=limit,
        count=len(paginated_items),
        has_more=has_more,
        next_cursor=str(len(paginated_items)) if has_more else None,
    )

    return paginated_items, meta
