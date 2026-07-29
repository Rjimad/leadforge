"""Report database model for LeadForge AI."""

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


class Report(Base):
    """Generated report record."""

    __tablename__ = "reports"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    tenant_id: Mapped[str] = mapped_column(String(100), index=True, nullable=False, default="default")
    store_id: Mapped[UUID] = mapped_column(index=True, nullable=False)

    # Report metadata
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    report_type: Mapped[str] = mapped_column(String(50), default="full_audit", nullable=False)
    format: Mapped[str] = mapped_column(String(20), nullable=False)

    # Content
    executive_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    business_impact: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    prioritized_recommendations: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    full_audit: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Scores
    overall_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    seo_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    technical_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    performance_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    accessibility_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    # Statistics
    total_issues: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    critical_issues: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    high_issues: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    medium_issues: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    low_issues: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    info_issues: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # File paths
    file_path: Mapped[Optional[str]] = mapped_column(String(1000), nullable=True)
    file_size_bytes: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    # Status
    is_generated: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    generation_error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now, onupdate=datetime.now, nullable=False
    )
    generated_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    # Raw data
    raw_data: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    def __repr__(self) -> str:
        return f"<Report(id={self.id}, store_id={self.store_id}, type={self.report_type})>"
