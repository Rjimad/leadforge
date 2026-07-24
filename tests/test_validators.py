"""Tests for validators module."""

from __future__ import annotations

import pytest

from utils.validators import URLValidator, ContentValidator
from utils.helpers import generate_uuid, truncate_text, format_score, extract_domain, is_shopify_domain


class TestURLValidator:
    """Tests for URLValidator."""

    def test_is_valid_url_https(self) -> None:
        """Test valid HTTPS URL."""
        assert URLValidator.is_valid_url("https://example.com") is True

    def test_is_valid_url_http(self) -> None:
        """Test valid HTTP URL."""
        assert URLValidator.is_valid_url("http://example.com") is True

    def test_is_valid_url_with_path(self) -> None:
        """Test valid URL with path."""
        assert URLValidator.is_valid_url("https://example.com/path/to/page") is True

    def test_is_valid_url_invalid(self) -> None:
        """Test invalid URL."""
        assert URLValidator.is_valid_url("not-a-url") is False

    def test_is_valid_url_empty(self) -> None:
        """Test empty URL."""
        assert URLValidator.is_valid_url("") is False

    def test_is_valid_url_no_scheme(self) -> None:
        """Test URL without scheme."""
        assert URLValidator.is_valid_url("example.com") is False

    def test_is_shopify_url_myshopify(self) -> None:
        """Test Shopify URL detection for myshopify.com."""
        assert URLValidator.is_shopify_url("https://test.myshopify.com") is True

    def test_is_shopify_url_custom_domain(self) -> None:
        """Test Shopify URL detection for custom domain."""
        assert URLValidator.is_shopify_url("https://example.com") is False

    def test_is_shopify_url_invalid(self) -> None:
        """Test invalid URL for Shopify detection."""
        assert URLValidator.is_shopify_url("not-a-url") is False

    def test_normalize_url_trailing_slash(self) -> None:
        """Test URL normalization with trailing slash."""
        normalized = URLValidator.normalize_url("https://example.com/path/")
        assert normalized == "https://example.com/path"

    def test_normalize_url_no_trailing_slash(self) -> None:
        """Test URL normalization without trailing slash."""
        normalized = URLValidator.normalize_url("https://example.com/path")
        assert normalized == "https://example.com/path"


class TestContentValidator:
    """Tests for ContentValidator."""

    def test_is_valid_html_with_html_tag(self) -> None:
        """Test valid HTML with html tag."""
        assert ContentValidator.is_valid_html("<html><body>Test</body></html>") is True

    def test_is_valid_html_with_body_tag(self) -> None:
        """Test valid HTML with body tag."""
        assert ContentValidator.is_valid_html("<body>Test</body>") is True

    def test_is_valid_html_with_div_tag(self) -> None:
        """Test valid HTML with div tag."""
        assert ContentValidator.is_valid_html("<div>Test</div>") is True

    def test_is_valid_html_invalid(self) -> None:
        """Test invalid HTML."""
        assert ContentValidator.is_valid_html("Just plain text") is False

    def test_is_valid_html_none(self) -> None:
        """Test None HTML."""
        assert ContentValidator.is_valid_html(None) is False

    def test_is_valid_html_empty(self) -> None:
        """Test empty HTML."""
        assert ContentValidator.is_valid_html("") is False

    def test_extract_domain_valid(self) -> None:
        """Test domain extraction from valid URL."""
        domain = ContentValidator.extract_domain("https://example.com/path")
        assert domain == "example.com"

    def test_extract_domain_invalid(self) -> None:
        """Test domain extraction from invalid URL."""
        domain = ContentValidator.extract_domain("not-a-url")
        assert domain is None

    def test_sanitize_text_normal(self) -> None:
        """Test text sanitization with normal text."""
        result = ContentValidator.sanitize_text("Hello World")
        assert result == "Hello World"

    def test_sanitize_text_with_control_chars(self) -> None:
        """Test text sanitization with control characters."""
        result = ContentValidator.sanitize_text("Hello\x00\x01World")
        assert "\x00" not in result
        assert "\x01" not in result

    def test_sanitize_text_truncation(self) -> None:
        """Test text sanitization with truncation."""
        long_text = "A" * 100
        result = ContentValidator.sanitize_text(long_text, max_length=50)
        assert len(result) <= 53  # 50 + "..."

    def test_sanitize_text_none(self) -> None:
        """Test text sanitization with None."""
        result = ContentValidator.sanitize_text(None)
        assert result == ""

    def test_sanitize_text_empty(self) -> None:
        """Test text sanitization with empty string."""
        result = ContentValidator.sanitize_text("")
        assert result == ""


class TestHelpers:
    """Tests for helper functions."""

    def test_generate_uuid(self) -> None:
        """Test UUID generation."""
        uuid = generate_uuid()
        assert isinstance(uuid, str)
        assert len(uuid) == 36  # UUID format

    def test_truncate_text_short(self) -> None:
        """Test text truncation with short text."""
        result = truncate_text("Short text", max_length=100)
        assert result == "Short text"

    def test_truncate_text_long(self) -> None:
        """Test text truncation with long text."""
        result = truncate_text("This is a very long text that should be truncated", max_length=20)
        assert len(result) == 20
        assert result.endswith("...")

    def test_truncate_text_none(self) -> None:
        """Test text truncation with None."""
        result = truncate_text(None)
        assert result == ""

    def test_truncate_text_empty(self) -> None:
        """Test text truncation with empty string."""
        result = truncate_text("")
        assert result == ""

    def test_format_score_normal(self) -> None:
        """Test score formatting with normal score."""
        result = format_score(75.0)
        assert "75.0" in result
        assert "100" in result

    def test_format_score_none(self) -> None:
        """Test score formatting with None."""
        result = format_score(None)
        assert result == "N/A"

    def test_extract_domain_valid(self) -> None:
        """Test domain extraction from valid URL."""
        domain = extract_domain("https://example.com/path")
        assert domain == "example.com"

    def test_extract_domain_invalid(self) -> None:
        """Test domain extraction from invalid URL."""
        domain = extract_domain("not-a-url")
        assert domain is None

    def test_is_shopify_domain_myshopify(self) -> None:
        """Test Shopify domain detection for myshopify.com."""
        assert is_shopify_domain("test.myshopify.com") is True

    def test_is_shopify_domain_custom(self) -> None:
        """Test Shopify domain detection for custom domain."""
        assert is_shopify_domain("example.com") is False

    def test_is_shopify_domain_none(self) -> None:
        """Test Shopify domain detection with None."""
        assert is_shopify_domain(None) is False

    def test_is_shopify_domain_empty(self) -> None:
        """Test Shopify domain detection with empty string."""
        assert is_shopify_domain("") is False
