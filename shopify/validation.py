"""Shopify validation utilities.

Validation functions for Shopify analysis data.
"""

from __future__ import annotations

import re
from typing import Any


def validate_url(url: str) -> bool:
    """Validate URL format.

    Args:
        url: URL to validate.

    Returns:
        True if URL is valid.
    """
    url_pattern = re.compile(
        r"^https?://"  # http:// or https://
        r"(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|"  # domain
        r"localhost|"  # localhost
        r"\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})"  # IP
        r"(?::\d+)?"  # optional port
        r"(?:/?|[/?]\S+)$",
        re.IGNORECASE,
    )
    return bool(url_pattern.match(url))


def validate_product_data(product: dict[str, Any]) -> bool:
    """Validate product data.

    Args:
        product: Product data dictionary.

    Returns:
        True if product data is valid.
    """
    required_fields = ["title", "url"]
    return all(field in product for field in required_fields)


def validate_collection_data(collection: dict[str, Any]) -> bool:
    """Validate collection data.

    Args:
        collection: Collection data dictionary.

    Returns:
        True if collection data is valid.
    """
    required_fields = ["title", "url"]
    return all(field in collection for field in required_fields)


def validate_store_data(store: dict[str, Any]) -> bool:
    """Validate store data.

    Args:
        store: Store data dictionary.

    Returns:
        True if store data is valid.
    """
    required_fields = ["url", "domain"]
    return all(field in store for field in required_fields)


def validate_score(score: float, min_val: float = 0.0, max_val: float = 100.0) -> bool:
    """Validate score value.

    Args:
        score: Score value.
        min_val: Minimum allowed value.
        max_val: Maximum allowed value.

    Returns:
        True if score is valid.
    """
    return min_val <= score <= max_val


def validate_severity(severity: str) -> bool:
    """Validate severity level.

    Args:
        severity: Severity string.

    Returns:
        True if severity is valid.
    """
    valid_severities = ["critical", "high", "medium", "low", "info"]
    return severity.lower() in valid_severities


def validate_priority(priority: str) -> bool:
    """Validate priority level.

    Args:
        priority: Priority string.

    Returns:
        True if priority is valid.
    """
    valid_priorities = ["high", "medium", "low"]
    return priority.lower() in valid_priorities


def sanitize_text(text: str, max_length: int = 1000) -> str:
    """Sanitize text for safe processing.

    Args:
        text: Input text.
        max_length: Maximum length.

    Returns:
        Sanitized text.
    """
    if not text:
        return ""

    # Remove control characters
    text = "".join(char for char in text if ord(char) >= 32 or char in "\n\t")

    # Truncate if too long
    if len(text) > max_length:
        text = text[:max_length] + "..."

    return text.strip()
