"""Tests for exporters module."""

from __future__ import annotations

import csv
import json
import os
import sys
import pytest
from pathlib import Path
from unittest.mock import MagicMock, patch

from exporters.csv import CSVExporter
from exporters.json import JSONExporter
from exporters.sheets import GoogleSheetsExporter
from database.models.store import Store
from database.models.page import Page
from database.models.issue import Issue


@pytest.fixture
def export_store(test_db) -> Store:
    """Create a store for export tests."""
    store = Store(
        url="https://export-test.myshopify.com",
        domain="export-test.myshopify.com",
        platform="shopify",
    )
    test_db.add(store)
    test_db.commit()
    test_db.refresh(store)
    return store


@pytest.fixture
def export_page(test_db, export_store: Store) -> Page:
    """Create a page for export tests."""
    page = Page(
        store_id=export_store.id,
        url="https://export-test.myshopify.com",
        normalized_url="https://export-test.myshopify.com",
        page_type="homepage",
    )
    test_db.add(page)
    test_db.commit()
    test_db.refresh(page)
    return page


@pytest.fixture
def export_issues(test_db, export_store: Store, export_page: Page) -> list[Issue]:
    """Create issues for export tests."""
    issues = [
        Issue(
            store_id=export_store.id,
            page_id=export_page.id,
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
            store_id=export_store.id,
            page_id=export_page.id,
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


def test_csv_exporter_issues(test_db, export_store: Store, export_issues: list[Issue], tmp_path: Path) -> None:
    """Test CSV export of issues."""
    exporter = CSVExporter()
    output_path = tmp_path / "issues.csv"
    path = exporter.export_store_issues(test_db, export_store, output_path)

    assert path.exists()
    assert path.suffix == ".csv"

    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        assert len(rows) == len(export_issues)


def test_csv_exporter_stores(test_db, export_store: Store, tmp_path: Path) -> None:
    """Test CSV export of stores."""
    exporter = CSVExporter()
    output_path = tmp_path / "stores.csv"
    path = exporter.export_stores(test_db, output_path)

    assert path.exists()
    assert path.suffix == ".csv"


def test_json_exporter(test_db, export_store: Store, export_issues: list[Issue], tmp_path: Path) -> None:
    """Test JSON export."""
    exporter = JSONExporter()
    output_path = tmp_path / "store.json"
    path = exporter.export_store_data(test_db, export_store, output_path)

    assert path.exists()
    assert path.suffix == ".json"

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
        assert "store" in data
        assert "issues" in data


def test_json_exporter_structure(test_db, export_store: Store, export_issues: list[Issue], tmp_path: Path) -> None:
    """Test JSON export structure."""
    exporter = JSONExporter()
    output_path = tmp_path / "store.json"
    path = exporter.export_store_data(test_db, export_store, output_path)

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    assert data["store"]["domain"] == export_store.domain
    assert len(data["issues"]) == len(export_issues)
    assert "summary" in data


def test_google_sheets_exporter_init() -> None:
    """Test Google Sheets exporter initialization."""
    exporter = GoogleSheetsExporter()
    assert exporter is not None


def test_google_sheets_exporter_missing_dependencies() -> None:
    """Test Google Sheets exporter with missing dependencies."""
    with patch.dict(sys.modules, {"gspread": None}):
        exporter = GoogleSheetsExporter()
        with pytest.raises(ImportError):
            exporter.export_store_issues(None, None)
