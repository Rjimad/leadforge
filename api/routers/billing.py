"""Billing router for LeadForge AI API."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request

from api.dependencies import get_current_user
from api.responses import SuccessResponse
from api.versioning import VersionedAPIRoute

router = APIRouter(prefix="/billing", tags=["Billing"], route_class=VersionedAPIRoute)


# In-memory subscription store (replace with database in production)
_SUBSCRIPTIONS: dict[str, dict[str, Any]] = {}


@router.get("/subscription", response_model=dict[str, Any], summary="Get subscription")
async def get_subscription(
    request: Request,
    current_user: dict = Depends(get_current_user),
) -> dict[str, Any]:
    """Get the current user's subscription.

    Args:
        request: FastAPI request.
        current_user: Current authenticated user.

    Returns:
        Subscription details.
    """
    user_id = current_user.get("id", "default")

    if user_id not in _SUBSCRIPTIONS:
        return {
            "plan": "free",
            "status": "active",
            "current_period_start": datetime.utcnow().isoformat(),
            "current_period_end": datetime.utcnow().isoformat(),
            "trials_remaining": 1,
            "cancel_at_period_end": False,
        }

    subscription = _SUBSCRIPTIONS[user_id]
    return subscription


@router.post("/subscription", response_model=dict[str, Any], summary="Create subscription")
async def create_subscription(
    request: Request,
    current_user: dict = Depends(get_current_user),
) -> dict[str, Any]:
    """Create a new subscription for the current user.

    Args:
        request: FastAPI request.
        current_user: Current authenticated user.

    Returns:
        Created subscription details.
    """
    user_id = current_user.get("id", "default")
    now = datetime.utcnow()

    subscription = {
        "id": f"sub-{user_id}",
        "user_id": user_id,
        "plan": "free",
        "status": "active",
        "current_period_start": now.isoformat(),
        "current_period_end": now.isoformat(),
        "trials_remaining": 1,
        "cancel_at_period_end": False,
        "created_at": now.isoformat(),
    }
    _SUBSCRIPTIONS[user_id] = subscription

    return subscription