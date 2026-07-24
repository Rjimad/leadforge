"""Custom exceptions for LeadForge AI API."""

from __future__ import annotations

from typing import Any


class LeadForgeException(Exception):
    """Base exception for LeadForge AI API."""

    def __init__(
        self,
        message: str,
        code: str,
        status_code: int = 400,
        details: list[dict[str, Any]] | None = None,
    ) -> None:
        """Initialize exception.

        Args:
            message: Human-readable error message.
            code: Machine-readable error code.
            status_code: HTTP status code.
            details: Additional error details.
        """
        self.message = message
        self.code = code
        self.status_code = status_code
        self.details = details or []
        super().__init__(self.message)

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for JSON response."""
        return {
            "error": {
                "code": self.code,
                "message": self.message,
                "details": self.details,
            }
        }


class ValidationError(LeadForgeException):
    """Validation error."""

    def __init__(self, message: str, details: list[dict[str, Any]] | None = None) -> None:
        """Initialize validation error."""
        super().__init__(
            message=message,
            code="VALIDATION_ERROR",
            status_code=422,
            details=details,
        )


class AuthenticationError(LeadForgeException):
    """Authentication error."""

    def __init__(self, message: str = "Authentication required") -> None:
        """Initialize authentication error."""
        super().__init__(
            message=message,
            code="AUTHENTICATION_ERROR",
            status_code=401,
        )


class AuthorizationError(LeadForgeException):
    """Authorization error."""

    def __init__(self, message: str = "Insufficient permissions") -> None:
        """Initialize authorization error."""
        super().__init__(
            message=message,
            code="AUTHORIZATION_ERROR",
            status_code=403,
        )


class NotFoundError(LeadForgeException):
    """Resource not found error."""

    def __init__(self, resource: str, identifier: str) -> None:
        """Initialize not found error.

        Args:
            resource: Resource type (e.g., "store", "report").
            identifier: Resource identifier.
        """
        super().__init__(
            message=f"{resource} not found: {identifier}",
            code="NOT_FOUND",
            status_code=404,
        )


class ConflictError(LeadForgeException):
    """Conflict error."""

    def __init__(self, message: str) -> None:
        """Initialize conflict error."""
        super().__init__(
            message=message,
            code="CONFLICT",
            status_code=409,
        )


class RateLimitError(LeadForgeException):
    """Rate limit exceeded error."""

    def __init__(self, message: str = "Rate limit exceeded", retry_after: int = 60) -> None:
        """Initialize rate limit error.

        Args:
            message: Error message.
            retry_after: Seconds until rate limit resets.
        """
        super().__init__(
            message=message,
            code="RATE_LIMIT_EXCEEDED",
            status_code=429,
        )
        self.retry_after = retry_after

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for JSON response."""
        result = super().to_dict()
        result["error"]["retry_after"] = self.retry_after
        return result


class InternalServerError(LeadForgeException):
    """Internal server error."""

    def __init__(self, message: str = "Internal server error") -> None:
        """Initialize internal server error."""
        super().__init__(
            message=message,
            code="INTERNAL_SERVER_ERROR",
            status_code=500,
        )


class ServiceUnavailableError(LeadForgeException):
    """Service unavailable error."""

    def __init__(self, message: str = "Service temporarily unavailable") -> None:
        """Initialize service unavailable error."""
        super().__init__(
            message=message,
            code="SERVICE_UNAVAILABLE",
            status_code=503,
        )


class JobError(LeadForgeException):
    """Job execution error."""

    def __init__(self, job_id: str, message: str) -> None:
        """Initialize job error.

        Args:
            job_id: Job identifier.
            message: Error message.
        """
        super().__init__(
            message=f"Job {job_id} failed: {message}",
            code="JOB_ERROR",
            status_code=500,
        )
