"""Issue schemas for LeadForge AI."""

from __future__ import annotations

from pydantic import BaseModel, Field


class IssueCreateSchema(BaseModel):
    """Schema for creating an issue."""

    store_id: str
    page_id: str | None = None
    category: str
    subcategory: str | None = None
    title: str
    description: str
    severity: str
    confidence: float = Field(..., ge=0, le=100)
    business_impact: float = Field(..., ge=0, le=100)
    recommendation: str


class IssueUpdateSchema(BaseModel):
    """Schema for updating an issue."""

    is_resolved: bool | None = None
    severity: str | None = None


class IssueResponseSchema(BaseModel):
    """Schema for issue response."""

    id: str
    store_id: str
    category: str
    title: str
    severity: str
    confidence: float
    business_impact: float
    opportunity_score: float
    affected_url: str | None = None
    is_resolved: bool
