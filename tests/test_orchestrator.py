"""Tests for orchestrator module."""

from __future__ import annotations

import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from core.orchestrator import AnalysisOrchestrator
from analyzers.registry import AnalyzerRegistry
from database.models.store import Store
from database.models.page import Page
from database.models.issue import Issue


@pytest.fixture
def orchestrator() -> AnalysisOrchestrator:
    """Create orchestrator instance."""
    return AnalysisOrchestrator()


def test_orchestrator_init(orchestrator: AnalysisOrchestrator) -> None:
    """Test orchestrator initialization."""
    assert orchestrator.crawler is not None
    assert orchestrator.classifier is not None
    assert orchestrator.scoring_engine is not None


def test_get_or_create_store_new(test_db, orchestrator: AnalysisOrchestrator) -> None:
    """Test creating a new store."""
    store = orchestrator._get_or_create_store(test_db, "https://new-store.myshopify.com")

    assert store.url == "https://new-store.myshopify.com"
    assert store.domain == "new-store.myshopify.com"
    assert store.platform == "shopify"


def test_get_or_create_store_existing(test_db, orchestrator: AnalysisOrchestrator) -> None:
    """Test getting an existing store."""
    # Create store first
    store1 = orchestrator._get_or_create_store(test_db, "https://existing-store.myshopify.com")
    test_db.commit()

    # Get the same store
    store2 = orchestrator._get_or_create_store(test_db, "https://existing-store.myshopify.com")

    assert store2.id == store1.id
    assert store2.url == store1.url


def test_calculate_category_score_no_issues(orchestrator: AnalysisOrchestrator) -> None:
    """Test category score calculation with no issues."""
    score = orchestrator._calculate_category_score([])
    assert score is None


def test_calculate_category_score_with_issues(orchestrator: AnalysisOrchestrator) -> None:
    """Test category score calculation with issues."""
    issues = [
        Issue(category="seo", title="Issue 1", opportunity_score=50.0),
        Issue(category="seo", title="Issue 2", opportunity_score=30.0),
    ]

    score = orchestrator._calculate_category_score(issues)

    # Average opportunity = 40, so score = 100 - 40 = 60
    assert score == 60.0


def test_calculate_store_scores(test_db, orchestrator: AnalysisOrchestrator) -> None:
    """Test store score calculation."""
    # Create a store with unique URL
    store = Store(
        url="https://score-test.myshopify.com",
        domain="score-test.myshopify.com",
        platform="shopify",
    )
    test_db.add(store)
    test_db.commit()
    test_db.refresh(store)

    # Add some issues
    issues = [
        Issue(
            store_id=store.id,
            category="seo",
            analyzer="test",
            title="SEO Issue",
            description="Test",
            severity="high",
            confidence=80.0,
            business_impact=70.0,
            opportunity_score=75.0,
            recommendation="Fix it",
        ),
        Issue(
            store_id=store.id,
            category="technical",
            analyzer="test",
            title="Technical Issue",
            description="Test",
            severity="critical",
            confidence=100.0,
            business_impact=90.0,
            opportunity_score=95.0,
            recommendation="Fix it",
        ),
    ]

    for issue in issues:
        test_db.add(issue)
    test_db.commit()

    orchestrator._calculate_store_scores(test_db, store)
    test_db.commit()
    test_db.refresh(store)

    assert store.seo_score is not None
    assert store.technical_score is not None
    assert store.overall_score is not None


@pytest.mark.asyncio
async def test_analyze_store_success(test_db, orchestrator: AnalysisOrchestrator) -> None:
    """Test successful store analysis."""
    with patch.object(orchestrator.crawler, "crawl") as mock_crawl:
        from core.crawler import CrawlResult, CrawlStatus, CrawledPage, PageType

        mock_crawl.return_value = CrawlResult(
            store_id="test-id",
            status=CrawlStatus.COMPLETED,
            pages=[
                CrawledPage(
                    url="https://test-orchestrator.myshopify.com",
                    normalized_url="https://test-orchestrator.myshopify.com",
                    title="Test Store",
                    page_type=PageType.HOMEPAGE,
                )
            ],
            pages_crawled=1,
        )

        with patch.object(AnalyzerRegistry, "analyze_page") as mock_analyze:
            mock_analyze.return_value = []

            store = await orchestrator.analyze_store(test_db, "https://test-orchestrator.myshopify.com")

            assert store.crawl_status == "completed"
            assert store.analysis_status == "completed"


@pytest.mark.asyncio
async def test_analyze_store_crawl_failure(test_db, orchestrator: AnalysisOrchestrator) -> None:
    """Test store analysis with crawl failure."""
    with patch.object(orchestrator.crawler, "crawl") as mock_crawl:
        from core.crawler import CrawlResult, CrawlStatus

        mock_crawl.return_value = CrawlResult(
            store_id="test-id",
            status=CrawlStatus.FAILED,
            error_message="Crawl failed",
        )

        store = await orchestrator.analyze_store(test_db, "https://test-crawl-fail.myshopify.com")

        assert store.crawl_status == "failed"
        assert store.analysis_status == "pending"
