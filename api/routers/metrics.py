"""Metrics router for LeadForge AI API."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, Field
from sqlalchemy import func
from sqlalchemy.orm import Session

from api.dependencies import get_database, get_current_user
from api.responses import SuccessResponse
from api.versioning import VersionedAPIRoute
from database.models.issue import Issue
from database.models.lead import Lead
from database.models.report import Report
from database.models.store import Store

router = APIRouter(prefix="/metrics", tags=["Metrics"], route_class=VersionedAPIRoute)


class MetricsResponse(BaseModel):
    """Metrics response schema."""

    total_stores: int = Field(..., description="Total stores analyzed")
    total_leads: int = Field(..., description="Total leads discovered")
    total_reports: int = Field(..., description="Total reports generated")
    total_issues: int = Field(..., description="Total issues found")
    avg_overall_score: float | None = Field(None, description="Average overall score")
    avg_qualification_score: float | None = Field(None, description="Average qualification score")
    stores_by_status: dict[str, int] = Field(default_factory=dict, description="Stores by status")
    leads_by_status: dict[str, int] = Field(default_factory=dict, description="Leads by status")
    issues_by_severity: dict[str, int] = Field(default_factory=dict, description="Issues by severity")
    issues_by_category: dict[str, int] = Field(default_factory=dict, description="Issues by category")


@router.get("", response_model=MetricsResponse, summary="Get API metrics")
async def get_metrics(
    request: Request,
    db: Session = Depends(get_database),
    current_user: dict = Depends(get_current_user),
) -> MetricsResponse:
    """Get system metrics.

    Args:
        request: FastAPI request.
        db: Database session.
        current_user: Current authenticated user.

    Returns:
        Metrics response.
    """
    # Total counts
    total_stores = db.query(func.count(Store.id)).scalar() or 0
    total_leads = db.query(func.count(Lead.id)).scalar() or 0
    total_reports = db.query(func.count(Report.id)).scalar() or 0
    total_issues = db.query(func.count(Issue.id)).scalar() or 0

    # Average scores
    avg_overall = db.query(func.avg(Store.overall_score)).scalar()
    avg_qualification = db.query(func.avg(Lead.qualification_score)).scalar()

    # Stores by status
    stores_by_status = dict(
        db.query(Store.crawl_status, func.count(Store.id))
        .group_by(Store.crawl_status)
        .all()
    )

    # Leads by status
    leads_by_status = dict(
        db.query(Lead.status, func.count(Lead.id))
        .group_by(Lead.status)
        .all()
    )

    # Issues by severity
    issues_by_severity = dict(
        db.query(Issue.severity, func.count(Issue.id))
        .group_by(Issue.severity)
        .all()
    )

    # Issues by category
    issues_by_category = dict(
        db.query(Issue.category, func.count(Issue.id))
        .group_by(Issue.category)
        .all()
    )

    return MetricsResponse(
        total_stores=total_stores,
        total_leads=total_leads,
        total_reports=total_reports,
        total_issues=total_issues,
        avg_overall_score=round(float(avg_overall), 2) if avg_overall else None,
        avg_qualification_score=round(float(avg_qualification), 2) if avg_qualification else None,
        stores_by_status=stores_by_status,
        leads_by_status=leads_by_status,
        issues_by_severity=issues_by_severity,
        issues_by_category=issues_by_category,
    )
