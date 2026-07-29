"""Issue database model for LeadForge AI."""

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
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.connection import Base


class Issue(Base):
    """Analysis issue record."""

    __tablename__ = "issues"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    tenant_id: Mapped[str] = mapped_column(String(100), index=True, nullable=False, default="default")
    store_id: Mapped[UUID] = mapped_column(index=True, nullable=False)
    page_id: Mapped[Optional[UUID]] = mapped_column(index=True, nullable=True)

    # Issue classification
    category: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    subcategory: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    analyzer: Mapped[str] = mapped_column(String(100), nullable=False)

    # Issue details
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    affected_element: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    affected_url: Mapped[Optional[str]] = mapped_column(String(1000), nullable=True)

    # Evidence
    evidence: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    evidence_screenshot: Mapped[Optional[str]] = mapped_column(String(1000), nullable=True)

    # Scoring
    severity: Mapped[str] = mapped_column(String(20), index=True, nullable=False)
    confidence: Mapped[float] = mapped_column(Float, nullable=False)
    business_impact: Mapped[float] = mapped_column(Float, nullable=False)
    opportunity_score: Mapped[float] = mapped_column(Float, index=True, nullable=False)

    # Recommendation
    recommendation: Mapped[str] = mapped_column(Text, nullable=False)
    fix_difficulty: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    estimated_effort: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    # Status
    is_resolved: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    resolved_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now, onupdate=datetime.now, nullable=False
    )

    # Raw data
    raw_data: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    def __repr__(self) -> str:
        return f"<Issue(id={self.id}, category={self.category}, severity={self.severity}, score={self.opportunity_score})>"
