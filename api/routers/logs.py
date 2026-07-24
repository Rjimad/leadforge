"""Logs router for LeadForge AI API."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, Request

from api.dependencies import get_database, get_current_user
from api.filters import IssueFilters, apply_sort
from api.pagination import PaginationParams, paginate
from api.responses import PaginatedResponse, SuccessResponse
from api.versioning import VersionedAPIRoute
from database.models.log import Log

router = APIRouter(prefix="/logs", tags=["Logs"], route_class=VersionedAPIRoute)


@router.get("", response_model=PaginatedResponse[dict[str, Any]], summary="List logs")
async def list_logs(
    request: Request,
    db: Any = Depends(get_database),
    current_user: dict = Depends(get_current_user),
    pagination: PaginationParams = Depends(),
    level: str | None = Query(None, description="Filter by log level"),
    search: str | None = Query(None, description="Search in log messages"),
) -> PaginatedResponse[dict[str, Any]]:
    """List application logs with filtering and pagination.

    Args:
        request: FastAPI request.
        db: Database session.
        current_user: Current authenticated user.
        pagination: Pagination parameters.
        level: Filter by log level.
        search: Search in log messages.

    Returns:
        Paginated list of log entries.
    """
    query = db.query(Log)

    if level:
        query = query.filter(Log.level == level)

    if search:
        query = query.filter(Log.message.ilike(f"%{search}%"))

    query = query.order_by(Log.created_at.desc())

    all_logs = query.all()
    logs, meta = paginate(all_logs, pagination.limit, pagination.cursor)

    data = [
        {
            "id": str(log.id),
            "level": log.level,
            "message": log.message,
            "source": log.logger_name,
            "module": log.module,
            "function": log.function,
            "created_at": log.created_at.isoformat(),
        }
        for log in logs
    ]

    return PaginatedResponse(data=data, pagination=meta)


@router.get("/{log_id}", response_model=dict[str, Any], summary="Get log entry")
async def get_log(
    request: Request,
    log_id: str,
    db: Any = Depends(get_database),
    current_user: dict = Depends(get_current_user),
) -> dict[str, Any]:
    """Get a specific log entry by ID.

    Args:
        request: FastAPI request.
        log_id: Log entry ID.
        db: Database session.
        current_user: Current authenticated user.

    Returns:
        Log entry details.
    """
    from uuid import UUID

    try:
        log_uuid = UUID(log_id)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid log ID: {log_id}")

    log = db.query(Log).filter(Log.id == log_uuid).first()
    if not log:
        raise HTTPException(status_code=404, detail=f"Log entry not found: {log_id}")

    return {
        "id": str(log.id),
        "level": log.level,
        "message": log.message,
        "source": log.logger_name,
        "module": log.module,
        "function": log.function,
        "line_number": log.line_number,
        "exception": log.exception,
        "stack_trace": log.stack_trace,
        "request_id": log.request_id,
        "ip_address": log.ip_address,
        "created_at": log.created_at.isoformat(),
    }