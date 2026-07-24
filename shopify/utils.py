"""Shopify utility functions.

Shared utilities for Shopify analysis modules.
"""

from __future__ import annotations

import re
from typing import Any


def extract_domain(url: str) -> str:
    """Extract domain from URL.

    Args:
        url: URL to extract domain from.

    Returns:
        Domain string.
    """
    from urllib.parse import urlparse

    parsed = urlparse(url)
    domain = parsed.netloc or parsed.path
    return domain.replace("www.", "")


def is_shopify_url(url: str) -> bool:
    """Check if URL is a Shopify store.

    Args:
        url: URL to check.

    Returns:
        True if URL appears to be a Shopify store.
    """
    shopify_indicators = [
        "myshopify.com",
        "shopify.com",
        "/products/",
        "/collections/",
        "/cart/",
        "/checkout/",
    ]
    return any(indicator in url.lower() for indicator in shopify_indicators)


def normalize_url(url: str) -> str:
    """Normalize URL for comparison.

    Args:
        url: URL to normalize.

    Returns:
        Normalized URL.
    """
    url = url.strip().lower()
    if url.endswith("/"):
        url = url[:-1]
    return url


def extract_text_from_html(html: str) -> str:
    """Extract text content from HTML.

    Args:
        html: HTML content.

    Returns:
        Extracted text.
    """
    # Remove script and style elements
    html = re.sub(r"<script[^>]*>.*?</script>", "", html, flags=re.DOTALL | re.IGNORECASE)
    html = re.sub(r"<style[^>]*>.*?</style>", "", html, flags=re.DOTALL | re.IGNORECASE)

    # Remove HTML tags
    text = re.sub(r"<[^>]+>", " ", html)

    # Clean up whitespace
    text = re.sub(r"\s+", " ", text).strip()

    return text


def calculate_text_metrics(text: str) -> dict[str, Any]:
    """Calculate basic text metrics.

    Args:
        text: Text to analyze.

    Returns:
        Dictionary of metrics.
    """
    words = text.split()
    sentences = re.split(r"[.!?]+", text)
    sentences = [s.strip() for s in sentences if s.strip()]

    return {
        "word_count": len(words),
        "sentence_count": len(sentences),
        "avg_sentence_length": len(words) / len(sentences) if sentences else 0,
        "character_count": len(text),
    }


def merge_dicts(*dicts: dict[str, Any]) -> dict[str, Any]:
    """Merge multiple dictionaries.

    Args:
        *dicts: Dictionaries to merge.

    Returns:
        Merged dictionary.
    """
    result = {}
    for d in dicts:
        result.update(d)
    return result


def filter_none_values(data: dict[str, Any]) -> dict[str, Any]:
    """Filter out None values from dictionary.

    Args:
        data: Input dictionary.

    Returns:
        Dictionary with None values removed.
    """
    return {k: v for k, v in data.items() if v is not None}
