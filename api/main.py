"""Main FastAPI application for LeadForge AI."""

from __future__ import annotations

from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI
from config import settings

from api.middleware import setup_middleware
from api.routers import (
    automation_router,
    audits_router,
    auth_router,
    api_keys_router,
    billing_router,
    campaigns_router,
    discover_router,
    health_router,
    leads_router,
    logs_router,
    metrics_router,
    notifications_router,
    organizations_router,
    outreach_router,
    qualification_router,
    reports_router,
    stores_router,
    team_router,
)
from database.connection import init_db
from utils.logging_config import setup_logging

# Setup logging
setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler.

    Args:
        app: FastAPI application.
    """
    # Startup
    print(f"Starting {settings.app_name} v{settings.app_version}")
    init_db()
    yield
    # Shutdown
    print(f"Shutting down {settings.app_name}")


# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    description="AI-powered Shopify Lead Generation System - Production REST API",
    version=settings.app_version,
    docs_url="/api/v1/docs",
    redoc_url="/api/v1/redoc",
    openapi_url="/api/v1/openapi.json",
    lifespan=lifespan,
)

# Setup middleware
setup_middleware(app)


# ============================================================================
# Health & Metrics Endpoints (no auth required)
# ============================================================================


@app.get("/health", tags=["Health"])
async def health() -> dict[str, str]:
    """Health check endpoint.

    Returns:
        Health status.
    """
    return {
        "status": "healthy",
        "version": settings.app_version,
        "timestamp": datetime.utcnow().isoformat(),
    }


@app.get("/ready", tags=["Health"])
async def readiness() -> dict[str, bool]:
    """Readiness check endpoint.

    Returns:
        Readiness status.
    """
    return {"ready": True}


# ============================================================================
# API Routes
# ============================================================================


# Include routers (API routes under /api/v1 prefix)
app.include_router(auth_router, prefix="/api/v1")
app.include_router(api_keys_router, prefix="/api/v1")
app.include_router(billing_router, prefix="/api/v1")
app.include_router(campaigns_router, prefix="/api/v1")
app.include_router(discover_router, prefix="/api/v1")
app.include_router(leads_router, prefix="/api/v1")
app.include_router(logs_router, prefix="/api/v1")
app.include_router(metrics_router, prefix="/api/v1")
app.include_router(notifications_router, prefix="/api/v1")
app.include_router(organizations_router, prefix="/api/v1")
app.include_router(outreach_router, prefix="/api/v1")
app.include_router(qualification_router, prefix="/api/v1")
app.include_router(reports_router, prefix="/api/v1")
app.include_router(stores_router, prefix="/api/v1")
app.include_router(team_router, prefix="/api/v1")
app.include_router(automation_router, prefix="/api/v1")
app.include_router(audits_router, prefix="/api/v1")

# Health endpoints (unversioned)
app.include_router(health_router)


# ============================================================================
# Root Endpoint
# ============================================================================


@app.get("/", tags=["Root"])
async def root() -> dict[str, str]:
    """Root endpoint.

    Returns:
        API information.
    """
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "docs": "/api/v1/docs",
        "redoc": "/api/v1/redoc",
    }
