"""Tests for report generators."""

from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

# Mock weasyprint before importing reports.pdf since it's not available on all systems
sys.modules["weasyprint"] = MagicMock()
sys.modules["weasyprint.HTML"] = MagicMock()

from reports.generator import ReportGenerator
from reports.pdf import PDFReportGenerator
from reports.markdown import MarkdownReportGenerator
from reports.json import JSONReportGenerator


@pytest.fixture
def store_data() -> dict:
    """Create test store data."""
    return {
        "id": "test-store-id",
        "url": "https://test-store.myshopify.com",
        "domain": "test-store.myshopify.com",
        "platform": "shopify",
        "analysis_status": "completed",
        "crawl_status": "completed",
        "pages_crawled": 5,
        "overall_score": 75.0,
        "seo_score": 80.0,
        "technical_score": 70.0,
        "performance_score": 65.0,
        "accessibility_score": 85.0,
        "created_at": "2024-01-01T00:00:00",
        "last_analyzed_at": "2024-01-01T01:00:00",
    }


@pytest.fixture
def issues_data() -> list[dict]:
    """Create test issues data."""
    return [
        {
            "id": "issue-1",
            "category": "seo",
            "title": "Missing title tag",
            "description": "Page is missing a title tag",
            "severity": "high",
            "confidence": 100.0,
            "business_impact": 80.0,
            "opportunity_score": 85.0,
            "recommendation": "Add a title tag",
            "affected_url": "https://test-store.myshopify.com",
        },
        {
            "id": "issue-2",
            "category": "technical",
            "title": "HTTPS not enabled",
            "description": "Site is not using HTTPS",
            "severity": "critical",
            "confidence": 100.0,
            "business_impact": 95.0,
            "opportunity_score": 98.0,
            "recommendation": "Enable HTTPS",
            "affected_url": "https://test-store.myshopify.com",
        },
    ]


@pytest.fixture
def ai_content() -> dict:
    """Create test AI-generated content."""
    return {
        "executive_summary": "This store has several issues that need attention.",
        "priority_actions": ["Fix HTTPS", "Add title tags", "Improve performance"],
        "outreach_subject": "Opportunity for test-store.myshopify.com",
        "outreach_body": "Hi there, I noticed some issues with your store...",
    }


def test_markdown_report_generation(store_data: dict, issues_data: list[dict], ai_content: dict) -> None:
    """Test markdown report generation."""
    generator = MarkdownReportGenerator()
    result = generator.generate(store_data, issues_data, ai_content)

    assert isinstance(result, str)
    assert "# Audit Report:" in result
    assert "test-store.myshopify.com" in result
    assert "Missing title tag" in result


def test_markdown_report_without_ai(store_data: dict, issues_data: list[dict]) -> None:
    """Test markdown report generation without AI content."""
    generator = MarkdownReportGenerator()
    result = generator.generate(store_data, issues_data, {})

    assert isinstance(result, str)
    assert "# Audit Report:" in result


def test_json_report_generation(store_data: dict, issues_data: list[dict], ai_content: dict) -> None:
    """Test JSON report generation."""
    generator = JSONReportGenerator()
    result = generator.generate(store_data, issues_data, ai_content)

    assert isinstance(result, str)
    import json
    parsed = json.loads(result)
    assert parsed["store"]["domain"] == "test-store.myshopify.com"
    assert len(parsed["issues"]) == 2
    assert parsed["summary"]["total_issues"] == 2


def test_json_report_structure(store_data: dict, issues_data: list[dict]) -> None:
    """Test JSON report structure."""
    generator = JSONReportGenerator()
    result = generator.generate(store_data, issues_data, {})

    import json
    parsed = json.loads(result)

    assert "store" in parsed
    assert "issues" in parsed
    assert "summary" in parsed

    assert parsed["summary"]["total_issues"] == 2
    assert parsed["summary"]["critical_issues"] == 1
    assert parsed["summary"]["high_issues"] == 1


def test_pdf_report_generation(store_data: dict, issues_data: list[dict], ai_content: dict) -> None:
    """Test PDF report generation (HTML fallback)."""
    generator = PDFReportGenerator()

    with patch("reports.pdf.settings") as mock_settings:
        mock_settings.output_path = Path("/tmp")

        with patch("weasyprint.HTML") as mock_html:
            mock_html.return_value.write_pdf.return_value = None

            result = generator.generate(store_data, issues_data, ai_content)

            # Should attempt PDF generation
            assert isinstance(result, str)


def test_pdf_report_fallback_to_html(store_data: dict, issues_data: list[dict]) -> None:
    """Test PDF report fallback to HTML when WeasyPrint not available."""
    generator = PDFReportGenerator()

    with patch("reports.pdf.settings") as mock_settings:
        mock_settings.output_path = Path("/tmp")

        with patch("weasyprint.HTML", side_effect=ImportError("WeasyPrint not installed")):
            with patch("builtins.open", MagicMock()):
                with patch("pathlib.Path.write_text"):
                    result = generator.generate(store_data, issues_data, {})

                    # Should fall back to HTML
                    assert isinstance(result, str)
