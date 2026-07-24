"""Helper utilities for LeadForge AI."""

from __future__ import annotations

import re
from datetime import datetime
from typing import Any
from uuid import UUID, uuid4

from utils.logging_config import get_logger

logger = get_logger(__name__)


def generate_uuid() -> str:
    """Generate a new UUID string.

    Returns:
        UUID string.
    """
    return str(uuid4())


def truncate_text(text: str | None, max_length: int = 100, suffix: str = "...") -> str:
    """Truncate text to maximum length.

    Args:
        text: Text to truncate.
        max_length: Maximum length.
        suffix: Suffix to add if truncated.

    Returns:
        Truncated text.
    """
    if not text:
        return ""

    if len(text) <= max_length:
        return text

    return text[:max_length - len(suffix)] + suffix


def format_score(score: float | None, max_score: float = 100.0) -> str:
    """Format a score for display.

    Args:
        score: Score value.
        max_score: Maximum possible score.

    Returns:
        Formatted score string.
    """
    if score is None:
        return "N/A"

    percentage = (score / max_score) * 100
    return f"{score:.1f}/100 ({percentage:.0f}%)"


def format_datetime(dt: datetime | None) -> str:
    """Format datetime for display.

    Args:
        dt: Datetime to format.

    Returns:
        Formatted datetime string.
    """
    if dt is None:
        return "N/A"

    return dt.strftime("%Y-%m-%d %H:%M:%S")


def clean_dict(data: dict[str, Any]) -> dict[str, Any]:
    """Clean dictionary by removing None values and empty strings.

    Args:
        data: Dictionary to clean.

    Returns:
        Cleaned dictionary.
    """
    return {k: v for k, v in data.items() if v is not None and v != ""}


def chunk_list(lst: list[Any], chunk_size: int) -> list[list[Any]]:
    """Split list into chunks.

    Args:
        lst: List to split.
        chunk_size: Size of each chunk.

    Returns:
        List of chunks.
    """
    return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]


def extract_domain(url: str) -> str | None:
    """Extract domain from URL.

    Args:
        url: URL to extract domain from.

    Returns:
        Domain or None if invalid.
    """
    try:
        from urllib.parse import urlparse
        parsed = urlparse(url)
        return parsed.netloc or None
    except Exception:
        return None


def is_shopify_domain(domain: str) -> bool:
    """Check if domain is a Shopify domain.

    Args:
        domain: Domain to check.

    Returns:
        True if Shopify domain, False otherwise.
    """
    if not domain:
        return False

    domain_lower = domain.lower()
    return "myshopify.com" in domain_lower or domain_lower.endswith(".myshopify.com")
