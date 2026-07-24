"""Leads router for LeadForge AI API."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy import and_, desc, func
from sqlalchemy.orm import Session

from api.dependencies import get_database, get_current_user
from api.filters import LeadFilters, apply_sort
from api.pagination import PaginationParams, paginate
from api.responses import PaginatedResponse, SuccessResponse
from api.schemas import LeadDetail, LeadSummary
from api.versioning import VersionedAPIRoute
from database.models.lead import Lead

router = APIRouter(prefix="/leads", tags=["Leads"], route_class=VersionedAPIRoute)


@router.get("", response_model=PaginatedResponse[LeadSummary], summary="List all leads")
async def list_leads(
    request: Request,
    db: Session = Depends(get_database),
    current_user: dict = Depends(get_current_user),
    pagination: PaginationParams = Depends(),
    filters: LeadFilters = Depends(),
    sort: str | None = Query(None, description="Sort fields (prefix with - for descending)"),
) -> PaginatedResponse[LeadSummary]:
    """List all leads with filtering, sorting, and pagination.

    Args:
        request: FastAPI request.
        db: Database session.
        current_user: Current authenticated user.
        pagination: Pagination parameters.
        filters: Filter parameters.
        sort: Sort parameter.

    Returns:
        Paginated list of lead summaries.
    """
    query = db.query(Lead)

    # Apply filters
    if filters.status:
        query = query.filter(Lead.status == filters.status)
    if filters.min_priority_score is not None:
        query = query.filter(Lead.priority_score >= filters.min_priority_score)
    if filters.max_priority_score is not None:
        query = query.filter(Lead.priority_score <= filters.max_priority_score)
    if filters.shopify_detected is not None:
        query = query.filter(Lead.shopify_detected == filters.shopify_detected)
    if filters.audited is not None:
        query = query.filter(Lead.audited == filters.audited)
    if filters.contacted is not None:
        query = query.filter(Lead.contacted == filters.contacted)
    if filters.country:
        query = query.filter(Lead.country == filters.country)
    if filters.niche:
        query = query.filter(Lead.niche == filters.niche)
    if filters.created_after:
        query = query.filter(Lead.created_at >= filters.created_after)
    if filters.created_before:
        query = query.filter(Lead.created_at <= filters.created_before)

    # Apply sorting
    query = apply_sort(Lead, query, sort)

    # Get all results for pagination
    all_leads = query.all()

    # Paginate
    leads, meta = paginate(all_leads, pagination.limit, pagination.cursor)

    return PaginatedResponse(
        data=[LeadSummary.model_validate(lead) for lead in leads],
        pagination=meta,
    )


@router.get("/{lead_id}", response_model=LeadDetail, summary="Get lead details")
async def get_lead(
    request: Request,
    lead_id: str,
    db: Session = Depends(get_database),
    current_user: dict = Depends(get_current_user),
) -> LeadDetail:
    """Get lead details by ID.

    Args:
        request: FastAPI request.
        lead_id: Lead ID.
        db: Database session.
        current_user: Current authenticated user.

    Returns:
        Lead details.

    Raises:
        HTTPException: If lead not found.
    """
    from uuid import UUID

    try:
        lead_uuid = UUID(lead_id)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid lead ID: {lead_id}")

    lead = db.query(Lead).filter(Lead.id == lead_uuid).first()
    if not lead:
        raise HTTPException(status_code=404, detail=f"Lead not found: {lead_id}")

    return LeadDetail.model_validate(lead)
