"""Tests for filter engine."""

from __future__ import annotations

import pytest

from discovery.filters import FilterEngine, FilterConfig
from discovery.models import Lead, LeadStatus


class TestFilterConfig:
    """Tests for FilterConfig dataclass."""

    def test_default_config(self) -> None:
        """Test default filter configuration."""
        config = FilterConfig()
        assert config.countries is None
        assert config.languages is None
        assert config.niches is None
        assert config.require_https is False
        assert config.min_shopify_confidence == 0.7
        assert config.require_reachable is False
        assert config.blacklist == []
        assert config.whitelist is None

    def test_custom_config(self) -> None:
        """Test custom filter configuration."""
        config = FilterConfig(
            countries=["US", "GB"],
            languages=["en"],
            niches=["fashion"],
            require_https=True,
            min_shopify_confidence=0.8,
            blacklist=["spam.com"],
            whitelist=["trusted.com"],
        )
        assert config.countries == ["US", "GB"]
        assert config.languages == ["en"]
        assert config.niches == ["fashion"]
        assert config.require_https is True
        assert config.min_shopify_confidence == 0.8
        assert config.blacklist == ["spam.com"]
        assert config.whitelist == ["trusted.com"]


class TestFilterEngine:
    """Tests for FilterEngine class."""

    def setup_method(self) -> None:
        """Set up test fixtures."""
        self.engine = FilterEngine()

    def test_engine_initialization(self) -> None:
        """Test filter engine initialization."""
        engine = FilterEngine()
        assert engine.config is not None
        assert engine.config.min_shopify_confidence == 0.7

    def test_apply_filters_empty_list(self) -> None:
        """Test applying filters to empty list."""
        accepted, rejected = self.engine.apply_filters([])
        assert len(accepted) == 0
        assert len(rejected) == 0

    def test_apply_filters_default_config(self) -> None:
        """Test applying filters with default config."""
        leads = [
            Lead(store_name="Test 1", website="https://example.com", shopify_confidence=0.9),
            Lead(store_name="Test 2", website="https://test.com", shopify_confidence=0.5),
        ]
        accepted, rejected = self.engine.apply_filters(leads)
        # Default min_shopify_confidence is 0.7
        assert len(accepted) == 1
        assert len(rejected) == 1
        assert accepted[0].store_name == "Test 1"
        assert rejected[0].store_name == "Test 2"

    def test_filter_by_country(self) -> None:
        """Test filtering by country."""
        config = FilterConfig(countries=["US", "GB"])
        engine = FilterEngine(config)
        leads = [
            Lead(store_name="US Store", website="https://example.com", country="US", shopify_confidence=0.9),
            Lead(store_name="GB Store", website="https://test.com", country="GB", shopify_confidence=0.9),
            Lead(store_name="CA Store", website="https://ca.com", country="CA", shopify_confidence=0.9),
        ]
        accepted, rejected = engine.apply_filters(leads)
        assert len(accepted) == 2
        assert len(rejected) == 1
        assert rejected[0].store_name == "CA Store"

    def test_filter_by_country_no_country_set(self) -> None:
        """Test filtering by country when lead has no country."""
        config = FilterConfig(countries=["US"])
        engine = FilterEngine(config)
        leads = [
            Lead(store_name="No Country", website="https://example.com", shopify_confidence=0.9),
        ]
        accepted, rejected = engine.apply_filters(leads)
        # Lead without country should pass when country filter is set
        # (filter only applies if lead.country is set)
        assert len(accepted) == 1

    def test_filter_by_language(self) -> None:
        """Test filtering by language."""
        config = FilterConfig(languages=["en", "fr"])
        engine = FilterEngine(config)
        leads = [
            Lead(store_name="EN Store", website="https://example.com", language="en", shopify_confidence=0.9),
            Lead(store_name="FR Store", website="https://test.com", language="fr", shopify_confidence=0.9),
            Lead(store_name="DE Store", website="https://de.com", language="de", shopify_confidence=0.9),
        ]
        accepted, rejected = engine.apply_filters(leads)
        assert len(accepted) == 2
        assert len(rejected) == 1
        assert rejected[0].store_name == "DE Store"

    def test_filter_by_niche(self) -> None:
        """Test filtering by niche."""
        config = FilterConfig(niches=["fashion", "electronics"])
        engine = FilterEngine(config)
        leads = [
            Lead(store_name="Fashion", website="https://example.com", niche="fashion", shopify_confidence=0.9),
            Lead(store_name="Electronics", website="https://test.com", niche="electronics", shopify_confidence=0.9),
            Lead(store_name="Books", website="https://books.com", niche="books", shopify_confidence=0.9),
        ]
        accepted, rejected = engine.apply_filters(leads)
        assert len(accepted) == 2
        assert len(rejected) == 1
        assert rejected[0].store_name == "Books"

    def test_filter_require_https(self) -> None:
        """Test filtering by HTTPS requirement."""
        config = FilterConfig(require_https=True)
        engine = FilterEngine(config)
        leads = [
            Lead(store_name="HTTPS", website="https://example.com", shopify_confidence=0.9),
            Lead(store_name="HTTP", website="http://test.com", shopify_confidence=0.9),
        ]
        accepted, rejected = engine.apply_filters(leads)
        assert len(accepted) == 1
        assert len(rejected) == 1
        assert accepted[0].store_name == "HTTPS"
        assert rejected[0].store_name == "HTTP"

    def test_filter_min_shopify_confidence(self) -> None:
        """Test filtering by minimum Shopify confidence."""
        config = FilterConfig(min_shopify_confidence=0.8)
        engine = FilterEngine(config)
        leads = [
            Lead(store_name="High", website="https://example.com", shopify_confidence=0.95),
            Lead(store_name="Medium", website="https://test.com", shopify_confidence=0.75),
            Lead(store_name="Low", website="https://low.com", shopify_confidence=0.5),
        ]
        accepted, rejected = engine.apply_filters(leads)
        assert len(accepted) == 1
        assert len(rejected) == 2
        assert accepted[0].store_name == "High"
        assert rejected[0].store_name == "Medium"
        assert rejected[1].store_name == "Low"

    def test_filter_blacklist(self) -> None:
        """Test filtering by blacklist."""
        config = FilterConfig(blacklist=["spam.com", "bad.com"])
        engine = FilterEngine(config)
        leads = [
            Lead(store_name="Good", website="https://example.com", shopify_confidence=0.9),
            Lead(store_name="Spam", website="https://spam.com", shopify_confidence=0.9),
            Lead(store_name="Bad", website="https://bad.com", shopify_confidence=0.9),
        ]
        accepted, rejected = engine.apply_filters(leads)
        assert len(accepted) == 1
        assert len(rejected) == 2
        assert accepted[0].store_name == "Good"

    def test_filter_blacklist_subdomain(self) -> None:
        """Test filtering by blacklist with subdomain."""
        config = FilterConfig(blacklist=["spam.com"])
        engine = FilterEngine(config)
        leads = [
            Lead(store_name="Spam Sub", website="https://shop.spam.com", shopify_confidence=0.9),
        ]
        accepted, rejected = engine.apply_filters(leads)
        assert len(rejected) == 1

    def test_filter_whitelist(self) -> None:
        """Test filtering by whitelist."""
        config = FilterConfig(whitelist=["trusted.com", "good.com"])
        engine = FilterEngine(config)
        leads = [
            Lead(store_name="Trusted", website="https://trusted.com", shopify_confidence=0.9),
            Lead(store_name="Good", website="https://good.com", shopify_confidence=0.9),
            Lead(store_name="Other", website="https://other.com", shopify_confidence=0.9),
        ]
        accepted, rejected = engine.apply_filters(leads)
        assert len(accepted) == 2
        assert len(rejected) == 1
        assert rejected[0].store_name == "Other"

    def test_filter_whitelist_only(self) -> None:
        """Test that whitelist only allows whitelisted domains."""
        config = FilterConfig(whitelist=["trusted.com"])
        engine = FilterEngine(config)
        leads = [
            Lead(store_name="Trusted", website="https://trusted.com", shopify_confidence=0.9),
            Lead(store_name="Other", website="https://other.com", shopify_confidence=0.9),
        ]
        accepted, rejected = engine.apply_filters(leads)
        assert len(accepted) == 1
        assert len(rejected) == 1

    def test_filter_combined(self) -> None:
        """Test applying multiple filters combined."""
        config = FilterConfig(
            countries=["US"],
            languages=["en"],
            niches=["fashion"],
            require_https=True,
            min_shopify_confidence=0.8,
        )
        engine = FilterEngine(config)
        leads = [
            Lead(
                store_name="Perfect",
                website="https://example.com",
                country="US",
                language="en",
                niche="fashion",
                shopify_confidence=0.95,
            ),
            Lead(
                store_name="Wrong Country",
                website="https://test.com",
                country="GB",
                language="en",
                niche="fashion",
                shopify_confidence=0.95,
            ),
            Lead(
                store_name="HTTP",
                website="http://http.com",
                country="US",
                language="en",
                niche="fashion",
                shopify_confidence=0.95,
            ),
            Lead(
                store_name="Low Confidence",
                website="https://low.com",
                country="US",
                language="en",
                niche="fashion",
                shopify_confidence=0.5,
            ),
        ]
        accepted, rejected = engine.apply_filters(leads)
        assert len(accepted) == 1
        assert accepted[0].store_name == "Perfect"
        assert len(rejected) == 3

    def test_get_filter_stats(self) -> None:
        """Test getting filter statistics."""
        stats = self.engine.get_filter_stats(total=100, accepted=60, rejected=40)
        assert stats["total"] == 100
        assert stats["accepted"] == 60
        assert stats["rejected"] == 40
        assert stats["acceptance_rate"] == 60.0

    def test_get_filter_stats_zero_total(self) -> None:
        """Test getting filter statistics with zero total."""
        stats = self.engine.get_filter_stats(total=0, accepted=0, rejected=0)
        assert stats["acceptance_rate"] == 0

    def test_extract_domain(self) -> None:
        """Test extracting domain from URL."""
        # urlparse netloc returns the domain without protocol
        assert self.engine._extract_domain("https://example.com") == "example.com"
        assert self.engine._extract_domain("https://www.example.com") == "www.example.com"
        assert self.engine._extract_domain("https://example.com:8080") == "example.com:8080"

    def test_extract_domain_invalid_url(self) -> None:
        """Test extracting domain from invalid URL."""
        assert self.engine._extract_domain("not-a-url") == "not-a-url"
