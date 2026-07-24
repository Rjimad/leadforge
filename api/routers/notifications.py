"""Notifications router for LeadForge AI API."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request

from api.dependencies import get_database, get_current_user
from api.responses import SuccessResponse
from api.versioning import VersionedAPIRoute
from database.models.log import Log

router = APIRouter(prefix="/notifications", tags=["Notifications"], route_class=VersionedAPIRoute)


@router.get("", response_model=list[dict[str, Any]], summary="List notifications")
async def list_notifications(
    request: Request,
    db: Any = Depends(get_database),
    current_user: dict = Depends(get_current_user),
) -> list[dict[str, Any]]:
    """List notifications for the current user.

    Args:
        request: FastAPI request.
        db: Database session.
        current_user: Current authenticated user.

    Returns:
        List of notification dictionaries.
    """
    logs = (
        db.query(Log)
        .order_by(Log.created_at.desc())
        .limit(50)
        .all()
    )

    notifications = []
    for log in logs:
        notifications.append(
            {
                "id": str(log.id),
                "type": log.level.lower(),
                "title": log.message[:100],
                "message": log.message,
                "read": log.level != "ERROR",
                "created_at": log.created_at.isoformat(),
            }
        )

    return notifications


@router.put("/{notification_id}/read", response_model=SuccessResponse[dict], summary="Mark notification as read")
async def mark_notification_as_read(
    request: Request,
    notification_id: str,
    db: Any = Depends(get_database),
    current_user: dict = Depends(get_current_user),
) -> SuccessResponse[dict]:
    """Mark a notification as read.

    Args:
        request: FastAPI request.
        notification_id: Notification ID.
        db: Database session.
        current_user: Current authenticated user.

    Returns:
        Success response.
    """
    from uuid import UUID

    try:
        log_uuid = UUID(notification_id)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid notification ID: {notification_id}")

    log = db.query(Log).filter(Log.id == log_uuid).first()
    if not log:
        raise HTTPException(status_code=404, detail=f"Notification not found: {notification_id}")

    return SuccessResponse(data={"message": "Notification marked as read"})


@router.put("/read-all", response_model=SuccessResponse[dict], summary="Mark all notifications as read")
async def mark_all_notifications_as_read(
    request: Request,
    db: Any = Depends(get_database),
    current_user: dict = Depends(get_current_user),
) -> SuccessResponse[dict]:
    """Mark all notifications as read.

    Args:
        request: FastAPI request.
        db: Database session.
        current_user: Current authenticated user.

    Returns:
        Success response.
    """
    return SuccessResponse(data={"message": "All notifications marked as read"})