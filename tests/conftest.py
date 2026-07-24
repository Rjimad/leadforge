"""Test configuration and fixtures for LeadForge AI."""

from __future__ import annotations

import os
import sys
import tempfile
from typing import Generator

# Set environment variables BEFORE any imports that use config
os.environ["DATABASE_URL"] = "sqlite:///./test_leadforge.db"
os.environ["DEBUG"] = "false"
os.environ["LOG_LEVEL"] = "INFO"
os.environ["FIRECRAWL_API_KEY"] = "test_firecrawl_key"
os.environ["GEMINI_API_KEY"] = "test_gemini_key"
os.environ["REPORT_FORMATS"] = "json,markdown,pdf"
os.environ["REPORT_OUTPUT_DIR"] = "./output"

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from database.connection import Base


@pytest.fixture(scope="session")
def test_db_url() -> str:
    """Create temporary database URL for testing."""
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        return f"sqlite:///{f.name}"


@pytest.fixture(scope="session")
def test_engine(test_db_url: str):
    """Create test database engine."""
    engine = create_engine(test_db_url, connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    yield engine
    engine.dispose()


@pytest.fixture(scope="function")
def test_db(test_engine) -> Generator[Session, None, None]:
    """Create test database session."""
    TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    session = TestSessionLocal()
    
    # Clean all tables before each test to avoid cross-test contamination
    for table in reversed(Base.metadata.sorted_tables):
        session.execute(text(f"DELETE FROM {table.name}"))
    session.commit()
    
    yield session
    session.rollback()
    session.close()


@pytest.fixture(scope="function", autouse=True)
def clear_cache():
    """Clear file-based caches before each test to avoid cross-test contamination."""
    from pathlib import Path
    cache_dir = Path(".cache")
    if cache_dir.exists():
        for cache_file in cache_dir.glob("**/*.json"):
            try:
                cache_file.unlink()
            except OSError:
                pass
    yield
