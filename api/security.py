"""Security utilities for LeadForge AI API."""

from __future__ import annotations

from typing import Optional
import os

from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel, Field, ValidationError


# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT settings
ALGORITHM = "RS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 15
REFRESH_TOKEN_EXPIRE_DAYS = 7


class TokenData(BaseModel):
    """Token payload data."""

    sub: str = Field(..., description="Subject (user ID)")
    email: str | None = None
    role: str = Field(default="user", description="User role")
    tenant_id: str | None = Field(None, description="Tenant ID for multi-tenancy")
    type: str = Field(..., description="Token type (access or refresh)")
    exp: int | None = Field(None, description="Expiration timestamp")


def hash_password(password: str) -> str:
    """Hash a password.

    Args:
        password: Plain text password.

    Returns:
        Hashed password.
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash.

    Args:
        plain_password: Plain text password.
        hashed_password: Hashed password.

    Returns:
        True if password matches, False otherwise.
    """
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(
    user_id: str,
    email: str | None = None,
    role: str = "user",
    tenant_id: str | None = None,
) -> str:
    """Create a JWT access token.

    Args:
        user_id: User identifier.
        email: User email.
        role: User role.
        tenant_id: Tenant ID for multi-tenancy.

    Returns:
        JWT access token string.
    """
    from datetime import datetime, timedelta

    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    payload = {
        "sub": user_id,
        "email": email,
        "role": role,
        "tenant_id": tenant_id,
        "exp": int(expire.timestamp()),
        "type": "access",
    }

    return jwt.encode(payload, get_private_key(), algorithm=ALGORITHM)


def create_refresh_token(user_id: str) -> str:
    """Create a JWT refresh token.

    Args:
        user_id: User identifier.

    Returns:
        JWT refresh token string.
    """
    from datetime import datetime, timedelta

    expire = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)

    payload = {
        "sub": user_id,
        "exp": int(expire.timestamp()),
        "type": "refresh",
    }

    return jwt.encode(payload, get_private_key(), algorithm=ALGORITHM)


def decode_token(token: str) -> TokenData | None:
    """Decode and validate a JWT token.

    Args:
        token: JWT token string.

    Returns:
        TokenData if valid, None otherwise.
    """
    try:
        payload = jwt.decode(token, get_public_key(), algorithms=[ALGORITHM])
        return TokenData(**payload)
    except (JWTError, ValidationError):
        return None


def get_private_key() -> str:
    """Get JWT private key from environment.

    Returns:
        Private key string.

    Raises:
        ValueError: If JWT_PRIVATE_KEY is not set.
    """
    key = os.environ.get("JWT_PRIVATE_KEY")
    if not key:
        raise ValueError("JWT_PRIVATE_KEY environment variable is required")
    return key


def get_public_key() -> str:
    """Get JWT public key from environment.

    Returns:
        Public key string.

    Raises:
        ValueError: If JWT_PUBLIC_KEY is not set.
    """
    key = os.environ.get("JWT_PUBLIC_KEY")
    if not key:
        raise ValueError("JWT_PUBLIC_KEY environment variable is required")
    return key
