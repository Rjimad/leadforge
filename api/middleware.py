"""Middleware for LeadForge AI API."""

from __future__ import annotations

import os
from typing import Callable

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware

from config import settings


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Middleware to add security headers."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Add security headers to response.

        Args:
            request: Incoming request.
            call_next: Next middleware/handler.

        Returns:
            Response with security headers.
        """
        response = await call_next(request)

        # Security headers
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        response.headers["Content-Security-Policy"] = "default-src 'self'; img-src 'self' data: https:; script-src 'self' 'unsafe-inline' 'unsafe-eval'; style-src 'self' 'unsafe-inline'"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"

        return response


class RequestSizeLimitMiddleware(BaseHTTPMiddleware):
    """Middleware to limit request size."""

    def __init__(self, app: FastAPI, max_size: int = 10 * 1024 * 1024) -> None:
        """Initialize middleware.

        Args:
            app: FastAPI application.
            max_size: Maximum request size in bytes (default 10MB).
        """
        super().__init__(app)
        self.max_size = max_size

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Check request size.

        Args:
            request: Incoming request.
            call_next: Next middleware/handler.

        Returns:
            Response or 413 error.
        """
        content_length = request.headers.get("content-length")
        if content_length and int(content_length) > self.max_size:
            from api.exceptions import LeadForgeException

            raise LeadForgeException(
                message=f"Request too large. Maximum size is {self.max_size} bytes.",
                code="REQUEST_TOO_LARGE",
                status_code=413,
            )

        return await call_next(request)


def setup_cors(app: FastAPI) -> None:
    """Setup CORS middleware.

    Args:
        app: FastAPI application.
    """
    # Get allowed origins from environment
    allowed_origins_str = os.environ.get("ALLOWED_ORIGINS", "http://localhost:3000,http://localhost:5173")
    allowed_origins = [origin.strip() for origin in allowed_origins_str.split(",")]

    app.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"],
        allow_headers=["*"],
        expose_headers=["X-Request-ID", "X-RateLimit-Limit", "X-RateLimit-Remaining", "X-RateLimit-Reset"],
    )


def setup_middleware(app: FastAPI) -> None:
    """Setup all middleware.

    Args:
        app: FastAPI application.
    """
    # CORS must be first
    setup_cors(app)

    # Security headers
    app.add_middleware(SecurityHeadersMiddleware)

    # Request size limit
    app.add_middleware(RequestSizeLimitMiddleware, max_size=10 * 1024 * 1024)

    # Correlation ID and logging
    from api.logging import CorrelationIdMiddleware, RequestLoggingMiddleware

    app.add_middleware(CorrelationIdMiddleware)
    app.add_middleware(RequestLoggingMiddleware)
