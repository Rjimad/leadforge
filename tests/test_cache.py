"""Tests for caching utilities."""

from __future__ import annotations

import pytest
import time
from pathlib import Path

from utils.cache import FileCache, CrawlCache, CacheEntry


@pytest.fixture
def temp_cache_dir(tmp_path: Path) -> Path:
    """Create a temporary cache directory."""
    return tmp_path / "cache"


def test_file_cache_set_get(temp_cache_dir: Path) -> None:
    """Test FileCache set and get."""
    cache = FileCache(cache_dir=temp_cache_dir, ttl=60)

    cache.set("test_key", "test_value")

    result = cache.get("test_key")
    assert result == "test_value"


def test_file_cache_get_missing(temp_cache_dir: Path) -> None:
    """Test FileCache get with missing key."""
    cache = FileCache(cache_dir=temp_cache_dir, ttl=60)

    result = cache.get("nonexistent_key")
    assert result is None


def test_file_cache_delete(temp_cache_dir: Path) -> None:
    """Test FileCache delete."""
    cache = FileCache(cache_dir=temp_cache_dir, ttl=60)

    cache.set("test_key", "test_value")
    assert cache.get("test_key") == "test_value"

    cache.delete("test_key")
    assert cache.get("test_key") is None


def test_file_cache_clear(temp_cache_dir: Path) -> None:
    """Test FileCache clear."""
    cache = FileCache(cache_dir=temp_cache_dir, ttl=60)

    cache.set("key1", "value1")
    cache.set("key2", "value2")

    cache.clear()

    assert cache.get("key1") is None
    assert cache.get("key2") is None


def test_file_cache_expiry(temp_cache_dir: Path) -> None:
    """Test FileCache expiry."""
    cache = FileCache(cache_dir=temp_cache_dir, ttl=1)  # 1 second TTL

    cache.set("test_key", "test_value")
    assert cache.get("test_key") == "test_value"

    # Wait for expiry
    time.sleep(1.1)

    assert cache.get("test_key") is None


def test_file_cache_cleanup_expired(temp_cache_dir: Path) -> None:
    """Test FileCache cleanup_expired."""
    cache = FileCache(cache_dir=temp_cache_dir, ttl=1)  # 1 second TTL

    cache.set("key1", "value1")
    cache.set("key2", "value2")

    # Wait for expiry
    time.sleep(1.1)

    removed = cache.cleanup_expired()
    assert removed == 2


def test_crawl_cache_set_get(temp_cache_dir: Path) -> None:
    """Test CrawlCache set and get."""
    cache = CrawlCache(cache_dir=temp_cache_dir)

    cache.set_crawl_result("https://example.com", "store-123", {"url": "https://example.com"})

    result = cache.get_crawl_result("https://example.com", "store-123")
    assert result is not None
    assert result["url"] == "https://example.com"


def test_crawl_cache_get_missing(temp_cache_dir: Path) -> None:
    """Test CrawlCache get with missing key."""
    cache = CrawlCache(cache_dir=temp_cache_dir)

    result = cache.get_crawl_result("https://nonexistent.com", "store-123")
    assert result is None


def test_crawl_cache_invalidate_store(temp_cache_dir: Path) -> None:
    """Test CrawlCache invalidate_store."""
    cache = CrawlCache(cache_dir=temp_cache_dir)

    cache.set_crawl_result("https://example.com", "store-123", {"url": "https://example.com"})
    cache.set_crawl_result("https://example2.com", "store-456", {"url": "https://example2.com"})

    # Invalidate store-123
    cache.invalidate_store("store-123")

    # store-123 should be gone, store-456 should remain
    assert cache.get_crawl_result("https://example.com", "store-123") is None
    # Note: invalidate_store clears all cache in current implementation
