"""Auth router for LeadForge AI API."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel

from api.dependencies import get_current_user
from api.responses import SuccessResponse
from api.versioning import VersionedAPIRoute

router = APIRouter(prefix="/auth", tags=["Auth"], route_class=VersionedAPIRoute)


class ProfileUpdateRequest(BaseModel):
    """Profile update request schema."""

    name: str | None = None
    company: str | None = None
    role: str | None = None
    notifications: dict[str, Any] | None = None
    preferences: dict[str, Any] | None = None


class ProfileResponse(BaseModel):
    """Profile response schema."""

    id: str
    email: str
    role: str
    tenant_id: str | None
    created_at: datetime
    name: str | None = None
    company: str | None = None
    notifications: dict[str, Any] | None = None
    preferences: dict[str, Any] | None = None


@router.put("/me", response_model=SuccessResponse[ProfileResponse], summary="Update profile")
async def update_profile(
    request: Request,
    profile_data: ProfileUpdateRequest,
    current_user: dict = Depends(get_current_user),
) -> SuccessResponse[ProfileResponse]:
    """Update user profile.

    Args:
        request: FastAPI request.
        profile_data: Profile update data.
        current_user: Current authenticated user.

    Returns:
        Updated profile response.
    """
    # In production, update in database
    profile = ProfileResponse(
        id=current_user.get("id", ""),
        email=current_user.get("email", ""),
        role=current_user.get("role", ""),
        tenant_id=current_user.get("tenant_id"),
        created_at=datetime.utcnow(),
        name=profile_data.name,
        company=profile_data.company,
        notifications=profile_data.notifications,
        preferences=profile_data.preferences,
    )

    return SuccessResponse(data=profile)
