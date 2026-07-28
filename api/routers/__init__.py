"""API routers for LeadForge AI."""

from .automation import router as automation_router
from .audits import router as audits_router
from api.auth import router as auth_router
from .api_keys import router as api_keys_router
from .billing import router as billing_router
from .campaigns import router as campaigns_router
from .discover import router as discover_router
from .health import router as health_router
from .leads import router as leads_router
from .logs import router as logs_router
from .metrics import router as metrics_router
from .notifications import router as notifications_router
from .organizations import router as organizations_router
from .outreach import router as outreach_router
from .qualification import router as qualification_router
from .reports import router as reports_router
from .stores import router as stores_router
from .team import router as team_router

__all__ = [
    "automation_router",
    "audits_router",
    "auth_router",
    "api_keys_router",
    "billing_router",
    "campaigns_router",
    "discover_router",
    "health_router",
    "leads_router",
    "logs_router",
    "metrics_router",
    "notifications_router",
    "organizations_router",
    "outreach_router",
    "qualification_router",
    "reports_router",
    "stores_router",
    "team_router",
]
