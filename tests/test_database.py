"""Tests for database module."""

from __future__ import annotations

import pytest

from database.connection import Base, get_db, init_db
from database.models.store import Store
from database.models.page import Page
from database.models.issue import Issue


def test_init_db(test_db) -> None:
    """Test database initialization."""
    # Tables should be created by fixture
    from sqlalchemy import inspect
    inspector = inspect(test_db.bind)
    tables = inspector.get_table_names()

    assert "stores" in tables
    assert "pages" in tables
    assert "issues" in tables
    assert "reports" in tables
    assert "emails" in tables
    assert "logs" in tables


def test_store_crud(test_db) -> None:
    """Test store CRUD operations."""
    # Create
    store = Store(
        url="https://test.myshopify.com",
        domain="test.myshopify.com",
        platform="shopify",
    )
    test_db.add(store)
    test_db.commit()
    test_db.refresh(store)

    assert store.id is not None
    assert store.url == "https://test.myshopify.com"

    # Read
    retrieved = test_db.query(Store).filter(Store.url == "https://test.myshopify.com").first()
    assert retrieved is not None
    assert retrieved.domain == "test.myshopify.com"

    # Update
    store.crawl_status = "completed"
    test_db.commit()
    test_db.refresh(store)
    assert store.crawl_status == "completed"

    # Delete
    test_db.delete(store)
    test_db.commit()
    assert test_db.query(Store).filter(Store.url == "https://test.myshopify.com").first() is None


def test_page_creation(test_db) -> None:
    """Test page creation."""
    store = Store(url="https://test.myshopify.com", domain="test.myshopify.com")
    test_db.add(store)
    test_db.commit()

    page = Page(
        store_id=store.id,
        url="https://test.myshopify.com/products/test",
        normalized_url="https://test.myshopify.com/products/test",
        page_type="product",
    )
    test_db.add(page)
    test_db.commit()
    test_db.refresh(page)

    assert page.id is not None
    assert page.page_type == "product"
    assert page.store_id == store.id


def test_issue_creation(test_db) -> None:
    """Test issue creation."""
    store = Store(url="https://test-issue.myshopify.com", domain="test-issue.myshopify.com")
    test_db.add(store)
    test_db.commit()

    page = Page(
        store_id=store.id,
        url="https://test-issue.myshopify.com",
        normalized_url="https://test-issue.myshopify.com",
        page_type="homepage",
    )
    test_db.add(page)
    test_db.commit()

    issue = Issue(
        store_id=store.id,
        page_id=page.id,
        category="seo",
        analyzer="test",
        title="Missing title",
        description="Page is missing a title tag",
        severity="high",
        confidence=100.0,
        business_impact=80.0,
        opportunity_score=85.0,
        recommendation="Add a title tag",
    )
    test_db.add(issue)
    test_db.commit()
    test_db.refresh(issue)

    assert issue.id is not None
    assert issue.category == "seo"
    assert issue.opportunity_score == 85.0
