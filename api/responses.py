"""Standardized API response models for LeadForge AI."""

from __future__ import annotations

from typing import Any, Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class ErrorDetail(BaseModel):
    """Error detail item."""

    field: str | None = None
    issue: str


class ErrorResponse(BaseModel):
    """Standardized error response."""

    error: dict[str, Any] = Field(
        ...,
        examples=[
            {
                "code": "VALIDATION_ERROR",
                "message": "Request validation failed",
                "details": [{"field": "store_url", "issue": "Invalid URL format"}],
                "request_id": "abc-123-def",
                "timestamp": "2026-07-24T04:00:00Z",
            }
        ],
    )


class PaginationMeta(BaseModel):
    """Pagination metadata."""

    limit: int = Field(..., examples=[20])
    count: int = Field(..., examples=[20])
    has_more: bool = Field(..., examples=[True])
    next_cursor: str | None = Field(None, examples=["eyJpZCI6MTIz..."])


class PaginatedResponse(BaseModel, Generic[T]):
    """Paginated response wrapper."""

    data: list[T]
    pagination: PaginationMeta


class SuccessResponse(BaseModel, Generic[T]):
    """Success response wrapper."""

    data: T
    message: str | None = None


class JobResponse(BaseModel):
    """Job response for async operations."""

    job_id: str = Field(..., examples=["job-abc-123"])
    status: str = Field(..., examples=["queued"])
    progress: int | None = Field(None, examples=[0])
    message: str | None = Field(None, examples=["Job queued for processing"])
    result_url: str | None = Field(None, examples=["/api/v1/discover/results?job_id=job-abc-123"])
    created_at: str = Field(..., examples=["2026-07-24T04:00:00Z"])
    completed_at: str | None = Field(None, examples=["2026-07-24T04:05:00Z"])


class HealthResponse(BaseModel):
    """Health check response."""

    status: str = Field(..., examples=["healthy"])
    version: str = Field(..., examples=["1.0.0"])
    timestamp: str = Field(..., examples=["2026-07-24T04:00:00Z"])
    checks: dict[str, str] = Field(
        default_factory=dict,
        examples=[{"database": "healthy", "redis": "healthy"}],
    )


class ReadinessResponse(BaseModel):
    """Readiness check response."""

    ready: bool = Field(..., examples=[True])
    checks: dict[str, str] = Field(
        default_factory=dict,
        examples=[{"database": "ready", "migrations": "up_to_date"}],
    )
