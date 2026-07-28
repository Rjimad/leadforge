"""Dependency injection for LeadForge AI API."""

from __future__ import annotations

from typing import Generator, Optional

from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session

from api.exceptions import AuthenticationError
from api.security import decode_token
from config import settings
from database.connection import get_db

# ============================================================================
# Database Dependencies
# ============================================================================


def get_database() -> Generator[Session, None, None]:
    """Get database session dependency.

    Yields:
        Database session.
    """
    db = next(get_db())
    try:
        yield db
    finally:
        db.close()


# ============================================================================
# Authentication Dependencies
# ============================================================================


async def get_current_user(request: Request) -> dict:
    """Get current authenticated user from JWT token.

    Args:
        request: FastAPI request.

    Returns:
        User data dictionary.

    Raises:
        HTTPException: If authentication fails.
    """
    # Get token from Authorization header
    authorization = request.headers.get("Authorization")
    if not authorization:
        raise AuthenticationError("Missing authorization header")

    # Extract token
    parts = authorization.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise AuthenticationError("Invalid authorization header format")

    token = parts[1]

    # Decode token
    token_data = decode_token(token)
    if not token_data:
        raise AuthenticationError("Invalid or expired token")

    # Check token type
    if token_data.type != "access":
        raise AuthenticationError("Invalid token type")

    # Return user data
    return {
        "id": token_data.sub,
        "email": token_data.email,
        "role": token_data.role,
        "tenant_id": token_data.tenant_id,
    }


async def get_current_active_user(
    current_user: dict = Depends(get_current_user),
) -> dict:
    """Get current active user.

    Args:
        current_user: Current user from get_current_user.

    Returns:
        Active user data.

    Raises:
        HTTPException: If user is inactive.
    """
    # In a real application, check if user is active in database
    # For now, just return the user
    return current_user


def require_role(required_role: str):
    """Dependency factory for role-based access control.

    Args:
        required_role: Required role (admin, user, readonly).

    Returns:
        Dependency function.
    """

    async def check_role(current_user: dict = Depends(get_current_active_user)) -> dict:
        """Check if user has required role.

        Args:
            current_user: Current user data.

        Returns:
            User data if authorized.

        Raises:
            HTTPException: If user lacks required role.
        """
        user_role = current_user.get("role", "user")

        # Admin can access everything
        if user_role == "admin":
            return current_user

        # Check if user has required role
        if user_role != required_role and required_role != "user":
            from api.exceptions import AuthorizationError

            raise AuthorizationError(f"Role '{required_role}' required")

        return current_user

    return check_role


def require_admin():
    """Dependency that requires admin role."""
    return require_role("admin")


def require_readonly():
    """Dependency that requires readonly role or higher."""
    return require_role("readonly")


# ============================================================================
# Service Dependencies
# ============================================================================


def get_discovery_engine():
    """Get discovery engine instance.

    Returns:
        DiscoveryEngine instance.
    """
    from discovery.engine import DiscoveryEngine

    return DiscoveryEngine()


def get_analysis_orchestrator():
    """Get analysis orchestrator instance.

    Returns:
        AnalysisOrchestrator instance.
    """
    from core.orchestrator import AnalysisOrchestrator

    return AnalysisOrchestrator()


def get_qualification_engine():
    """Get qualification engine instance.

    Returns:
        QualificationEngine instance.
    """
    from qualification.qualification_engine import QualificationEngine

    return QualificationEngine()


def get_report_generator():
    """Get report generator instance.

    Returns:
        ReportGenerator instance.
    """
    from reports.generator import ReportGenerator

    return ReportGenerator()


def get_pipeline():
    """Get pipeline instance.

    Returns:
        Pipeline instance.
    """
    from automation.pipeline import Pipeline

    return Pipeline()


# ============================================================================
# Optional Dependencies
# ============================================================================


def get_gemini_client() -> Optional[object]:
    """Get Gemini client instance if available.

    Returns:
        GeminiClient instance or None.
    """
    try:
        from ai.gemini_client import GeminiClient

        return GeminiClient()
    except Exception:
        return None
