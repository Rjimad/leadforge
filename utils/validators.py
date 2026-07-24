"""Validators for LeadForge AI."""

from __future__ import annotations

import re
from typing import Any

from urllib.parse import urlparse
from utils.logging_config import get_logger

logger = get_logger(__name__)


class URLValidator:
    """URL validation utilities."""

    @staticmethod
    def is_valid_url(url: str) -> bool:
        """Check if URL is valid.

        Args:
            url: URL to validate.

        Returns:
            True if valid, False otherwise.
        """
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except Exception:
            return False

    @staticmethod
    def is_shopify_url(url: str) -> bool:
        """Check if URL is a Shopify store.

        Args:
            url: URL to check.

        Returns:
            True if Shopify URL, False otherwise.
        """
        if not URLValidator.is_valid_url(url):
            return False

        parsed = urlparse(url)
        domain = parsed.netloc.lower()

        # Check for myshopify.com domains
        if "myshopify.com" in domain:
            return True

        # Check for shopify domains
        if domain.endswith(".myshopify.com"):
            return True

        return False

    @staticmethod
    def normalize_url(url: str) -> str:
        """Normalize URL.

        Args:
            url: URL to normalize.

        Returns:
            Normalized URL.
        """
        parsed = urlparse(url)
        # Remove trailing slash
        path = parsed.path.rstrip("/")
        # Reconstruct URL
        normalized = parsed._replace(path=path).geturl()
        return normalized


class ContentValidator:
    """Content validation utilities."""

    @staticmethod
    def is_valid_html(html: str) -> bool:
        """Check if string is valid HTML.

        Args:
            html: HTML string.

        Returns:
            True if valid HTML, False otherwise.
        """
        if not html or not isinstance(html, str):
            return False

        # Basic checks
        return "<html" in html.lower() or "<body" in html.lower() or "<div" in html.lower()

    @staticmethod
    def extract_domain(url: str) -> str | None:
        """Extract domain from URL.

        Args:
            url: URL to extract domain from.

        Returns:
            Domain or None if invalid.
        """
        try:
            parsed = urlparse(url)
            return parsed.netloc or None
        except Exception:
            return None

    @staticmethod
    def sanitize_text(text: str | None, max_length: int = 1000) -> str:
        """Sanitize text for safe storage.

        Args:
            text: Text to sanitize.
            max_length: Maximum length.

        Returns:
            Sanitized text.
        """
        if not text:
            return ""

        # Remove control characters
        text = "".join(char for char in text if char.isprintable() or char in "\n\t")

        # Truncate
        if len(text) > max_length:
            text = text[:max_length] + "..."

        return text.strip()
