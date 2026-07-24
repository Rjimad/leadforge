"""Tests for deduplicator."""

from __future__ import annotations

import pytest

from discovery.deduplicator import Deduplicator
from discovery.models import Lead, LeadStatus


class TestDeduplicator:
    """Tests for Deduplicator class."""

    def setup_method(self) -> None:
        """Set up test fixtures."""
        self.deduplicator = Deduplicator()

    def test_normalize_domain_with_https(self) -> None:
        """Test normalizing domain with https protocol."""
        assert self.deduplicator.normalize_domain("https://example.com") == "example.com"

    def test_normalize_domain_with_http(self) -> None:
        """Test normalizing domain with http protocol."""
        assert self.deduplicator.normalize_domain("http://example.com") == "example.com"

    def test_normalize_domain_with_www(self) -> None:
        """Test normalizing domain with www prefix."""
        assert self.deduplicator.normalize_domain("https://www.example.com") == "example.com"

    def test_normalize_domain_with_path(self) -> None:
        """Test normalizing domain with path."""
        assert self.deduplicator.normalize_domain("https://example.com/path/to/page") == "example.com"

    def test_normalize_domain_with_query(self) -> None:
        """Test normalizing domain with query parameters."""
        assert self.deduplicator.normalize_domain("https://example.com?foo=bar") == "example.com"

    def test_normalize_domain_with_fragment(self) -> None:
        """Test normalizing domain with fragment."""
        assert self.deduplicator.normalize_domain("https://example.com#section") == "example.com"

    def test_normalize_domain_with_port(self) -> None:
        """Test normalizing domain with port."""
        assert self.deduplicator.normalize_domain("https://example.com:8080") == "example.com:8080"

    def test_normalize_domain_uppercase(self) -> None:
        """Test normalizing domain with uppercase letters."""
        assert self.deduplicator.normalize_domain("https://Example.COM") == "example.com"

    def test_normalize_domain_trailing_slash(self) -> None:
        """Test normalizing domain with trailing slash."""
        assert self.deduplicator.normalize_domain("https://example.com/") == "example.com"

    def test_normalize_domain_no_protocol(self) -> None:
        """Test normalizing domain without protocol."""
        assert self.deduplicator.normalize_domain("example.com") == "example.com"

    def test_normalize_domain_trailing_dot(self) -> None:
        """Test normalizing domain with trailing dot."""
        assert self.deduplicator.normalize_domain("https://example.com.") == "example.com"

    def test_is_duplicate_new_domain(self) -> None:
        """Test checking if new domain is duplicate."""
        lead = Lead(store_name="Test", website="https://example.com")
        assert self.deduplicator.is_duplicate(lead) is False

    def test_is_duplicate_existing_domain(self) -> None:
        """Test checking if existing domain is duplicate."""
        lead1 = Lead(store_name="Test 1", website="https://example.com")
        lead2 = Lead(store_name="Test 2", website="https://example.com")
        self.deduplicator.add_lead(lead1)
        assert self.deduplicator.is_duplicate(lead2) is True

    def test_is_duplicate_different_domain(self) -> None:
        """Test checking if different domain is duplicate."""
        lead1 = Lead(store_name="Test 1", website="https://example.com")
        lead2 = Lead(store_name="Test 2", website="https://test.com")
        self.deduplicator.add_lead(lead1)
        assert self.deduplicator.is_duplicate(lead2) is False

    def test_is_duplicate_www_variation(self) -> None:
        """Test that www and non-www are considered duplicates."""
        lead1 = Lead(store_name="Test 1", website="https://www.example.com")
        lead2 = Lead(store_name="Test 2", website="https://example.com")
        self.deduplicator.add_lead(lead1)
        assert self.deduplicator.is_duplicate(lead2) is True

    def test_add_lead(self) -> None:
        """Test adding a lead."""
        lead = Lead(store_name="Test", website="https://example.com")
        self.deduplicator.add_lead(lead)
        assert self.deduplicator.get_seen_count() == 1

    def test_add_multiple_leads(self) -> None:
        """Test adding multiple leads."""
        lead1 = Lead(store_name="Test 1", website="https://example.com")
        lead2 = Lead(store_name="Test 2", website="https://test.com")
        self.deduplicator.add_lead(lead1)
        self.deduplicator.add_lead(lead2)
        assert self.deduplicator.get_seen_count() == 2

    def test_deduplicate_no_duplicates(self) -> None:
        """Test deduplication with no duplicates."""
        leads = [
            Lead(store_name="Test 1", website="https://example.com"),
            Lead(store_name="Test 2", website="https://test.com"),
        ]
        unique, duplicates = self.deduplicator.deduplicate(leads)
        assert len(unique) == 2
        assert len(duplicates) == 0

    def test_deduplicate_with_duplicates(self) -> None:
        """Test deduplication with duplicates."""
        leads = [
            Lead(store_name="Test 1", website="https://example.com"),
            Lead(store_name="Test 2", website="https://example.com"),
            Lead(store_name="Test 3", website="https://test.com"),
        ]
        unique, duplicates = self.deduplicator.deduplicate(leads)
        assert len(unique) == 2
        assert len(duplicates) == 1
        assert duplicates[0].store_name == "Test 2"

    def test_deduplicate_preserves_order(self) -> None:
        """Test that deduplication preserves order of first occurrence."""
        leads = [
            Lead(store_name="First", website="https://example.com"),
            Lead(store_name="Second", website="https://test.com"),
            Lead(store_name="Duplicate", website="https://example.com"),
        ]
        unique, duplicates = self.deduplicator.deduplicate(leads)
        assert unique[0].store_name == "First"
        assert unique[1].store_name == "Second"

    def test_deduplicate_all_duplicates(self) -> None:
        """Test deduplication with all duplicates."""
        leads = [
            Lead(store_name="Test 1", website="https://example.com"),
            Lead(store_name="Test 2", website="https://example.com"),
            Lead(store_name="Test 3", website="https://example.com"),
        ]
        unique, duplicates = self.deduplicator.deduplicate(leads)
        assert len(unique) == 1
        assert len(duplicates) == 2

    def test_deduplicate_empty_list(self) -> None:
        """Test deduplication with empty list."""
        unique, duplicates = self.deduplicator.deduplicate([])
        assert len(unique) == 0
        assert len(duplicates) == 0

    def test_reset(self) -> None:
        """Test resetting deduplicator."""
        lead = Lead(store_name="Test", website="https://example.com")
        self.deduplicator.add_lead(lead)
        assert self.deduplicator.get_seen_count() == 1
        self.deduplicator.reset()
        assert self.deduplicator.get_seen_count() == 0

    def test_get_seen_count_empty(self) -> None:
        """Test getting seen count when empty."""
        assert self.deduplicator.get_seen_count() == 0

    def test_deduplicate_case_insensitive(self) -> None:
        """Test that deduplication is case insensitive."""
        leads = [
            Lead(store_name="Test 1", website="https://Example.COM"),
            Lead(store_name="Test 2", website="https://example.com"),
        ]
        unique, duplicates = self.deduplicator.deduplicate(leads)
        assert len(unique) == 1
        assert len(duplicates) == 1

    def test_deduplicate_with_query_params(self) -> None:
        """Test deduplication ignores query parameters."""
        leads = [
            Lead(store_name="Test 1", website="https://example.com?foo=bar"),
            Lead(store_name="Test 2", website="https://example.com?baz=qux"),
        ]
        unique, duplicates = self.deduplicator.deduplicate(leads)
        assert len(unique) == 1
        assert len(duplicates) == 1

    def test_deduplicate_with_fragments(self) -> None:
        """Test deduplication ignores fragments."""
        leads = [
            Lead(store_name="Test 1", website="https://example.com#section1"),
            Lead(store_name="Test 2", website="https://example.com#section2"),
        ]
        unique, duplicates = self.deduplicator.deduplicate(leads)
        assert len(unique) == 1
        assert len(duplicates) == 1
