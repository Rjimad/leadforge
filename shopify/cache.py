"""Shopify analysis caching.

Caching utilities for Shopify analysis results.
"""

from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path
from typing import Any


class ShopifyAnalysisCache:
    """Cache for Shopify analysis results."""

    def __init__(self, cache_dir: str | Path | None = None, ttl: int = 3600) -> None:
        """Initialize cache.

        Args:
            cache_dir: Cache directory path.
            ttl: Time to live in seconds.
        """
        self.cache_dir = Path(cache_dir) if cache_dir else Path(".cache/shopify")
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.ttl = ttl

    def _get_cache_key(self, url: str, analysis_type: str) -> str:
        """Generate cache key.

        Args:
            url: URL being analyzed.
            analysis_type: Type of analysis.

        Returns:
            Cache key string.
        """
        key_string = f"{url}:{analysis_type}"
        return hashlib.md5(key_string.encode()).hexdigest()

    def _get_cache_path(self, cache_key: str) -> Path:
        """Get cache file path.

        Args:
            cache_key: Cache key.

        Returns:
            Cache file path.
        """
        return self.cache_dir / f"{cache_key}.json"

    def get(self, url: str, analysis_type: str) -> dict[str, Any] | None:
        """Get cached analysis result.

        Args:
            url: URL being analyzed.
            analysis_type: Type of analysis.

        Returns:
            Cached result or None.
        """
        cache_key = self._get_cache_key(url, analysis_type)
        cache_path = self._get_cache_path(cache_key)

        if not cache_path.exists():
            return None

        try:
            with open(cache_path, "r", encoding="utf-8") as f:
                cached_data = json.load(f)

            # Check TTL
            cached_time = cached_data.get("timestamp", 0)
            if time.time() - cached_time > self.ttl:
                cache_path.unlink()
                return None

            return cached_data.get("result")
        except (json.JSONDecodeError, OSError):
            return None

    def set(self, url: str, analysis_type: str, result: dict[str, Any]) -> None:
        """Cache analysis result.

        Args:
            url: URL being analyzed.
            analysis_type: Type of analysis.
            result: Analysis result to cache.
        """
        cache_key = self._get_cache_key(url, analysis_type)
        cache_path = self._get_cache_path(cache_key)

        try:
            cache_data = {
                "timestamp": time.time(),
                "url": url,
                "analysis_type": analysis_type,
                "result": result,
            }
            with open(cache_path, "w", encoding="utf-8") as f:
                json.dump(cache_data, f)
        except OSError:
            pass

    def clear(self) -> None:
        """Clear all cached data."""
        for cache_file in self.cache_dir.glob("*.json"):
            try:
                cache_file.unlink()
            except OSError:
                pass

    def clear_expired(self) -> None:
        """Clear expired cache entries."""
        current_time = time.time()
        for cache_file in self.cache_dir.glob("*.json"):
            try:
                with open(cache_file, "r", encoding="utf-8") as f:
                    cached_data = json.load(f)
                cached_time = cached_data.get("timestamp", 0)
                if current_time - cached_time > self.ttl:
                    cache_file.unlink()
            except (json.JSONDecodeError, OSError):
                try:
                    cache_file.unlink()
                except OSError:
                    pass
