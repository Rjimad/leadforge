"""Team members router for LeadForge AI API."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field

from api.dependencies import get_current_user
from api.responses import SuccessResponse
from api.versioning import VersionedAPIRoute

router = APIRouter(prefix="/team", tags=["Team"], route_class=VersionedAPIRoute)


class TeamMemberResponse(BaseModel):
    """Team member response schema."""

    id: str = Field(..., description="Member ID")
    email: str = Field(..., description="Member email")
    role: str = Field(..., description="Member role")
    created_at: str = Field(..., description="Creation timestamp")


class InviteMemberRequest(BaseModel):
    """Invite member request schema."""

    email: str = Field(..., description="Member email")
    role: str = Field(default="member", description="Member role")


# In-memory store for team members (replace with database in production)
_TEAM_MEMBERS: dict[str, dict[str, Any]] = {}


@router.get("/members", response_model=list[TeamMemberResponse], summary="List team members")
async def list_team_members(
    request: Request,
    current_user: dict = Depends(get_current_user),
) -> list[TeamMemberResponse]:
    """List all team members.

    Args:
        request: FastAPI request.
        current_user: Current authenticated user.

    Returns:
        List of team member responses.
    """
    return [
        TeamMemberResponse(
            id=member["id"],
            email=member["email"],
            role=member["role"],
            created_at=member["created_at"],
        )
        for member in _TEAM_MEMBERS.values()
    ]


@router.post("/members", response_model=TeamMemberResponse, summary="Invite team member")
async def invite_team_member(
    request: Request,
    invite_request: InviteMemberRequest,
    current_user: dict = Depends(get_current_user),
) -> TeamMemberResponse:
    """Invite a new team member.

    Args:
        request: FastAPI request.
        invite_request: Invite member request.
        current_user: Current authenticated user.

    Returns:
        Created team member response.
    """
    member_id = f"member-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
    member = {
        "id": member_id,
        "email": invite_request.email,
        "role": invite_request.role,
        "created_at": datetime.utcnow().isoformat(),
    }
    _TEAM_MEMBERS[member_id] = member

    return TeamMemberResponse(
        id=member["id"],
        email=member["email"],
        role=member["role"],
        created_at=member["created_at"],
    )