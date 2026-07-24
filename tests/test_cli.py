"""Tests for CLI commands."""

from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from typer.testing import CliRunner

from app import app
from utils.validators import URLValidator


runner = CliRunner()


def test_version_callback() -> None:
    """Test version callback."""
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert "LeadForge AI" in result.output


def test_analyze_invalid_url() -> None:
    """Test analyze command with invalid URL."""
    result = runner.invoke(app, ["analyze", "not-a-url"])
    assert result.exit_code == 1
    assert "Invalid URL" in result.output


def test_analyze_valid_url() -> None:
    """Test analyze command with valid URL."""
    with patch("core.crawler.FirecrawlCrawler") as MockCrawler:
        mock_crawler = MagicMock()
        mock_crawler.crawl_single_page = AsyncMock(return_value=MagicMock(
            url="https://test-cli.myshopify.com",
            normalized_url="https://test-cli.myshopify.com",
            page_type="homepage",
            html="<html><head><title>Test</title></head><body><h1>Test</h1></body></html>",
            text_content="Test content",
            word_count=2,
        ))
        MockCrawler.return_value = mock_crawler

        with patch("app.AnalysisOrchestrator") as MockOrchestrator:
            mock_orchestrator = MagicMock()
            mock_store = MagicMock()
            mock_store.id = "test-store-id"
            mock_store.domain = "test-cli.myshopify.com"
            mock_store.analysis_status = "completed"
            mock_store.crawl_status = "completed"
            mock_store.pages_crawled = 1
            mock_store.overall_score = 75.0
            mock_store.seo_score = 80.0
            mock_store.technical_score = 70.0
            mock_store.performance_score = 65.0
            mock_store.accessibility_score = 85.0

            async def mock_analyze(*args, **kwargs):
                return mock_store

            mock_orchestrator.analyze_store = mock_analyze
            MockOrchestrator.return_value = mock_orchestrator

            with patch("app.ReportGenerator") as MockReportGenerator:
                mock_generator = MagicMock()
                mock_generator.generate_reports = AsyncMock(return_value=[])
                MockReportGenerator.return_value = mock_generator

                with patch("app.CSVExporter") as MockCSVExporter:
                    mock_csv = MagicMock()
                    mock_csv.export_store_issues = MagicMock(return_value="/tmp/test.csv")
                    MockCSVExporter.return_value = mock_csv

                    with patch("app.JSONExporter") as MockJSONExporter:
                        mock_json = MagicMock()
                        mock_json.export_store_data = MagicMock(return_value="/tmp/test.json")
                        MockJSONExporter.return_value = mock_json

                        with patch("app._display_results"):
                            result = runner.invoke(app, ["analyze", "https://test-cli.myshopify.com", "--skip-ai"])

                            # Should complete without error
                            assert result.exit_code == 0


def test_batch_file_not_found() -> None:
    """Test batch command with non-existent file."""
    result = runner.invoke(app, ["batch", "nonexistent.txt"])
    assert result.exit_code == 1
    assert "File not found" in result.output


def test_batch_empty_file(tmp_path) -> None:
    """Test batch command with empty file."""
    empty_file = tmp_path / "empty.txt"
    empty_file.write_text("")

    result = runner.invoke(app, ["batch", str(empty_file)])
    assert result.exit_code == 1
    assert "No URLs found" in result.output


def test_batch_valid_file(tmp_path) -> None:
    """Test batch command with valid file."""
    batch_file = tmp_path / "stores.txt"
    batch_file.write_text("https://batch1.myshopify.com\nhttps://batch2.myshopify.com\n")

    with patch("app.AnalysisOrchestrator") as MockOrchestrator:
        mock_orchestrator = MagicMock()
        mock_store = MagicMock()
        mock_store.analysis_status = "completed"
        mock_store.domain = "test.myshopify.com"

        mock_analyze = AsyncMock(return_value=mock_store)
        mock_orchestrator.analyze_store = mock_analyze
        MockOrchestrator.return_value = mock_orchestrator

        with patch("app.ReportGenerator") as MockReportGenerator:
            mock_generator = MagicMock()
            mock_generator.generate_reports = AsyncMock(return_value=[])
            MockReportGenerator.return_value = mock_generator

            result = runner.invoke(app, ["batch", str(batch_file), "--skip-ai"])

            # Should process both URLs
            assert mock_analyze.call_count == 2


def test_report_invalid_store_id() -> None:
    """Test report command with invalid store ID."""
    result = runner.invoke(app, ["report", "invalid-id"])
    assert result.exit_code == 1
    assert "Invalid store ID" in result.output


def test_export_invalid_format() -> None:
    """Test export command with invalid format."""
    result = runner.invoke(app, ["export", "invalid-id", "--format", "invalid"])
    assert result.exit_code == 1
    assert "Invalid store ID" in result.output


def test_init_command() -> None:
    """Test init command."""
    with patch("app.init_db") as mock_init_db:
        result = runner.invoke(app, ["init"])
        assert result.exit_code == 0
        assert "Database initialized" in result.output
        mock_init_db.assert_called_once()


def test_stores_list_empty() -> None:
    """Test stores list with no stores."""
    with patch("app.get_db") as mock_get_db:
        mock_db = MagicMock()
        mock_db.query.return_value.order_by.return_value.all.return_value = []
        mock_get_db.return_value.__enter__.return_value = mock_db

        result = runner.invoke(app, ["stores", "list"])
        assert result.exit_code == 0
        assert "Total stores: 0" in result.output


def test_stores_delete_confirmation() -> None:
    """Test stores delete with confirmation."""
    with patch("app.get_db") as mock_get_db:
        mock_db = MagicMock()
        mock_store = MagicMock()
        mock_store.id = "12345678-1234-1234-1234-123456789012"
        mock_store.domain = "test.myshopify.com"
        mock_db.query.return_value.filter.return_value.first.return_value = mock_store
        mock_get_db.return_value.__enter__.return_value = mock_db

        # Simulate user declining
        result = runner.invoke(app, ["stores", "delete", "--id", "12345678-1234-1234-1234-123456789012"], input="no\n")
        assert result.exit_code == 0
        assert "Cancelled" in result.output


def test_url_validator() -> None:
    """Test URL validator."""
    assert URLValidator.is_valid_url("https://example.com") is True
    assert URLValidator.is_valid_url("http://example.com") is True
    assert URLValidator.is_valid_url("not-a-url") is False
    assert URLValidator.is_valid_url("") is False


def test_url_validator_shopify() -> None:
    """Test Shopify URL validator."""
    assert URLValidator.is_shopify_url("https://test.myshopify.com") is True
    assert URLValidator.is_shopify_url("https://example.com") is False
    assert URLValidator.is_shopify_url("not-a-url") is False


def test_url_normalization() -> None:
    """Test URL normalization."""
    assert URLValidator.normalize_url("https://example.com/") == "https://example.com"
    assert URLValidator.normalize_url("https://example.com") == "https://example.com"
