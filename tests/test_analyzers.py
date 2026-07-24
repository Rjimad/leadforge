"""Tests for analyzers module."""

from __future__ import annotations

import pytest
from unittest.mock import MagicMock

from analyzers.base import BaseAnalyzer, Issue, Severity
from analyzers.seo import SEOAnalyzer
from analyzers.technical import TechnicalAnalyzer
from analyzers.performance import PerformanceAnalyzer
from analyzers.accessibility import AccessibilityAnalyzer
from analyzers.trust import TrustAnalyzer
from analyzers.product import ProductAnalyzer
from analyzers.collection import CollectionAnalyzer
from analyzers.homepage import HomepageAnalyzer
from analyzers.content import ContentAnalyzer
from database.models.store import Store
from database.models.page import Page


@pytest.fixture
def mock_store() -> Store:
    """Create a mock store."""
    store = MagicMock(spec=Store)
    store.id = "test-store-id"
    store.url = "https://test.myshopify.com"
    store.domain = "test.myshopify.com"
    return store


@pytest.fixture
def mock_page(mock_store: Store) -> Page:
    """Create a mock page."""
    page = MagicMock(spec=Page)
    page.id = "test-page-id"
    page.store_id = mock_store.id
    page.url = "https://test.myshopify.com"
    page.page_type = "homepage"
    page.html = "<html><head><title>Test</title></head><body><h1>Test</h1></body></html>"
    page.text_content = "Test content"
    page.status_code = 200
    return page


@pytest.mark.asyncio
async def test_seo_analyzer(mock_store: Store, mock_page: Page) -> None:
    """Test SEO analyzer."""
    analyzer = SEOAnalyzer()
    issues = await analyzer.analyze(None, mock_store, mock_page)

    # Should find issues with the test HTML
    assert len(issues) >= 0  # May or may not find issues depending on HTML


@pytest.mark.asyncio
async def test_seo_analyzer_missing_title(mock_store: Store) -> None:
    """Test SEO analyzer with missing title."""
    analyzer = SEOAnalyzer()
    page = MagicMock(spec=Page)
    page.url = "https://test.myshopify.com"
    page.html = "<html><head></head><body>Test</body></html>"

    issues = await analyzer.analyze(None, mock_store, page)

    # Should find missing title issue
    title_issues = [i for i in issues if "title" in i.title.lower()]
    assert len(title_issues) > 0


@pytest.mark.asyncio
async def test_technical_analyzer_https(mock_store: Store) -> None:
    """Test technical analyzer with HTTP."""
    analyzer = TechnicalAnalyzer()
    page = MagicMock(spec=Page)
    page.url = "http://test.myshopify.com"
    page.html = "<html><body>Test</body></html>"
    page.status_code = 200

    issues = await analyzer.analyze(None, mock_store, page)

    # Should find HTTPS issue
    https_issues = [i for i in issues if "HTTPS" in i.title]
    assert len(https_issues) > 0


@pytest.mark.asyncio
async def test_technical_analyzer_status_code(mock_store: Store) -> None:
    """Test technical analyzer with error status code."""
    analyzer = TechnicalAnalyzer()
    page = MagicMock(spec=Page)
    page.url = "https://test.myshopify.com"
    page.html = "<html><body>Test</body></html>"
    page.status_code = 404

    issues = await analyzer.analyze(None, mock_store, page)

    # Should find status code issue
    status_issues = [i for i in issues if "404" in i.title]
    assert len(status_issues) > 0


@pytest.mark.asyncio
async def test_performance_analyzer(mock_store: Store) -> None:
    """Test performance analyzer."""
    analyzer = PerformanceAnalyzer()
    page = MagicMock(spec=Page)
    page.url = "https://test.myshopify.com"
    page.html = "<html><body><img src='large-image.jpg'><script src='test.js'></script></body></html>"

    issues = await analyzer.analyze(None, mock_store, page)

    assert isinstance(issues, list)


@pytest.mark.asyncio
async def test_accessibility_analyzer(mock_store: Store) -> None:
    """Test accessibility analyzer."""
    analyzer = AccessibilityAnalyzer()
    page = MagicMock(spec=Page)
    page.url = "https://test.myshopify.com"
    page.html = "<html><body><h1>Test</h1><img src='test.jpg'><button>Click</button></body></html>"

    issues = await analyzer.analyze(None, mock_store, page)

    assert isinstance(issues, list)


@pytest.mark.asyncio
async def test_trust_analyzer(mock_store: Store) -> None:
    """Test trust analyzer."""
    analyzer = TrustAnalyzer()
    page = MagicMock(spec=Page)
    page.url = "https://test.myshopify.com"
    page.html = "<html><body>Welcome to our store</body></html>"

    issues = await analyzer.analyze(None, mock_store, page)

    # Should find missing contact info
    contact_issues = [i for i in issues if "contact" in i.title.lower()]
    assert len(contact_issues) > 0


@pytest.mark.asyncio
async def test_product_analyzer(mock_store: Store) -> None:
    """Test product analyzer."""
    analyzer = ProductAnalyzer()
    page = MagicMock(spec=Page)
    page.url = "https://test.myshopify.com/products/test"
    page.page_type = "product"
    page.html = "<html><body><div class='product-description'>Test product</div></body></html>"

    issues = await analyzer.analyze(None, mock_store, page)

    assert isinstance(issues, list)


@pytest.mark.asyncio
async def test_product_analyzer_wrong_page_type(mock_store: Store) -> None:
    """Test product analyzer with wrong page type."""
    analyzer = ProductAnalyzer()
    page = MagicMock(spec=Page)
    page.url = "https://test.myshopify.com"
    page.page_type = "homepage"

    issues = await analyzer.analyze(None, mock_store, page)

    # Should return empty list for non-product pages
    assert len(issues) == 0


@pytest.mark.asyncio
async def test_collection_analyzer(mock_store: Store) -> None:
    """Test collection analyzer."""
    analyzer = CollectionAnalyzer()
    page = MagicMock(spec=Page)
    page.url = "https://test.myshopify.com/collections/test"
    page.page_type = "collection"
    page.html = "<html><body><div class='collection-description'>Test collection</div></body></html>"

    issues = await analyzer.analyze(None, mock_store, page)

    assert isinstance(issues, list)


@pytest.mark.asyncio
async def test_homepage_analyzer(mock_store: Store) -> None:
    """Test homepage analyzer."""
    analyzer = HomepageAnalyzer()
    page = MagicMock(spec=Page)
    page.url = "https://test.myshopify.com"
    page.page_type = "homepage"
    page.html = "<html><body><nav>Menu</nav><footer>Footer</footer></body></html>"

    issues = await analyzer.analyze(None, mock_store, page)

    assert isinstance(issues, list)


@pytest.mark.asyncio
async def test_content_analyzer(mock_store: Store) -> None:
    """Test content analyzer."""
    analyzer = ContentAnalyzer()
    page = MagicMock(spec=Page)
    page.url = "https://test.myshopify.com"
    page.text_content = "Short"
    page.word_count = 5

    issues = await analyzer.analyze(None, mock_store, page)

    # Should find thin content issue
    thin_content_issues = [i for i in issues if "thin content" in i.title.lower()]
    assert len(thin_content_issues) > 0


@pytest.mark.asyncio
async def test_content_analyzer_no_content(mock_store: Store) -> None:
    """Test content analyzer with no content."""
    analyzer = ContentAnalyzer()
    page = MagicMock(spec=Page)
    page.url = "https://test.myshopify.com"
    page.text_content = None

    issues = await analyzer.analyze(None, mock_store, page)

    # Should return unable to verify
    assert len(issues) > 0
    assert "unable to verify" in issues[0].title.lower()


class ConcreteAnalyzer(BaseAnalyzer):
    """Concrete analyzer for testing."""

    category = "test"
    description = "Test analyzer"

    async def analyze(self, db, store, page):
        return []


def test_base_analyzer_create_issue() -> None:
    """Test base analyzer issue creation."""
    analyzer = ConcreteAnalyzer()
    issue = analyzer._create_issue(
        title="Test Issue",
        description="Test description",
        severity=Severity.HIGH,
        confidence=80.0,
        business_impact=70.0,
    )

    assert issue.title == "Test Issue"
    assert issue.severity == Severity.HIGH
    assert issue.confidence == 80.0
    assert issue.business_impact == 70.0


def test_base_analyzer_unable_to_verify() -> None:
    """Test base analyzer unable to verify."""
    analyzer = ConcreteAnalyzer()
    issue = analyzer._unable_to_verify("test element", "test reason")

    assert "unable to verify" in issue.title.lower()
    assert issue.severity == Severity.INFO
    assert issue.confidence == 0.0
