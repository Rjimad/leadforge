"""Page database model for LeadForge AI."""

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


class Page(Base):
    """Crawled page record."""

    __tablename__ = "pages"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    tenant_id: Mapped[str] = mapped_column(String(100), index=True, nullable=False, default="default")
    store_id: Mapped[UUID] = mapped_column(index=True, nullable=False)

    # URL and content
    url: Mapped[str] = mapped_column(String(1000), nullable=False)
    normalized_url: Mapped[str] = mapped_column(String(1000), index=True, nullable=False)
    title: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    meta_description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    canonical_url: Mapped[Optional[str]] = mapped_column(String(1000), nullable=True)

    # Content
    html: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    markdown: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    text_content: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    word_count: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    # Classification
    page_type: Mapped[str] = mapped_column(String(50), default="unknown", nullable=False)
    is_homepage: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Crawl metadata
    status_code: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    content_type: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    redirect_url: Mapped[Optional[str]] = mapped_column(String(1000), nullable=True)
    is_redirect: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    redirect_chain: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)

    # Images
    images: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    image_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Links
    internal_links: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    external_links: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    internal_link_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    external_link_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Headings
    h1_tags: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    h2_tags: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    h3_tags: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)

    # Schema
    has_json_ld: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    json_ld_types: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)

    # Open Graph
    og_title: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    og_description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    og_image: Mapped[Optional[str]] = mapped_column(String(1000), nullable=True)

    # Twitter Cards
    twitter_title: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    twitter_description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    twitter_image: Mapped[Optional[str]] = mapped_column(String(1000), nullable=True)

    # Analysis
    analysis_completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    issues_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now, onupdate=datetime.now, nullable=False
    )
    crawled_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    analyzed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    # Raw data
    raw_metadata: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    def __repr__(self) -> str:
        return f"<Page(id={self.id}, url={self.url}, type={self.page_type})>"
