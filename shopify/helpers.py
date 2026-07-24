"""Shopify helper functions.

Helper functions for Shopify analysis modules.
"""

from __future__ import annotations

import re
from typing import Any


def clean_html(html: str) -> str:
    """Clean HTML content for analysis.

    Args:
        html: Raw HTML content.

    Returns:
        Cleaned HTML content.
    """
    # Remove comments
    html = re.sub(r"<!--.*?-->", "", html, flags=re.DOTALL)

    # Remove script and style tags with content
    html = re.sub(r"<script[^>]*>.*?</script>", "", html, flags=re.DOTALL | re.IGNORECASE)
    html = re.sub(r"<style[^>]*>.*?</style>", "", html, flags=re.DOTALL | re.IGNORECASE)

    # Remove inline event handlers
    html = re.sub(r'\s*on\w+="[^"]*"', "", html, flags=re.IGNORECASE)
    html = re.sub(r"\s*on\w+='[^']*'", "", html, flags=re.IGNORECASE)

    return html


def extract_meta_tags(html: str) -> dict[str, str]:
    """Extract meta tags from HTML.

    Args:
        html: HTML content.

    Returns:
        Dictionary of meta tag names to content.
    """
    meta_tags = {}

    # Standard meta tags
    patterns = [
        r'<meta[^>]*name=["\']([^"\']+)["\'][^>]*content=["\']([^"\']+)["\']',
        r'<meta[^>]*content=["\']([^"\']+)["\'][^>]*name=["\']([^"\']+)["\']',
        r'<meta[^>]*property=["\']([^"\']+)["\'][^>]*content=["\']([^"\']+)["\']',
        r'<meta[^>]*content=["\']([^"\']+)["\'][^>]*property=["\']([^"\']+)["\']',
    ]

    for pattern in patterns:
        matches = re.findall(pattern, html, re.IGNORECASE)
        for name, content in matches:
            meta_tags[name.lower()] = content

    return meta_tags


def extract_links(html: str, base_url: str = "") -> list[dict[str, str]]:
    """Extract links from HTML.

    Args:
        html: HTML content.
        base_url: Base URL for resolving relative links.

    Returns:
        List of link dictionaries.
    """
    links = []
    pattern = r'<a[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>'

    for match in re.findall(pattern, html, re.DOTALL | re.IGNORECASE):
        href, text = match
        text = re.sub(r"<[^>]+>", "", text).strip()

        links.append({
            "href": href,
            "text": text[:100] if text else "",
        })

    return links


def extract_images(html: str) -> list[dict[str, str]]:
    """Extract images from HTML.

    Args:
        html: HTML content.

    Returns:
        List of image dictionaries.
    """
    images = []
    pattern = r'<img[^>]*src=["\']([^"\']+)["\'][^>]*>'

    for match in re.findall(pattern, html, re.IGNORECASE):
        images.append({
            "src": match,
        })

    return images


def calculate_readability_score(text: str) -> float:
    """Calculate simple readability score.

    Args:
        text: Text to analyze.

    Returns:
        Readability score (0-100).
    """
    words = text.split()
    if not words:
        return 0.0

    sentences = re.split(r"[.!?]+", text)
    sentences = [s.strip() for s in sentences if s.strip()]

    if not sentences:
        return 0.0

    avg_sentence_length = len(words) / len(sentences)
    avg_word_length = sum(len(w) for w in words) / len(words)

    # Simple readability formula
    score = 100 - (avg_sentence_length * 2) - (avg_word_length * 10)
    return max(0, min(100, score))


def is_mobile_friendly(html: str) -> bool:
    """Check if page is mobile friendly.

    Args:
        html: HTML content.

    Returns:
        True if page appears mobile friendly.
    """
    indicators = [
        r'<meta[^>]*name="viewport"',
        r"@media.*max-width",
        r"mobile.*menu",
        r"hamburger",
        r"drawer.*nav",
    ]

    return any(re.search(p, html, re.IGNORECASE) for p in indicators)


def get_page_speed_estimate(html: str, css: str = "", js: str = "") -> dict[str, Any]:
    """Estimate page speed based on content.

    Args:
        html: HTML content.
        css: CSS content.
        js: JavaScript content.

    Returns:
        Page speed estimate dictionary.
    """
    total_size = len(html) + len(css) + len(js)

    # Count resources
    img_count = len(re.findall(r"<img", html, re.IGNORECASE))
    script_count = len(re.findall(r"<script", html, re.IGNORECASE))
    style_count = len(re.findall(r"<style", html, re.IGNORECASE))

    # Estimate load time (very rough)
    estimated_load_time = total_size / 10000  # Very rough estimate

    return {
        "total_size_bytes": total_size,
        "image_count": img_count,
        "script_count": script_count,
        "style_count": style_count,
        "estimated_load_time_seconds": round(estimated_load_time, 2),
        "has_lazy_loading": bool(re.search(r'loading="lazy"', html, re.IGNORECASE)),
    }
