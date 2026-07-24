"""Filtering utilities for LeadForge AI API."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class StoreFilters(BaseModel):
    """Filters for store queries."""

    status: str | None = Field(None, description="Filter by crawl/analysis status")
    min_score: float | None = Field(None, ge=0, le=100, description="Minimum overall score")
    max_score: float | None = Field(None, ge=0, le=100, description="Maximum overall score")
    platform: str | None = Field(None, description="Filter by platform (e.g., shopify)")
    shopify_detected: bool | None = Field(None, description="Filter by Shopify detection")
    created_after: str | None = Field(None, description="Filter by creation date (ISO format)")
    created_before: str | None = Field(None, description="Filter by creation date (ISO format)")


class LeadFilters(BaseModel):
    """Filters for lead queries."""

    status: str | None = Field(None, description="Filter by lead status")
    min_priority_score: float | None = Field(None, ge=0, le=100, description="Minimum priority score")
    max_priority_score: float | None = Field(None, ge=0, le=100, description="Maximum priority score")
    shopify_detected: bool | None = Field(None, description="Filter by Shopify detection")
    audited: bool | None = Field(None, description="Filter by audit status")
    contacted: bool | None = Field(None, description="Filter by contact status")
    country: str | None = Field(None, description="Filter by country code")
    niche: str | None = Field(None, description="Filter by niche")
    created_after: str | None = Field(None, description="Filter by creation date (ISO format)")
    created_before: str | None = Field(None, description="Filter by creation date (ISO format)")


class IssueFilters(BaseModel):
    """Filters for issue queries."""

    category: str | None = Field(None, description="Filter by category (seo, technical, etc.)")
    severity: str | None = Field(None, description="Filter by severity (critical, high, medium, low, info)")
    min_opportunity_score: float | None = Field(None, ge=0, le=100, description="Minimum opportunity score")
    max_opportunity_score: float | None = Field(None, ge=0, le=100, description="Maximum opportunity score")
    analyzer: str | None = Field(None, description="Filter by analyzer name")
    is_resolved: bool | None = Field(None, description="Filter by resolution status")
    created_after: str | None = Field(None, description="Filter by creation date (ISO format)")
    created_before: str | None = Field(None, description="Filter by creation date (ISO format)")


class ReportFilters(BaseModel):
    """Filters for report queries."""

    report_type: str | None = Field(None, description="Filter by report type")
    format: str | None = Field(None, description="Filter by format (json, markdown, pdf)")
    is_generated: bool | None = Field(None, description="Filter by generation status")
    created_after: str | None = Field(None, description="Filter by creation date (ISO format)")
    created_before: str | None = Field(None, description="Filter by creation date (ISO format)")


class SortParams(BaseModel):
    """Sorting parameters."""

    sort: str | None = Field(
        None,
        description="Sort fields (prefix with - for descending). Example: -created_at,priority_score",
    )


def apply_sort(model_class: type, query: Any, sort_param: str | None) -> Any:
    """Apply sorting to a SQLAlchemy query.

    Args:
        model_class: SQLAlchemy model class.
        query: SQLAlchemy query object.
        sort_param: Sort parameter string (e.g., "-created_at,name").

    Returns:
        Modified query with ordering applied.
    """
    if not sort_param:
        return query

    from sqlalchemy import desc

    sort_fields = []
    for field_name in sort_param.split(","):
        field_name = field_name.strip()
        if not field_name:
            continue

        descending = field_name.startswith("-")
        field_name = field_name.lstrip("-")

        # Whitelist of allowed sort columns
        allowed_sort_columns = {
            "created_at",
            "updated_at",
            "priority_score",
            "overall_score",
            "name",
            "domain",
            "status",
            "title",
            "format",
            "opportunity_score",
            "severity",
            "category",
        }

        if field_name not in allowed_sort_columns:
            continue

        if not hasattr(model_class, field_name):
            continue

        column = getattr(model_class, field_name)
        if descending:
            sort_fields.append(desc(column))
        else:
            sort_fields.append(column)

    if sort_fields:
        query = query.order_by(*sort_fields)

    return query
