"""Report schemas for LeadForge AI."""

from __future__ import annotations

from pydantic import BaseModel, Field


class ReportCreateSchema(BaseModel):
    """Schema for creating a report."""

    store_id: str
    title: str
    report_type: str = "full_audit"
    format: str


class ReportResponseSchema(BaseModel):
    """Schema for report response."""

    id: str
    store_id: str
    title: str
    report_type: str
    format: str
    overall_score: float | None = None
    total_issues: int
    is_generated: bool
    file_path: str | None = None
    created_at: str | None = None
