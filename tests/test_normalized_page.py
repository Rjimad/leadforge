"""Tests for NormalizedPage model."""

from __future__ import annotations

import pytest
from unittest.mock import MagicMock

from models.normalized_page import NormalizedPage
from core.crawler import PageType, CrawledPage


@pytest.fixture
def mock_crawled_page() -> CrawledPage:
    """Create a mock crawled page."""
    return CrawledPage(
        url="https://example.com/products/test",
        normalized_url="https://example.com/products/test",
        html="<html><head><title>Test</title></head><body>Test</body></html>",
        markdown="# Test",
        title="Test Page",
        meta_description="Test description",
        page_type=PageType.PRODUCT,
        is_homepage=False,
    )


def test_normalized_page_from_crawled_page(mock_crawled_page: CrawledPage) -> None:
    """Test creating NormalizedPage from CrawledPage."""
    page = NormalizedPage.from_crawled_page(mock_crawled_page, store_id="test-store")

    assert page.url == "https://example.com/products/test"
    assert page.page_type == PageType.PRODUCT
    assert page.title == "Test Page"
    assert page.store_id == "test-store"


def test_normalized_page_from_db_page() -> None:
    """Test creating NormalizedPage from database Page model."""
    mock_db_page = MagicMock()
    mock_db_page.url = "https://example.com"
    mock_db_page.normalized_url = "https://example.com"
    mock_db_page.page_type = "homepage"
    mock_db_page.store_id = "test-store-id"
    mock_db_page.id = "page-id"
    mock_db_page.title = "Homepage"
    mock_db_page.meta_description = "Welcome"
    mock_db_page.canonical_url = None
    mock_db_page.html = "<html><head><title>Home</title></head><body>Home</body></html>"
    mock_db_page.text_content = "Home"
    mock_db_page.markdown = "# Home"
    mock_db_page.word_count = 1
    mock_db_page.status_code = 200
    mock_db_page.content_type = "text/html"
    mock_db_page.is_redirect = False
    mock_db_page.redirect_url = None
    mock_db_page.h1_tags = ["Home"]
    mock_db_page.h2_tags = []
    mock_db_page.h3_tags = []
    mock_db_page.images = []
    mock_db_page.internal_links = []
    mock_db_page.external_links = []
    mock_db_page.has_json_ld = False
    mock_db_page.json_ld_types = []
    mock_db_page.og_title = None
    mock_db_page.og_description = None
    mock_db_page.og_image = None
    mock_db_page.twitter_title = None
    mock_db_page.twitter_description = None
    mock_db_page.twitter_image = None
    mock_db_page.is_homepage = True
    mock_db_page.raw_metadata = {}

    page = NormalizedPage.from_db_page(mock_db_page)

    assert page.url == "https://example.com"
    assert page.page_type == PageType.HOMEPAGE
    assert page.title == "Homepage"
    assert page.is_homepage is True


def test_normalized_page_url_normalization() -> None:
    """Test URL normalization in NormalizedPage."""
    page = NormalizedPage(url="https://Example.com/Path/")

    # __post_init__ should normalize the URL (remove trailing slash)
    assert page.normalized_url == "https://Example.com/Path"


def test_normalized_page_default_page_type() -> None:
    """Test default page type is UNKNOWN."""
    page = NormalizedPage(url="https://example.com")

    # __post_init__ should set default page type
    assert page.page_type == PageType.UNKNOWN


def test_normalized_page_to_dict() -> None:
    """Test NormalizedPage to_dict method."""
    page = NormalizedPage(
        url="https://example.com",
        page_type=PageType.HOMEPAGE,
        title="Test",
        word_count=100,
    )

    result = page.to_dict()

    assert result["url"] == "https://example.com"
    assert result["page_type"] == "homepage"
    assert result["title"] == "Test"
    assert result["word_count"] == 100
    assert result["is_homepage"] is False  # Not set, defaults to False
