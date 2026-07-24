"""Health router for LeadForge AI API."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, Field

from api.responses import HealthResponse, ReadinessResponse
from api.versioning import VersionedAPIRoute
from config import settings

router = APIRouter(tags=["Health"], route_class=VersionedAPIRoute)


class HealthCheck(BaseModel):
    """Health check response."""

    status: str = Field(..., description="Health status")
    version: str = Field(..., description="API version")
    timestamp: str = Field(..., description="Current timestamp")
    checks: dict[str, str] = Field(default_factory=dict, description="Component health checks")


class ReadinessCheck(BaseModel):
    """Readiness check response."""

    ready: bool = Field(..., description="Readiness status")
    checks: dict[str, str] = Field(default_factory=dict, description="Component readiness checks")


@router.get("/health", response_model=HealthResponse, summary="Health check")
async def health_check(request: Request) -> HealthResponse:
    """Health check endpoint.

    Returns:
        Health status.
    """
    checks = {}

    # Check database
    try:
        from database.connection import engine
        with engine.connect() as conn:
            conn.execute("SELECT 1")
        checks["database"] = "healthy"
    except Exception as e:
        checks["database"] = f"unhealthy: {str(e)}"

    # Check Redis (if configured)
    redis_url = getattr(settings, "redis_url", None)
    if redis_url:
        try:
            import redis
            r = redis.from_url(redis_url)
            r.ping()
            checks["redis"] = "healthy"
        except Exception as e:
            checks["redis"] = f"unhealthy: {str(e)}"
    else:
        checks["redis"] = "not_configured"

    # Overall status
    all_healthy = all(status == "healthy" for status in checks.values())
    status = "healthy" if all_healthy else "degraded"

    return HealthResponse(
        status=status,
        version=settings.app_version,
        timestamp=datetime.utcnow().isoformat(),
        checks=checks,
    )


@router.get("/ready", response_model=ReadinessResponse, summary="Readiness check")
async def readiness_check(request: Request) -> ReadinessResponse:
    """Readiness check endpoint.

    Returns:
        Readiness status.
    """
    checks = {}

    # Check database migrations
    try:
        from alembic import command
        from alembic.config import Config
        from pathlib import Path

        alembic_cfg = Config("alembic.ini")
        command.current(alembic_cfg)
        checks["migrations"] = "up_to_date"
    except Exception as e:
        checks["migrations"] = f"error: {str(e)}"

    # Check if all required services are available
    try:
        from database.connection import engine
        with engine.connect() as conn:
            conn.execute("SELECT 1")
        checks["database"] = "ready"
    except Exception as e:
        checks["database"] = f"not_ready: {str(e)}"

    # Overall readiness
    all_ready = all("error" not in status and "not_ready" not in status for status in checks.values())
    ready = all_ready

    return ReadinessResponse(
        ready=ready,
        checks=checks,
    )
