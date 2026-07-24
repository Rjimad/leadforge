"""Integration tests for LeadForge AI."""

from __future__ import annotations

import asyncio
import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from core.orchestrator import AnalysisOrchestrator
from core.crawler import CrawledPage, CrawlStatus, PageType
from scoring.engine import ScoringEngine
from reports.generator import ReportGenerator
from exporters.csv import CSVExporter
from exporters.json import JSONExporter
from database.models.store import Store
from database.models.page import Page
from database.models.issue import Issue


@pytest.fixture
def integration_store(test_db) -> Store:
    """Create a store for integration tests."""
    store = Store(
        url="https://integration-test.myshopify.com",
        domain="integration-test.myshopify.com",
        platform="shopify",
    )
    test_db.add(store)
    test_db.commit()
    test_db.refresh(store)
    return store


@pytest.fixture
def integration_page(test_db, integration_store: Store) -> Page:
    """Create a page for integration tests."""
    page = Page(
        store_id=integration_store.id,
        url="https://integration-test.myshopify.com",
        normalized_url="https://integration-test.myshopify.com",
        page_type="homepage",
    )
    test_db.add(page)
    test_db.commit()
    test_db.refresh(page)
    return page


@pytest.fixture
def integration_issues(test_db, integration_store: Store, integration_page: Page) -> list[Issue]:
    """Create issues for integration tests."""
    issues = [
        Issue(
            store_id=integration_store.id,
            page_id=integration_page.id,
            category="seo",
            analyzer="test",
            title="Missing title",
            description="Page is missing a title tag",
            severity="high",
            confidence=100.0,
            business_impact=80.0,
            opportunity_score=85.0,
            recommendation="Add a title tag",
        ),
        Issue(
            store_id=integration_store.id,
            page_id=integration_page.id,
            category="technical",
            analyzer="test",
            title="HTTPS not enabled",
            description="Site is not using HTTPS",
            severity="critical",
            confidence=100.0,
            business_impact=95.0,
            opportunity_score=98.0,
            recommendation="Enable HTTPS",
        ),
    ]

    for issue in issues:
        test_db.add(issue)
    test_db.commit()

    return issues


@pytest.mark.asyncio
async def test_full_analysis_pipeline(test_db) -> None:
    """Test the full analysis pipeline from crawl to report."""
    # Create a store
    store = Store(
        url="https://pipeline-test.myshopify.com",
        domain="pipeline-test.myshopify.com",
        platform="shopify",
    )
    test_db.add(store)
    test_db.commit()
    test_db.refresh(store)

    # Mock the crawler
    with patch("core.orchestrator.FirecrawlCrawler") as MockCrawler:
        mock_crawler = MagicMock()
        from core.crawler import CrawlResult
        mock_crawler.crawl = AsyncMock(return_value=CrawlResult(
            store_id=store.id,
            status=CrawlStatus.COMPLETED,
            pages=[
                CrawledPage(
                    url="https://pipeline-test.myshopify.com",
                    normalized_url="https://pipeline-test.myshopify.com",
                    title="Test Store",
                    page_type=PageType.HOMEPAGE,
                    html="<html><head><title>Test</title></head><body><h1>Test</h1></body></html>",
                    text_content="Test content",
                    word_count=2,
                )
            ],
            pages_crawled=1,
            total_pages=1,
        ))
        MockCrawler.return_value = mock_crawler

        # Run analysis
        orchestrator = AnalysisOrchestrator()
        result_store = await orchestrator.analyze_store(test_db, "https://pipeline-test.myshopify.com")

        assert result_store.analysis_status == "completed"
        assert result_store.pages_crawled == 1


def test_scoring_and_ranking_pipeline(test_db, integration_store: Store, integration_issues: list[Issue]) -> None:
    """Test scoring and ranking pipeline."""
    engine = ScoringEngine()

    # Score individual issues
    for issue in integration_issues:
        scored = engine.calculate_opportunity_score(issue)
        assert scored is not None
        assert 0 <= scored.opportunity_score <= 100

    # Rank issues
    ranked_issues = engine.rank_issues(integration_issues)
    assert len(ranked_issues) == len(integration_issues)
    assert ranked_issues[0].opportunity_score >= ranked_issues[-1].opportunity_score

    # Get top issues
    top_issues = engine.get_top_issues(integration_issues, limit=1)
    assert len(top_issues) == 1


def test_report_generation_pipeline(test_db, integration_store: Store, integration_issues: list[Issue]) -> None:
    """Test report generation pipeline."""
    generator = ReportGenerator()

    # Generate reports
    reports = asyncio.run(generator.generate_reports(test_db, integration_store, ["json", "markdown"]))

    assert len(reports) > 0
    assert any(r.format == "json" for r in reports)
    assert any(r.format == "markdown" for r in reports)


def test_export_pipeline(test_db, integration_store: Store, integration_issues: list[Issue]) -> None:
    """Test export pipeline."""
    # Test CSV export
    csv_exporter = CSVExporter()
    csv_path = csv_exporter.export_store_issues(test_db, integration_store)
    assert csv_path.exists()

    # Test JSON export
    json_exporter = JSONExporter()
    json_path = json_exporter.export_store_data(test_db, integration_store)
    assert json_path.exists()

    # Verify CSV content
    import csv
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        assert len(rows) == len(integration_issues)
