"""Lead database model for LeadForge AI."""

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


class Lead(Base):
    """Discovered lead record."""

    __tablename__ = "leads"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    tenant_id: Mapped[str] = mapped_column(String(100), index=True, nullable=False, default="default")

    # Basic info
    store_name: Mapped[str] = mapped_column(String(255), nullable=False)
    website: Mapped[str] = mapped_column(String(500), unique=True, index=True, nullable=False)
    domain: Mapped[str] = mapped_column(String(255), index=True, nullable=False)

    # Location and language
    country: Mapped[Optional[str]] = mapped_column(String(2), nullable=True)
    language: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    currency: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    niche: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Shopify detection
    shopify_detected: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    shopify_confidence: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    detection_evidence: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    # Contact info
    contact_page: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    contact_email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    contact_phone: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    # Discovery scoring
    priority_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    priority_reasoning: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    score_confidence: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    # Discovery info
    discovery_source: Mapped[str] = mapped_column(String(50), default="unknown", nullable=False)
    discovered_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, nullable=False)

    # Status
    status: Mapped[str] = mapped_column(String(50), default="new", nullable=False)
    audited: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    contacted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    converted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Qualification data
    qualification_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    qualification_components: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    pain_score: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    pain_reasoning: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    priority_rank: Mapped[Optional[str]] = mapped_column(String(5), nullable=True)
    buying_signals: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    contact_readiness: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    outreach_context: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    audit_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    qualified_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now, onupdate=datetime.now, nullable=False
    )

    # Raw data
    raw_data: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    def __repr__(self) -> str:
        return f"<Lead(id={self.id}, domain={self.domain}, shopify={self.shopify_detected}, score={self.priority_score}, qual={self.qualification_score})>"
