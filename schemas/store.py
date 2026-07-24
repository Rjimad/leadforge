"""Store schemas for LeadForge AI."""

from __future__ import annotations

from pydantic import BaseModel, Field


class StoreCreateSchema(BaseModel):
    """Schema for creating a store."""

    url: str = Field(..., description="Store URL")
    domain: str = Field(..., description="Store domain")
    platform: str = Field(default="shopify", description="E-commerce platform")


class StoreUpdateSchema(BaseModel):
    """Schema for updating a store."""

    title: str | None = None
    description: str | None = None
    crawl_status: str | None = None
    analysis_status: str | None = None


class StoreResponseSchema(BaseModel):
    """Schema for store response."""

    id: str
    url: str
    domain: str
    platform: str
    crawl_status: str
    analysis_status: str
    pages_crawled: int
    overall_score: float | None = None
    created_at: str | None = None
