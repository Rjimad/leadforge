"""Email schemas for LeadForge AI."""

from __future__ import annotations

from pydantic import BaseModel, Field


class EmailCreateSchema(BaseModel):
    """Schema for creating an email."""

    store_id: str
    subject: str
    email_type: str = "cold_outreach"
    recipient_name: str | None = None
    recipient_email: str | None = None
    body: str


class EmailResponseSchema(BaseModel):
    """Schema for email response."""

    id: str
    store_id: str
    subject: str
    email_type: str
    recipient_name: str | None = None
    relevance_score: float | None = None
    personalization_score: float | None = None
    is_sent: bool
    is_opened: bool
    is_clicked: bool
    is_replied: bool
    created_at: str | None = None
