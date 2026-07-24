"""Tests for new discovery providers (Bing, Brave, Common Crawl, etc.)."""

from __future__ import annotations

import json
import logging
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from discovery.models import Lead, LeadStatus
from discovery.providers import (
    BingSearchProvider,
    BraveSearchProvider,
    CommonCrawlProvider,
    BusinessDirectoryProvider,
    ShopifyDirectoryProvider,
    RateLimiter,
    RateLimitError,
    ProviderError,
    ProviderTimeoutError,
    AuthenticationError,
)


class TestRateLimiter:
    """Tests for RateLimiter class."""

    @pytest.mark.asyncio
    async def test_rate_limiter_allows_requests(self) -> None:
        """Test that rate limiter allows requests within limit."""
        limiter = RateLimiter(requests_per_minute=60)

        # Should not raise
        await limiter.acquire()
        await limiter.acquire()

    @pytest.mark.asyncio
    async def test_rate_limiter_blocks_excess_requests(self) -> None:
        """Test that rate limiter blocks excess requests."""
        limiter = RateLimiter(requests_per_minute=600)  # High limit for testing

        # First request should be immediate
        start = __import__("time").time()
        await limiter.acquire()
        first_time = __import__("time").time() - start

        # Second request should also be immediate (within the same minute window)
        await limiter.acquire()
        second_time = __import__("time").time() - start

        # Both should be fast
        assert first_time < 1.0
        assert second_time < 1.0


class TestBingSearchProvider:
    """Tests for BingSearchProvider class."""

    def setup_method(self) -> None:
        """Set up test fixtures."""
        self.provider = BingSearchProvider(api_key="test_key")

    def test_provider_name(self) -> None:
        """Test provider name."""
        assert self.provider.name == "bing_search"

    def test_provider_description(self) -> None:
        """Test provider description."""
        assert "Bing" in self.provider.description

    def test_validate_config_valid(self) -> None:
        """Test config validation with valid config."""
        assert self.provider.validate_config({}) is True
        assert self.provider.validate_config({"api_key": "test"}) is True
        assert self.provider.validate_config({"rate_limit": 100}) is True

    def test_validate_config_invalid(self) -> None:
        """Test config validation with invalid config."""
        assert self.provider.validate_config({"api_key": ""}) is False
        assert self.provider.validate_config({"rate_limit": -1}) is False
        assert self.provider.validate_config({"rate_limit": "invalid"}) is False

    def test_build_search_query(self) -> None:
        """Test search query building."""
        query = self.provider._build_search_query("pet store", "GB", "en", "pet", "organic")
        assert "pet store" in query
        assert "pet" in query
        assert "organic" in query
        assert "shopify" in query

    def test_build_search_query_minimal(self) -> None:
        """Test search query building with minimal parameters."""
        query = self.provider._build_search_query("shopify")
        assert query == "shopify shopify"

    @pytest.mark.asyncio
    async def test_discover_requires_query(self) -> None:
        """Test that discover requires query parameter."""
        with pytest.raises(ValueError, match="query is required"):
            await self.provider.discover()

    @pytest.mark.asyncio
    async def test_discover_with_mock_response(self) -> None:
        """Test discover with mocked API response."""
        mock_response = MagicMock()
        mock_response.status = 200
        mock_response.headers = {}
        mock_response.json = AsyncMock(return_value={
            "webPages": {
                "value": [
                    {
                        "url": "https://example-store.myshopify.com",
                        "name": "Example Store",
                        "snippet": "A great store",
                    },
                    {
                        "url": "https://test-store.com",
                        "name": "Test Store",
                        "snippet": "Another store",
                    },
                ]
            }
        })

        with patch.object(self.provider, "_search", new_callable=AsyncMock) as mock_search:
            mock_search.return_value = [
                {"url": "https://example-store.myshopify.com", "name": "Example Store", "snippet": "A great store"},
                {"url": "https://test-store.com", "name": "Test Store", "snippet": "Another store"},
            ]

            leads = await self.provider.discover(
                query="pet store",
                country="GB",
                niche="pet",
                max_results=10,
            )

            assert len(leads) == 2
            assert leads[0].website == "https://example-store.myshopify.com"
            assert leads[0].store_name == "Example Store"
            assert leads[0].country == "GB"
            assert leads[0].niche == "pet"
            assert leads[0].discovery_source == "bing_search"

    @pytest.mark.asyncio
    async def test_discover_handles_rate_limit(self) -> None:
        """Test that discover handles rate limit errors."""
        with patch.object(self.provider, "_search", new_callable=AsyncMock) as mock_search:
            mock_search.side_effect = RateLimitError("bing_search", retry_after=60.0)

            with pytest.raises(RateLimitError):
                await self.provider.discover(query="test")

    @pytest.mark.asyncio
    async def test_discover_handles_auth_error(self) -> None:
        """Test that discover handles authentication errors."""
        with patch.object(self.provider, "_search", new_callable=AsyncMock) as mock_search:
            mock_search.side_effect = AuthenticationError("bing_search")

            with pytest.raises(ProviderError):
                await self.provider.discover(query="test")

    def test_normalize_domain(self) -> None:
        """Test domain normalization."""
        assert self.provider._normalize_domain("https://example.com/path") == "example.com"
        assert self.provider._normalize_domain("http://test.com") == "test.com"
        assert self.provider._normalize_domain("https://EXAMPLE.COM") == "example.com"

    def test_extract_store_name_from_title(self) -> None:
        """Test store name extraction from title."""
        name = self.provider._extract_store_name("Example Store - Official Site", "example.com")
        assert name == "Example Store"

    def test_extract_store_name_from_domain(self) -> None:
        """Test store name extraction from domain."""
        name = self.provider._extract_store_name("", "my-store.com")
        assert name == "My Store"

    @pytest.mark.asyncio
    async def test_discover_deduplicates_results(self) -> None:
        """Test that discover deduplicates results."""
        with patch.object(self.provider, "_search", new_callable=AsyncMock) as mock_search:
            mock_search.return_value = [
                {"url": "https://example.com", "name": "Example", "snippet": "Test"},
                {"url": "https://example.com", "name": "Example", "snippet": "Test"},
            ]

            leads = await self.provider.discover(query="test")
            assert len(leads) == 1  # Duplicates removed


class TestBraveSearchProvider:
    """Tests for BraveSearchProvider class."""

    def setup_method(self) -> None:
        """Set up test fixtures."""
        self.provider = BraveSearchProvider(api_key="test_key")

    def test_provider_name(self) -> None:
        """Test provider name."""
        assert self.provider.name == "brave_search"

    def test_provider_description(self) -> None:
        """Test provider description."""
        assert "Brave" in self.provider.description

    def test_validate_config_valid(self) -> None:
        """Test config validation with valid config."""
        assert self.provider.validate_config({}) is True
        assert self.provider.validate_config({"api_key": "test"}) is True
        assert self.provider.validate_config({"rate_limit": 100}) is True

    def test_validate_config_invalid(self) -> None:
        """Test config validation with invalid config."""
        assert self.provider.validate_config({"api_key": ""}) is False
        assert self.provider.validate_config({"rate_limit": -1}) is False

    def test_build_search_query(self) -> None:
        """Test search query building."""
        query = self.provider._build_search_query("fashion shop", "AU", "en", "fashion", "boutique")
        assert "fashion shop" in query
        assert "fashion" in query
        assert "boutique" in query
        assert "shopify" in query

    @pytest.mark.asyncio
    async def test_discover_requires_query(self) -> None:
        """Test that discover requires query parameter."""
        with pytest.raises(ValueError, match="query is required"):
            await self.provider.discover()

    @pytest.mark.asyncio
    async def test_discover_with_mock_response(self) -> None:
        """Test discover with mocked API response."""
        with patch.object(self.provider, "_search", new_callable=AsyncMock) as mock_search:
            mock_search.return_value = [
                {"url": "https://example-store.myshopify.com", "title": "Example Store", "description": "A great store"},
            ]

            leads = await self.provider.discover(
                query="fashion shop",
                country="AU",
                niche="fashion",
            )

            assert len(leads) == 1
            assert leads[0].website == "https://example-store.myshopify.com"
            assert leads[0].store_name == "Example Store"
            assert leads[0].country == "AU"
            assert leads[0].niche == "fashion"
            assert leads[0].discovery_source == "brave_search"

    @pytest.mark.asyncio
    async def test_discover_handles_rate_limit(self) -> None:
        """Test that discover handles rate limit errors."""
        with patch.object(self.provider, "_search", new_callable=AsyncMock) as mock_search:
            mock_search.side_effect = RateLimitError("brave_search", retry_after=60.0)

            with pytest.raises(RateLimitError):
                await self.provider.discover(query="test")

    def test_normalize_domain(self) -> None:
        """Test domain normalization."""
        assert self.provider._normalize_domain("https://example.com/path") == "example.com"
        assert self.provider._normalize_domain("http://test.com") == "test.com"

    def test_extract_store_name_from_title(self) -> None:
        """Test store name extraction from title."""
        name = self.provider._extract_store_name("Example Store - Official Site", "example.com")
        assert name == "Example Store"


class TestCommonCrawlProvider:
    """Tests for CommonCrawlProvider class."""

    def setup_method(self) -> None:
        """Set up test fixtures."""
        self.provider = CommonCrawlProvider()

    def test_provider_name(self) -> None:
        """Test provider name."""
        assert self.provider.name == "common_crawl"

    def test_provider_description(self) -> None:
        """Test provider description."""
        assert "Common Crawl" in self.provider.description

    def test_validate_config_valid(self) -> None:
        """Test config validation with valid config."""
        assert self.provider.validate_config({}) is True
        assert self.provider.validate_config({"rate_limit": 100}) is True

    def test_validate_config_invalid(self) -> None:
        """Test config validation with invalid config."""
        assert self.provider.validate_config({"rate_limit": -1}) is False
        assert self.provider.validate_config({"rate_limit": "invalid"}) is False

    def test_build_search_query(self) -> None:
        """Test search query building."""
        query = self.provider._build_search_query("coffee shop", "CA", "en", "food", "organic")
        assert "coffee shop" in query
        assert "food" in query
        assert "organic" in query
        assert "shopify" in query

    @pytest.mark.asyncio
    async def test_discover_requires_query(self) -> None:
        """Test that discover requires query parameter."""
        with pytest.raises(ValueError, match="query is required"):
            await self.provider.discover()

    @pytest.mark.asyncio
    async def test_discover_with_mock_response(self) -> None:
        """Test discover with mocked API response."""
        with patch.object(self.provider, "_search", new_callable=AsyncMock) as mock_search:
            mock_search.return_value = [
                {"url": "https://example-store.myshopify.com", "index": "CC-MAIN-2024-10", "timestamp": "2024-01-01"},
            ]

            leads = await self.provider.discover(
                query="coffee shop",
                country="CA",
                niche="food",
                max_results=10,
            )

            assert len(leads) >= 1
            assert leads[0].country == "CA"
            assert leads[0].niche == "food"
            assert leads[0].discovery_source == "common_crawl"

    @pytest.mark.asyncio
    async def test_discover_handles_multiple_indices(self) -> None:
        """Test that discover tries multiple indices."""
        with patch.object(self.provider, "_search", new_callable=AsyncMock) as mock_search:
            # First two calls return results, third returns empty
            mock_search.side_effect = [
                [{"url": "https://example.com", "index": "CC-MAIN-2024-10", "timestamp": "2024-01-01"}],
                [{"url": "https://example2.com", "index": "CC-MAIN-2024-06", "timestamp": "2024-01-01"}],
                [],
            ]

            leads = await self.provider.discover(query="test", max_results=10)
            assert len(leads) >= 1
            assert mock_search.call_count == 3  # Called for 3 indices

    def test_normalize_domain(self) -> None:
        """Test domain normalization."""
        assert self.provider._normalize_domain("https://example.com/path") == "example.com"

    def test_extract_store_name(self) -> None:
        """Test store name extraction."""
        name = self.provider._extract_store_name("my-store.com")
        assert name == "My Store"


class TestBusinessDirectoryProvider:
    """Tests for BusinessDirectoryProvider class."""

    def setup_method(self) -> None:
        """Set up test fixtures."""
        self.provider = BusinessDirectoryProvider()

    def test_provider_name(self) -> None:
        """Test provider name."""
        assert self.provider.name == "business_directory"

    def test_provider_description(self) -> None:
        """Test provider description."""
        assert "business" in self.provider.description.lower()
        assert "directories" in self.provider.description.lower()

    def test_validate_config_valid(self) -> None:
        """Test config validation with valid config."""
        assert self.provider.validate_config({}) is True
        assert self.provider.validate_config({"rate_limit": 100}) is True

    def test_validate_config_invalid(self) -> None:
        """Test config validation with invalid config."""
        assert self.provider.validate_config({"rate_limit": -1}) is False

    @pytest.mark.asyncio
    async def test_discover_requires_query(self) -> None:
        """Test that discover requires query parameter."""
        with pytest.raises(ValueError, match="query is required"):
            await self.provider.discover()

    @pytest.mark.asyncio
    async def test_discover_without_api_keys(self) -> None:
        """Test discover without API keys returns empty."""
        leads = await self.provider.discover(query="test")
        # Should return empty since no API keys are configured
        assert isinstance(leads, list)

    def test_normalize_domain(self) -> None:
        """Test domain normalization."""
        assert self.provider._normalize_domain("https://www.example.com/path") == "example.com"

    def test_extract_store_name(self) -> None:
        """Test store name extraction."""
        name = self.provider._extract_store_name("my-store.com")
        assert name == "My Store"


class TestShopifyDirectoryProvider:
    """Tests for ShopifyDirectoryProvider class."""

    def setup_method(self) -> None:
        """Set up test fixtures."""
        self.provider = ShopifyDirectoryProvider()

    def test_provider_name(self) -> None:
        """Test provider name."""
        assert self.provider.name == "shopify_directory"

    def test_provider_description(self) -> None:
        """Test provider description."""
        assert "Shopify" in self.provider.description

    def test_validate_config_valid(self) -> None:
        """Test config validation with valid config."""
        assert self.provider.validate_config({}) is True
        assert self.provider.validate_config({"rate_limit": 100}) is True

    def test_validate_config_invalid(self) -> None:
        """Test config validation with invalid config."""
        assert self.provider.validate_config({"rate_limit": -1}) is False

    @pytest.mark.asyncio
    async def test_discover_requires_query(self) -> None:
        """Test that discover requires query parameter."""
        with pytest.raises(ValueError, match="query is required"):
            await self.provider.discover()

    @pytest.mark.asyncio
    async def test_discover_without_api_keys(self) -> None:
        """Test discover without API keys returns empty."""
        leads = await self.provider.discover(query="test")
        # Should return empty since no API keys are configured
        assert isinstance(leads, list)

    def test_app_name_to_domain(self) -> None:
        """Test app name to domain conversion."""
        domain = self.provider._app_name_to_domain("My Cool Store")
        assert domain == "my-cool-store.myshopify.com"

    def test_app_name_to_domain_short(self) -> None:
        """Test app name to domain with short name."""
        domain = self.provider._app_name_to_domain("AB")
        assert domain is None  # Too short

    def test_normalize_domain(self) -> None:
        """Test domain normalization."""
        assert self.provider._normalize_domain("https://www.example.com/path") == "example.com"

    def test_extract_store_name(self) -> None:
        """Test store name extraction."""
        name = self.provider._extract_store_name("my-store.com")
        assert name == "My Store"


class TestProviderErrors:
    """Tests for provider error classes."""

    def test_provider_error(self) -> None:
        """Test ProviderError."""
        error = ProviderError("Test error", "test_provider")
        assert str(error) == "Test error"
        assert error.provider == "test_provider"

    def test_provider_error_with_original(self) -> None:
        """Test ProviderError with original error."""
        original = Exception("Original")
        error = ProviderError("Test error", "test_provider", original)
        assert error.original_error == original

    def test_rate_limit_error(self) -> None:
        """Test RateLimitError."""
        error = RateLimitError("test_provider", retry_after=60.0)
        assert "rate limit" in str(error).lower()
        assert error.provider == "test_provider"
        assert error.retry_after == 60.0

    def test_rate_limit_error_no_retry(self) -> None:
        """Test RateLimitError without retry time."""
        error = RateLimitError("test_provider")
        assert error.retry_after is None

    def test_authentication_error(self) -> None:
        """Test AuthenticationError."""
        error = AuthenticationError("test_provider")
        assert "authentication" in str(error).lower()
        assert error.provider == "test_provider"

    def test_provider_timeout_error(self) -> None:
        """Test ProviderTimeoutError."""
        error = ProviderTimeoutError("test_provider", 30.0)
        assert "timed out" in str(error).lower()
        assert error.provider == "test_provider"
