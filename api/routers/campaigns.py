"""Campaigns router for LeadForge AI API."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, Field
from sqlalchemy import and_, desc, func
from sqlalchemy.orm import Session

from api.dependencies import get_database, get_current_user
from api.filters import LeadFilters, apply_sort
from api.pagination import PaginationParams, paginate
from api.responses import PaginatedResponse, SuccessResponse
from api.schemas import LeadDetail, LeadSummary
from api.versioning import VersionedAPIRoute
from database.models.lead import Lead

router = APIRouter(prefix="/campaigns", tags=["Campaigns"], route_class=VersionedAPIRoute)


@router.get("/leads", response_model=PaginatedResponse[LeadSummary], summary="List campaign leads")
async def list_campaign_leads(
    request: Request,
    db: Session = Depends(get_database),
    current_user: dict = Depends(get_current_user),
    pagination: PaginationParams = Depends(),
    filters: LeadFilters = Depends(),
    sort: str | None = Query(None, description="Sort fields (prefix with - for descending)"),
) -> PaginatedResponse[LeadSummary]:
    """List leads for campaigns with filtering, sorting, and pagination.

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


@router.get("/leads/{lead_id}", response_model=LeadDetail, summary="Get campaign lead details")
async def get_campaign_lead(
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


class CampaignCreateRequest(BaseModel):
    """Campaign create request schema."""

    name: str = Field(..., description="Campaign name")


class CampaignResponse(BaseModel):
    """Campaign response schema."""

    id: str = Field(..., description="Campaign ID")
    name: str = Field(..., description="Campaign name")
    status: str = Field(default="active", description="Campaign status")
    leads_count: int = Field(default=0, description="Number of leads")
    sent_count: int = Field(default=0, description="Number of sent messages")
    created_at: str = Field(..., description="Creation timestamp")


class WorkflowResponse(BaseModel):
    """Workflow response schema."""

    id: str = Field(..., description="Workflow ID")
    name: str = Field(..., description="Workflow name")
    status: str = Field(..., description="Workflow status")
    steps: list[dict[str, Any]] = Field(default_factory=list, description="Workflow steps")


# In-memory store for campaigns (replace with database in production)
_CAMPAIGNS: dict[str, dict[str, Any]] = {}


@router.get("", response_model=list[CampaignResponse], summary="List all campaigns")
async def list_campaigns(
    request: Request,
    current_user: dict = Depends(get_current_user),
) -> list[CampaignResponse]:
    """List all campaigns.

    Args:
        request: FastAPI request.
        current_user: Current authenticated user.

    Returns:
        List of campaign responses.
    """
    return [
        CampaignResponse(
            id=camp["id"],
            name=camp["name"],
            status=camp["status"],
            leads_count=camp["leads_count"],
            sent_count=camp["sent_count"],
            created_at=camp["created_at"],
        )
        for camp in _CAMPAIGNS.values()
    ]


@router.post("", response_model=CampaignResponse, summary="Create campaign")
async def create_campaign(
    request: Request,
    campaign_request: CampaignCreateRequest,
    current_user: dict = Depends(get_current_user),
) -> CampaignResponse:
    """Create a new campaign.

    Args:
        request: FastAPI request.
        campaign_request: Campaign creation request.
        current_user: Current authenticated user.

    Returns:
        Created campaign response.
    """
    campaign_id = f"campaign-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
    campaign = {
        "id": campaign_id,
        "name": campaign_request.name,
        "status": "active",
        "leads_count": 0,
        "sent_count": 0,
        "created_at": datetime.utcnow().isoformat(),
    }
    _CAMPAIGNS[campaign_id] = campaign

    return CampaignResponse(
        id=campaign["id"],
        name=campaign["name"],
        status=campaign["status"],
        leads_count=campaign["leads_count"],
        sent_count=campaign["sent_count"],
        created_at=campaign["created_at"],
    )


@router.get("/workflows", response_model=list[WorkflowResponse], summary="List workflows")
async def list_workflows(
    request: Request,
    current_user: dict = Depends(get_current_user),
) -> list[WorkflowResponse]:
    """List all available workflows.

    Args:
        request: FastAPI request.
        current_user: Current authenticated user.

    Returns:
        List of workflow responses.
    """
    return [
        WorkflowResponse(
            id="default",
            name="Default Workflow",
            status="active",
            steps=[
                {"name": "discover", "order": 1},
                {"name": "audit", "order": 2},
                {"name": "qualify", "order": 3},
                {"name": "outreach", "order": 4},
            ],
        )
    ]
