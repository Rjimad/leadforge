"""Email database model for LeadForge AI."""

from __future__ import annotations

from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    Integer,
    String,
    Text,
)
from sqlalchemy.dialects.sqlite import JSON
from sqlalchemy.orm import Mapped, mapped_column

from database.connection import Base


class Email(Base):
    """Generated outreach email record."""

    __tablename__ = "emails"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    tenant_id: Mapped[str] = mapped_column(String(100), index=True, nullable=False, default="default")
    store_id: Mapped[UUID] = mapped_column(index=True, nullable=False)

    # Email metadata
    subject: Mapped[str] = mapped_column(String(500), nullable=False)
    email_type: Mapped[str] = mapped_column(String(50), default="cold_outreach", nullable=False)
    recipient_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    recipient_email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    # Content
    body: Mapped[str] = mapped_column(Text, nullable=False)
    body_html: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Personalization
    personalization_data: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    referenced_issues: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)

    # Scoring
    relevance_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    personalization_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    # Status
    is_sent: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    sent_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    send_error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_opened: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    opened_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    is_clicked: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    clicked_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    is_replied: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    replied_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now, onupdate=datetime.now, nullable=False
    )

    # Raw data
    raw_data: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    def __repr__(self) -> str:
        return f"<Email(id={self.id}, store_id={self.store_id}, type={self.email_type})>"
