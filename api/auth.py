"""Authentication router for LeadForge AI API."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from pydantic import BaseModel, Field

from api.dependencies import get_current_user
from api.responses import SuccessResponse
from api.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from config import settings

router = APIRouter(prefix="/auth", tags=["Authentication"])


class LoginRequest(BaseModel):
    """Login request schema."""

    email: str = Field(..., description="User email")
    password: str = Field(..., description="User password")


class LoginResponse(BaseModel):
    """Login response schema."""

    access_token: str = Field(..., description="JWT access token")
    refresh_token: str = Field(..., description="JWT refresh token")
    token_type: str = Field(default="bearer", description="Token type")
    expires_in: int = Field(..., description="Access token expiration in seconds")
    user: dict[str, Any] = Field(..., description="User profile")


class RefreshTokenRequest(BaseModel):
    """Refresh token request schema."""

    refresh_token: str = Field(..., description="Refresh token")


class RefreshTokenResponse(BaseModel):
    """Refresh token response schema."""

    access_token: str = Field(..., description="New JWT access token")
    token_type: str = Field(default="bearer", description="Token type")
    expires_in: int = Field(..., description="Access token expiration in seconds")


class UserProfileResponse(BaseModel):
    """User profile response schema."""

    id: str = Field(..., description="User ID")
    email: str = Field(..., description="User email")
    role: str = Field(..., description="User role")
    tenant_id: str | None = Field(None, description="Tenant ID")
    created_at: datetime = Field(..., description="Account creation timestamp")


# In-memory user store for demo purposes
# In production, this would be a database
_USERS: dict[str, dict[str, Any]] = {}
_REFRESH_TOKENS: dict[str, str] = {}  # token -> user_id


def _create_user(email: str, password: str) -> dict[str, Any]:
    """Create a new user (demo only).

    Args:
        email: User email.
        password: User password.

    Returns:
        User dictionary.

    Raises:
        HTTPException: If email already registered.
    """
    if email in _USERS:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
        )
    user_id = f"user-{len(_USERS) + 1}"
    user = {
        "id": user_id,
        "email": email,
        "role": "user",
        "tenant_id": None,
        "password_hash": hash_password(password),
        "created_at": datetime.utcnow(),
    }
    _USERS[email] = user
    return user


def _create_tokens(user: dict[str, Any], response: Response) -> tuple[str, str]:
    """Create and store JWT tokens for a user.

    Args:
        user: User dictionary.
        response: FastAPI response for setting cookies.

    Returns:
        Tuple of (access_token, refresh_token).
    """
    access_token = create_access_token(
        user_id=user["id"],
        email=user["email"],
        role=user["role"],
        tenant_id=user.get("tenant_id"),
    )
    refresh_token = create_refresh_token(user_id=user["id"])
    _REFRESH_TOKENS[refresh_token] = user["id"]
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=settings.debug is False,
        samesite="lax",
        max_age=7 * 24 * 60 * 60,
    )
    return access_token, refresh_token


@router.post("/register", response_model=LoginResponse, status_code=201, summary="Register user")
async def register(
    request: Request,
    response: Response,
    login_data: LoginRequest,
) -> LoginResponse:
    """Register a new user and return JWT tokens.

    Args:
        request: FastAPI request.
        response: FastAPI response.
        login_data: Registration credentials.

    Returns:
        Login response with tokens.

    Raises:
        HTTPException: If email already registered.
    """
    user = _create_user(login_data.email, login_data.password)
    access_token, refresh_token = _create_tokens(user, response)
    return LoginResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=15 * 60,
        user={
            "id": user["id"],
            "email": user["email"],
            "role": user["role"],
            "tenant_id": user.get("tenant_id"),
        },
    )


@router.post("/login", response_model=LoginResponse, summary="Login user")
async def login(
    request: Request,
    response: Response,
    login_data: LoginRequest,
) -> LoginResponse:
    """Authenticate user and return JWT tokens.

    Args:
        request: FastAPI request.
        response: FastAPI response.
        login_data: Login credentials.

    Returns:
        Login response with tokens.

    Raises:
        HTTPException: If authentication fails.
    """
    # Get user
    user = _USERS.get(login_data.email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    # Verify password
    if not verify_password(login_data.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    # Create tokens
    access_token, refresh_token = _create_tokens(user, response)

    return LoginResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=15 * 60,  # 15 minutes
        user={
            "id": user["id"],
            "email": user["email"],
            "role": user["role"],
            "tenant_id": user.get("tenant_id"),
        },
    )


@router.post("/refresh", response_model=RefreshTokenResponse, summary="Refresh access token")
async def refresh(
    request: Request,
    response: Response,
    refresh_data: RefreshTokenRequest,
) -> RefreshTokenResponse:
    """Refresh access token using refresh token.

    Args:
        request: FastAPI request.
        response: FastAPI response.
        refresh_data: Refresh token.

    Returns:
        New access token.

    Raises:
        HTTPException: If refresh token is invalid.
    """
    # Decode refresh token
    token_data = decode_token(refresh_data.refresh_token)
    if not token_data or token_data.type != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
        )

    # Verify refresh token is stored
    user_id = _REFRESH_TOKENS.get(refresh_data.refresh_token)
    if not user_id or user_id != token_data.sub:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
        )

    # Get user
    user = next((u for u in _USERS.values() if u["id"] == user_id), None)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )

    # Create new access token
    access_token = create_access_token(
        user_id=user["id"],
        email=user["email"],
        role=user["role"],
        tenant_id=user.get("tenant_id"),
    )

    return RefreshTokenResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=15 * 60,  # 15 minutes
    )


@router.post("/logout", summary="Logout user")
async def logout(
    request: Request,
    response: Response,
    current_user: dict = Depends(get_current_user),
) -> SuccessResponse[dict]:
    """Logout user by invalidating refresh token.

    Args:
        request: FastAPI request.
        response: FastAPI response.
        current_user: Current authenticated user.

    Returns:
        Success response.
    """
    # Get refresh token from cookie
    refresh_token = request.cookies.get("refresh_token")
    if refresh_token and refresh_token in _REFRESH_TOKENS:
        del _REFRESH_TOKENS[refresh_token]

    # Clear cookie
    response.delete_cookie(key="refresh_token")

    return SuccessResponse(data={"message": "Logged out successfully"})


@router.get("/me", response_model=UserProfileResponse, summary="Get current user profile")
async def get_me(current_user: dict = Depends(get_current_user)) -> UserProfileResponse:
    """Get current user profile.

    Args:
        current_user: Current authenticated user.

    Returns:
        User profile.
    """
    return UserProfileResponse(
        id=current_user["id"],
        email=current_user["email"],
        role=current_user["role"],
        tenant_id=current_user.get("tenant_id"),
        created_at=datetime.utcnow(),  # In production, get from database
    )


class ProfileUpdateRequest(BaseModel):
    """Profile update request schema."""

    name: str | None = None
    company: str | None = None
    role: str | None = None
    notifications: dict[str, Any] | None = None
    preferences: dict[str, Any] | None = None


class ProfileResponse(BaseModel):
    """Profile response schema."""

    id: str
    email: str
    role: str
    tenant_id: str | None
    created_at: datetime
    name: str | None = None
    company: str | None = None
    notifications: dict[str, Any] | None = None
    preferences: dict[str, Any] | None = None


@router.put("/me", response_model=SuccessResponse[ProfileResponse], summary="Update profile")
async def update_profile(
    request: Request,
    profile_data: ProfileUpdateRequest,
    current_user: dict = Depends(get_current_user),
) -> SuccessResponse[ProfileResponse]:
    """Update user profile.

    Args:
        request: FastAPI request.
        profile_data: Profile update data.
        current_user: Current authenticated user.

    Returns:
        Updated profile response.
    """
    profile = ProfileResponse(
        id=current_user.get("id", ""),
        email=current_user.get("email", ""),
        role=current_user.get("role", ""),
        tenant_id=current_user.get("tenant_id"),
        created_at=datetime.utcnow(),
        name=profile_data.name,
        company=profile_data.company,
        notifications=profile_data.notifications,
        preferences=profile_data.preferences,
    )

    return SuccessResponse(data=profile)
