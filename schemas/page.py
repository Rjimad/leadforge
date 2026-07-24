"""Page schemas for LeadForge AI."""

from __future__ import annotations

from pydantic import BaseModel, Field


class PageCreateSchema(BaseModel):
    """Schema for creating a page."""

    store_id: str
    url: str
    normalized_url: str
    title: str | None = None
    meta_description: str | None = None
    page_type: str = "unknown"


class PageUpdateSchema(BaseModel):
    """Schema for updating a page."""

    title: str | None = None
    meta_description: str | None = None
    analysis_completed: bool | None = None


class PageResponseSchema(BaseModel):
    """Schema for page response."""

    id: str
    store_id: str
    url: str
    title: str | None = None
    page_type: str
    status_code: int | None = None
    word_count: int | None = None
    issues_count: int
    analysis_completed: bool
