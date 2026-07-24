"""Tests for crawler module."""

from __future__ import annotations

import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from core.crawler import CrawledPage, CrawlResult, CrawlStatus, FirecrawlCrawler, PageType


def test_crawled_page_creation() -> None:
    """Test CrawledPage creation."""
    page = CrawledPage(
        url="https://example.com",
        normalized_url="https://example.com",
        title="Test Page",
        page_type=PageType.HOMEPAGE,
        is_homepage=True,
    )

    assert page.url == "https://example.com"
    assert page.page_type == PageType.HOMEPAGE
    assert page.is_homepage is True


def test_crawl_result_creation() -> None:
    """Test CrawlResult creation."""
    result = CrawlResult(
        store_id="test-store-id",
        status=CrawlStatus.COMPLETED,
        pages_crawled=5,
    )

    assert result.status == CrawlStatus.COMPLETED
    assert result.pages_crawled == 5


@pytest.mark.asyncio
async def test_firecrawl_crawler_init() -> None:
    """Test FirecrawlCrawler initialization."""
    with patch("core.crawler.settings") as mock_settings:
        mock_settings.firecrawl_api_key = "test_key"
        mock_settings.firecrawl_base_url = "https://api.firecrawl.dev"
        mock_settings.firecrawl_timeout = 120
        mock_settings.firecrawl_max_retries = 3
        mock_settings.crawler_max_pages = 100
        mock_settings.crawler_max_depth = 3

        crawler = FirecrawlCrawler()
        assert crawler.api_key == "test_key"
        assert crawler.max_pages == 100


@pytest.mark.asyncio
async def test_firecrawl_crawler_crawl_single_page() -> None:
    """Test FirecrawlCrawler.crawl_single_page."""
    with patch("core.crawler.settings") as mock_settings:
        mock_settings.firecrawl_api_key = "test_key"
        mock_settings.firecrawl_base_url = "https://api.firecrawl.dev"
        mock_settings.firecrawl_timeout = 120
        mock_settings.firecrawl_max_retries = 3

        crawler = FirecrawlCrawler()

        mock_response = MagicMock()
        mock_response.json.return_value = {
            "data": {
                "url": "https://example.com",
                "metadata": {"title": "Test Page"},
                "html": "<html><head><title>Test</title></head><body>Test</body></html>",
                "markdown": "# Test",
                "statusCode": 200,
            }
        }
        mock_response.raise_for_status = MagicMock()

        with patch("httpx.AsyncClient") as mock_client:
            mock_client.return_value.__aenter__.return_value.post.return_value = mock_response

            page = await crawler.crawl_single_page("https://example.com")

            assert page is not None
            assert page.url == "https://example.com"
            assert page.title == "Test Page"


@pytest.mark.asyncio
async def test_firecrawl_crawler_crawl_single_page_failure() -> None:
    """Test FirecrawlCrawler.crawl_single_page with failure."""
    with patch("core.crawler.settings") as mock_settings:
        mock_settings.firecrawl_api_key = "test_key"
        mock_settings.firecrawl_base_url = "https://api.firecrawl.dev"
        mock_settings.firecrawl_timeout = 120
        mock_settings.firecrawl_max_retries = 3

        crawler = FirecrawlCrawler()

        with patch("httpx.AsyncClient") as mock_client:
            mock_client.return_value.__aenter__.return_value.post.side_effect = Exception("Network error")

            page = await crawler.crawl_single_page("https://example.com")

            assert page is None


def test_classify_page_type_product() -> None:
    """Test page type classification for product pages."""
    crawler = FirecrawlCrawler()
    with patch("core.crawler.settings"):
        page_type = crawler._classify_page_type("https://example.com/products/test", {}, None)
        assert page_type == PageType.PRODUCT


def test_classify_page_type_collection() -> None:
    """Test page type classification for collection pages."""
    crawler = FirecrawlCrawler()
    with patch("core.crawler.settings"):
        page_type = crawler._classify_page_type("https://example.com/collections/test", {}, None)
        assert page_type == PageType.COLLECTION


def test_classify_page_type_homepage() -> None:
    """Test page type classification for homepage."""
    crawler = FirecrawlCrawler()
    with patch("core.crawler.settings"):
        page_type = crawler._classify_page_type("https://example.com/", {}, None)
        assert page_type == PageType.HOMEPAGE


def test_classify_page_type_unknown() -> None:
    """Test page type classification for unknown pages."""
    crawler = FirecrawlCrawler()
    with patch("core.crawler.settings"):
        # Use a URL that won't match any pattern and won't be classified as homepage
        page_type = crawler._classify_page_type("https://example.com/pages/some-random-page-xyz", {}, None)
        assert page_type == PageType.UNKNOWN
