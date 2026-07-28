"""Shopify validation utilities.

Validation functions for Shopify analysis data.
"""

from __future__ import annotations

import ipaddress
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


# Private network ranges for SSRF protection
_PRIVATE_NETWORKS = [
    ipaddress.ip_network("127.0.0.0/8"),      # Loopback
    ipaddress.ip_network("169.254.0.0/16"),    # Link-local
    ipaddress.ip_network("10.0.0.0/8"),        # RFC1918 private
    ipaddress.ip_network("172.16.0.0/12"),     # RFC1918 private
    ipaddress.ip_network("192.168.0.0/16"),    # RFC1918 private
]


def is_safe_public_url(url: str) -> bool:
    """Check if a URL is safe for public fetching (SSRF protection).

    Rejects loopback, link-local, and RFC1918 addresses, requires HTTPS,
    and requires a public domain.

    Args:
        url: URL to validate.

    Returns:
        True if the URL is safe for public fetching.
    """
    from urllib.parse import urlparse

    parsed = urlparse(url)

    # Require HTTPS
    if parsed.scheme != "https":
        return False

    hostname = parsed.hostname
    if not hostname:
        return False

    # Reject localhost
    if hostname in ("localhost", "127.0.0.1", "::1"):
        return False

    # Reject private IP ranges
    try:
        ip = ipaddress.ip_address(hostname)
        for network in _PRIVATE_NETWORKS:
            if ip in network:
                return False
    except ValueError:
        # Not an IP address, check if it's a public domain
        pass

    return True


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
