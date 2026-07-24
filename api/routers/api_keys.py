"""API Keys router for LeadForge AI API."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field

from api.dependencies import get_current_user
from api.responses import SuccessResponse
from api.versioning import VersionedAPIRoute

router = APIRouter(prefix="/auth/api-keys", tags=["API Keys"], route_class=VersionedAPIRoute)


class ApiKeyCreateRequest(BaseModel):
    """API key create request schema."""

    name: str = Field(..., description="API key name", max_length=100)


class ApiKeyResponse(BaseModel):
    """API key response schema."""

    id: str = Field(..., description="API key ID")
    name: str = Field(..., description="API key name")
    key_prefix: str = Field(..., description="API key prefix (last 4 chars)")
    created_at: str = Field(..., description="Creation timestamp")
    last_used_at: str | None = Field(None, description="Last used timestamp")
    is_active: bool = Field(..., description="Whether the key is active")


# In-memory store for API keys (replace with database in production)
_API_KEYS: dict[str, dict[str, Any]] = {}


@router.get("", response_model=list[ApiKeyResponse], summary="List API keys")
async def list_api_keys(
    request: Request,
    current_user: dict = Depends(get_current_user),
) -> list[ApiKeyResponse]:
    """List all API keys for the current user.

    Args:
        request: FastAPI request.
        current_user: Current authenticated user.

    Returns:
        List of API key responses.
    """
    user_id = current_user.get("id", "default")
    user_keys = [k for k in _API_KEYS.values() if k.get("user_id") == user_id]

    return [
        ApiKeyResponse(
            id=key["id"],
            name=key["name"],
            key_prefix=key["key_prefix"],
            created_at=key["created_at"],
            last_used_at=key.get("last_used_at"),
            is_active=key.get("is_active", True),
        )
        for key in user_keys
    ]


@router.post("", response_model=ApiKeyResponse, summary="Create API key")
async def create_api_key(
    request: Request,
    key_request: ApiKeyCreateRequest,
    current_user: dict = Depends(get_current_user),
) -> ApiKeyResponse:
    """Create a new API key.

    Args:
        request: FastAPI request.
        key_request: API key creation request.
        current_user: Current authenticated user.

    Returns:
        Created API key response.
    """
    import secrets

    user_id = current_user.get("id", "default")
    now = datetime.utcnow()

    # Generate a unique API key
    raw_key = f"lfk_{secrets.token_urlsafe(32)}"
    key_prefix = raw_key[-4:]

    api_key = {
        "id": f"key-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}",
        "user_id": user_id,
        "name": key_request.name,
        "key_prefix": key_prefix,
        "raw_key": raw_key,
        "created_at": now.isoformat(),
        "last_used_at": None,
        "is_active": True,
    }
    _API_KEYS[api_key["id"]] = api_key

    return ApiKeyResponse(
        id=api_key["id"],
        name=api_key["name"],
        key_prefix=api_key["key_prefix"],
        created_at=api_key["created_at"],
        last_used_at=api_key.get("last_used_at"),
        is_active=api_key.get("is_active", True),
    )


@router.delete("/{key_id}", response_model=SuccessResponse[dict], summary="Delete API key")
async def delete_api_key(
    request: Request,
    key_id: str,
    current_user: dict = Depends(get_current_user),
) -> SuccessResponse[dict]:
    """Delete an API key.

    Args:
        request: FastAPI request.
        key_id: API key ID.
        current_user: Current authenticated user.

    Returns:
        Success response.
    """
    if key_id not in _API_KEYS:
        raise HTTPException(status_code=404, detail=f"API key not found: {key_id}")

    key = _API_KEYS[key_id]
    user_id = current_user.get("id", "default")

    if key.get("user_id") != user_id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this API key")

    del _API_KEYS[key_id]

    return SuccessResponse(data={"message": f"API key {key_id} deleted successfully"})