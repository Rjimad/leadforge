"""Tests for discovery providers."""

from __future__ import annotations

import csv
import os
import tempfile
from pathlib import Path

import pytest

from discovery.providers import CSVProvider, ManualProvider, SearchProvider, DirectoryProvider
from discovery.models import Lead, LeadStatus


class TestManualProvider:
    """Tests for ManualProvider class."""

    def setup_method(self) -> None:
        """Set up test fixtures."""
        self.provider = ManualProvider()

    def test_provider_name(self) -> None:
        """Test provider name."""
        assert self.provider.name == "manual"

    def test_provider_description(self) -> None:
        """Test provider description."""
        assert self.provider.description == "Discovers leads from manually provided URLs"

    def test_validate_config(self) -> None:
        """Test config validation."""
        assert self.provider.validate_config({}) is True
        assert self.provider.validate_config({"urls": ["https://example.com"]}) is True

    @pytest.mark.asyncio
    async def test_discover_with_urls(self) -> None:
        """Test discovering with URLs."""
        leads = await self.provider.discover(urls=["https://example.com", "https://test.com"])
        assert len(leads) == 2
        assert all(isinstance(lead, Lead) for lead in leads)

    @pytest.mark.asyncio
    async def test_discover_without_urls(self) -> None:
        """Test discovering without URLs."""
        leads = await self.provider.discover()
        assert len(leads) == 0

    @pytest.mark.asyncio
    async def test_discover_with_empty_urls(self) -> None:
        """Test discovering with empty URLs list."""
        leads = await self.provider.discover(urls=[])
        assert len(leads) == 0

    @pytest.mark.asyncio
    async def test_discover_adds_protocol(self) -> None:
        """Test that provider adds https:// to URLs without protocol."""
        leads = await self.provider.discover(urls=["example.com"])
        assert len(leads) == 1
        assert leads[0].website == "https://example.com"

    @pytest.mark.asyncio
    async def test_discover_preserves_https(self) -> None:
        """Test that provider preserves https:// protocol."""
        leads = await self.provider.discover(urls=["https://example.com"])
        assert leads[0].website == "https://example.com"

    @pytest.mark.asyncio
    async def test_discover_preserves_http(self) -> None:
        """Test that provider preserves http:// protocol."""
        leads = await self.provider.discover(urls=["http://example.com"])
        assert leads[0].website == "http://example.com"

    @pytest.mark.asyncio
    async def test_discover_sets_source(self) -> None:
        """Test that provider sets discovery source."""
        leads = await self.provider.discover(urls=["https://example.com"])
        assert leads[0].discovery_source == "manual"

    @pytest.mark.asyncio
    async def test_discover_sets_status(self) -> None:
        """Test that provider sets lead status."""
        leads = await self.provider.discover(urls=["https://example.com"])
        assert leads[0].status == LeadStatus.NEW

    @pytest.mark.asyncio
    async def test_discover_extracts_store_name(self) -> None:
        """Test that provider extracts store name from URL."""
        leads = await self.provider.discover(urls=["https://mystore.com"])
        assert leads[0].store_name == "Mystore"

    @pytest.mark.asyncio
    async def test_discover_with_www(self) -> None:
        """Test discovering with www URL."""
        leads = await self.provider.discover(urls=["https://www.example.com"])
        assert leads[0].store_name == "Example"

    @pytest.mark.asyncio
    async def test_discover_with_subdomain(self) -> None:
        """Test discovering with subdomain URL."""
        leads = await self.provider.discover(urls=["https://shop.example.com"])
        assert leads[0].store_name == "Shop"

    @pytest.mark.asyncio
    async def test_discover_with_additional_kwargs(self) -> None:
        """Test discovering with additional kwargs."""
        leads = await self.provider.discover(
            urls=["https://example.com"],
            country="US",
            language="en",
            niche="fashion",
        )
        assert leads[0].country == "US"
        assert leads[0].language == "en"
        assert leads[0].niche == "fashion"

    @pytest.mark.asyncio
    async def test_discover_single_url(self) -> None:
        """Test discovering with single URL."""
        leads = await self.provider.discover(urls=["https://example.com"])
        assert len(leads) == 1

    @pytest.mark.asyncio
    async def test_discover_multiple_urls(self) -> None:
        """Test discovering with multiple URLs."""
        urls = [f"https://store{i}.com" for i in range(10)]
        leads = await self.provider.discover(urls=urls)
        assert len(leads) == 10


class TestCSVProvider:
    """Tests for CSVProvider class."""

    def setup_method(self) -> None:
        """Set up test fixtures."""
        self.provider = CSVProvider()

    def test_provider_name(self) -> None:
        """Test provider name."""
        assert self.provider.name == "csv"

    def test_provider_description(self) -> None:
        """Test provider description."""
        assert self.provider.description == "Discovers leads from CSV file"

    def test_validate_config(self) -> None:
        """Test config validation."""
        assert self.provider.validate_config({}) is True

    @pytest.mark.asyncio
    async def test_discover_without_file_path(self) -> None:
        """Test discovering without file_path."""
        with pytest.raises(ValueError, match="file_path is required"):
            await self.provider.discover()

    @pytest.mark.asyncio
    async def test_discover_with_nonexistent_file(self) -> None:
        """Test discovering with non-existent file."""
        with pytest.raises(FileNotFoundError):
            await self.provider.discover(file_path="/nonexistent/file.csv")

    @pytest.mark.asyncio
    async def test_discover_from_csv(self) -> None:
        """Test discovering from CSV file."""
        # Create temporary CSV file
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            writer = csv.DictWriter(f, fieldnames=["website", "store_name", "country", "niche"])
            writer.writeheader()
            writer.writerow({
                "website": "https://example.com",
                "store_name": "Example Store",
                "country": "US",
                "niche": "fashion",
            })
            writer.writerow({
                "website": "https://test.com",
                "store_name": "Test Store",
                "country": "GB",
                "niche": "electronics",
            })
            csv_path = f.name

        try:
            leads = await self.provider.discover(file_path=csv_path)
            assert len(leads) == 2
            assert leads[0].website == "https://example.com"
            assert leads[0].store_name == "Example Store"
            assert leads[0].country == "US"
            assert leads[0].niche == "fashion"
            assert leads[1].website == "https://test.com"
            assert leads[1].store_name == "Test Store"
        finally:
            os.unlink(csv_path)

    @pytest.mark.asyncio
    async def test_discover_from_csv_with_url_column(self) -> None:
        """Test discovering from CSV with url column."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            writer = csv.DictWriter(f, fieldnames=["url", "store_name"])
            writer.writeheader()
            writer.writerow({
                "url": "https://example.com",
                "store_name": "Example Store",
            })
            csv_path = f.name

        try:
            leads = await self.provider.discover(file_path=csv_path)
            assert len(leads) == 1
            assert leads[0].website == "https://example.com"
        finally:
            os.unlink(csv_path)

    @pytest.mark.asyncio
    async def test_discover_from_csv_with_domain_column(self) -> None:
        """Test discovering from CSV with domain column."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            writer = csv.DictWriter(f, fieldnames=["domain", "store_name"])
            writer.writeheader()
            writer.writerow({
                "domain": "example.com",
                "store_name": "Example Store",
            })
            csv_path = f.name

        try:
            leads = await self.provider.discover(file_path=csv_path)
            assert len(leads) == 1
            assert leads[0].website == "https://example.com"
        finally:
            os.unlink(csv_path)

    @pytest.mark.asyncio
    async def test_discover_from_csv_adds_protocol(self) -> None:
        """Test that provider adds protocol to URLs without it."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            writer = csv.DictWriter(f, fieldnames=["website"])
            writer.writeheader()
            writer.writerow({"website": "example.com"})
            csv_path = f.name

        try:
            leads = await self.provider.discover(file_path=csv_path)
            assert leads[0].website == "https://example.com"
        finally:
            os.unlink(csv_path)

    @pytest.mark.asyncio
    async def test_discover_from_csv_sets_source(self) -> None:
        """Test that provider sets discovery source."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            writer = csv.DictWriter(f, fieldnames=["website"])
            writer.writeheader()
            writer.writerow({"website": "https://example.com"})
            csv_path = f.name

        try:
            leads = await self.provider.discover(file_path=csv_path)
            assert leads[0].discovery_source == "csv"
        finally:
            os.unlink(csv_path)

    @pytest.mark.asyncio
    async def test_discover_from_csv_empty_file(self) -> None:
        """Test discovering from empty CSV file."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            writer = csv.DictWriter(f, fieldnames=["website"])
            writer.writeheader()
            # No data rows
            csv_path = f.name

        try:
            leads = await self.provider.discover(file_path=csv_path)
            assert len(leads) == 0
        finally:
            os.unlink(csv_path)

    @pytest.mark.asyncio
    async def test_discover_from_csv_missing_website(self) -> None:
        """Test discovering from CSV with missing website column."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            writer = csv.DictWriter(f, fieldnames=["store_name"])
            writer.writeheader()
            writer.writerow({"store_name": "Test Store"})
            csv_path = f.name

        try:
            leads = await self.provider.discover(file_path=csv_path)
            assert len(leads) == 0
        finally:
            os.unlink(csv_path)

    @pytest.mark.asyncio
    async def test_discover_from_csv_stores_raw_data(self) -> None:
        """Test that provider stores raw CSV data."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            writer = csv.DictWriter(f, fieldnames=["website", "store_name", "extra"])
            writer.writeheader()
            writer.writerow({
                "website": "https://example.com",
                "store_name": "Example",
                "extra": "value",
            })
            csv_path = f.name

        try:
            leads = await self.provider.discover(file_path=csv_path)
            assert leads[0].raw_data is not None
            assert leads[0].raw_data["extra"] == "value"
        finally:
            os.unlink(csv_path)


class TestSearchProvider:
    """Tests for SearchProvider class."""

    def setup_method(self) -> None:
        """Set up test fixtures."""
        self.provider = SearchProvider()

    def test_provider_name(self) -> None:
        """Test provider name."""
        assert self.provider.name == "search"

    def test_provider_description(self) -> None:
        """Test provider description."""
        assert self.provider.description == "Discovers leads from search engines (interface only)"

    def test_validate_config(self) -> None:
        """Test config validation."""
        assert self.provider.validate_config({}) is True

    @pytest.mark.asyncio
    async def test_discover_returns_empty(self) -> None:
        """Test that search provider returns empty list (no scraping)."""
        leads = await self.provider.discover(query="shopify stores")
        assert len(leads) == 0


class TestDirectoryProvider:
    """Tests for DirectoryProvider class."""

    def setup_method(self) -> None:
        """Set up test fixtures."""
        self.provider = DirectoryProvider()

    def test_provider_name(self) -> None:
        """Test provider name."""
        assert self.provider.name == "directory"

    def test_provider_description(self) -> None:
        """Test provider description."""
        assert self.provider.description == "Discovers leads from business directories (interface only)"

    def test_validate_config(self) -> None:
        """Test config validation."""
        assert self.provider.validate_config({}) is True

    @pytest.mark.asyncio
    async def test_discover_returns_empty(self) -> None:
        """Test that directory provider returns empty list (no scraping)."""
        leads = await self.provider.discover()
        assert len(leads) == 0
