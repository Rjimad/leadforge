"""Organizations router for LeadForge AI API."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field

from api.dependencies import get_current_user
from api.responses import SuccessResponse
from api.versioning import VersionedAPIRoute

router = APIRouter(prefix="/organizations", tags=["Organizations"], route_class=VersionedAPIRoute)


class OrganizationCreateRequest(BaseModel):
    """Organization create request schema."""

    name: str = Field(..., description="Organization name")


class OrganizationResponse(BaseModel):
    """Organization response schema."""

    id: str = Field(..., description="Organization ID")
    name: str = Field(..., description="Organization name")
    created_at: str = Field(..., description="Creation timestamp")


# In-memory store for organizations (replace with database in production)
_ORGANIZATIONS: dict[str, dict[str, Any]] = {}


@router.get("", response_model=list[OrganizationResponse], summary="List organizations")
async def list_organizations(
    request: Request,
    current_user: dict = Depends(get_current_user),
) -> list[OrganizationResponse]:
    """List all organizations.

    Args:
        request: FastAPI request.
        current_user: Current authenticated user.

    Returns:
        List of organization responses.
    """
    return [
        OrganizationResponse(
            id=org["id"],
            name=org["name"],
            created_at=org["created_at"],
        )
        for org in _ORGANIZATIONS.values()
    ]


@router.post("", response_model=OrganizationResponse, summary="Create organization")
async def create_organization(
    request: Request,
    org_request: OrganizationCreateRequest,
    current_user: dict = Depends(get_current_user),
) -> OrganizationResponse:
    """Create a new organization.

    Args:
        request: FastAPI request.
        org_request: Organization creation request.
        current_user: Current authenticated user.

    Returns:
        Created organization response.
    """
    org_id = f"org-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
    org = {
        "id": org_id,
        "name": org_request.name,
        "created_at": datetime.utcnow().isoformat(),
    }
    _ORGANIZATIONS[org_id] = org

    return OrganizationResponse(
        id=org["id"],
        name=org["name"],
        created_at=org["created_at"],
    )