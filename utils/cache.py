"""Caching layer for LeadForge AI.

Provides caching for Firecrawl results and other expensive operations.
"""

from __future__ import annotations

import hashlib
import json
import os
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional


@dataclass
class CacheEntry:
    """Cache entry with metadata."""

    key: str
    value: Any
    created_at: float = field(default_factory=time.time)
    expires_at: float | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def is_expired(self) -> bool:
        """Check if cache entry is expired.

        Returns:
            True if expired, False otherwise.
        """
        if self.expires_at is None:
            return False
        return time.time() > self.expires_at


class FileCache:
    """File-based cache for storing crawl results and analysis data."""

    def __init__(self, cache_dir: str | Path | None = None, ttl: int = 86400) -> None:
        """Initialize file cache.

        Args:
            cache_dir: Directory for cache files.
            ttl: Time to live in seconds (default: 24 hours).
        """
        self.cache_dir = Path(cache_dir) if cache_dir else Path(".cache")
        self.ttl = ttl
        self._ensure_cache_dir()

    def _ensure_cache_dir(self) -> None:
        """Ensure cache directory exists."""
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def _get_cache_path(self, key: str) -> Path:
        """Get cache file path for a key.

        Args:
            key: Cache key.

        Returns:
            Path to cache file.
        """
        key_hash = hashlib.sha256(key.encode()).hexdigest()[:16]
        return self.cache_dir / f"{key_hash}.json"

    def get(self, key: str) -> Any | None:
        """Get value from cache.

        Args:
            key: Cache key.

        Returns:
            Cached value or None if not found/expired.
        """
        cache_path = self._get_cache_path(key)

        if not cache_path.exists():
            return None

        try:
            with open(cache_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            entry = CacheEntry(
                key=data["key"],
                value=data["value"],
                created_at=data["created_at"],
                expires_at=data.get("expires_at"),
                metadata=data.get("metadata", {}),
            )

            if entry.is_expired():
                self.delete(key)
                return None

            return entry.value

        except (json.JSONDecodeError, KeyError, OSError):
            return None

    def set(
        self,
        key: str,
        value: Any,
        ttl: int | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        """Set value in cache.

        Args:
            key: Cache key.
            value: Value to cache.
            ttl: Time to live in seconds.
            metadata: Additional metadata.
        """
        cache_path = self._get_cache_path(key)
        ttl = ttl or self.ttl

        entry = CacheEntry(
            key=key,
            value=value,
            created_at=time.time(),
            expires_at=time.time() + ttl,
            metadata=metadata or {},
        )

        try:
            with open(cache_path, "w", encoding="utf-8") as f:
                json.dump({
                    "key": entry.key,
                    "value": entry.value,
                    "created_at": entry.created_at,
                    "expires_at": entry.expires_at,
                    "metadata": entry.metadata,
                }, f, default=str)
        except OSError:
            pass

    def delete(self, key: str) -> None:
        """Delete value from cache.

        Args:
            key: Cache key.
        """
        cache_path = self._get_cache_path(key)
        try:
            cache_path.unlink()
        except OSError:
            pass

    def clear(self) -> None:
        """Clear all cache entries."""
        for cache_file in self.cache_dir.glob("*.json"):
            try:
                cache_file.unlink()
            except OSError:
                pass

    def cleanup_expired(self) -> int:
        """Remove expired cache entries.

        Returns:
            Number of entries removed.
        """
        removed = 0
        for cache_file in self.cache_dir.glob("*.json"):
            try:
                with open(cache_file, "r", encoding="utf-8") as f:
                    data = json.load(f)

                if data.get("expires_at") and time.time() > data["expires_at"]:
                    cache_file.unlink()
                    removed += 1
            except (json.JSONDecodeError, KeyError, OSError):
                pass

        return removed


class CrawlCache:
    """Specialized cache for crawl results."""

    def __init__(self, cache_dir: str | Path | None = None) -> None:
        """Initialize crawl cache.

        Args:
            cache_dir: Directory for cache files.
        """
        self.cache = FileCache(
            cache_dir=Path(cache_dir) / "crawls" if cache_dir else Path(".cache/crawls"),
            ttl=86400 * 7,  # 7 days
        )

    def _make_key(self, url: str, store_id: str) -> str:
        """Make cache key for a URL.

        Args:
            url: URL to cache.
            store_id: Store ID.

        Returns:
            Cache key.
        """
        return f"crawl:{store_id}:{url}"

    def get_crawl_result(self, url: str, store_id: str) -> dict[str, Any] | None:
        """Get cached crawl result.

        Args:
            url: URL that was crawled.
            store_id: Store ID.

        Returns:
            Cached crawl result or None.
        """
        return self.cache.get(self._make_key(url, store_id))

    def set_crawl_result(
        self,
        url: str,
        store_id: str,
        result: dict[str, Any],
    ) -> None:
        """Cache crawl result.

        Args:
            url: URL that was crawled.
            store_id: Store ID.
            result: Crawl result to cache.
        """
        self.cache.set(
            self._make_key(url, store_id),
            result,
            metadata={"url": url, "store_id": store_id},
        )

    def invalidate_store(self, store_id: str) -> None:
        """Invalidate all cached results for a store.

        Args:
            store_id: Store ID.
        """
        # This is a simplified implementation
        # In production, you'd want to track all keys per store
        self.cache.clear()
