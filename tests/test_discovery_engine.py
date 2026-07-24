"""Tests for discovery engine."""

from __future__ import annotations

import pytest

from discovery.engine import DiscoveryEngine
from discovery.filters import FilterConfig
from discovery.models import Lead, LeadStatus, PriorityScore
from discovery.providers import CSVProvider, ManualProvider


class TestDiscoveryEngine:
    """Tests for DiscoveryEngine class."""

    def setup_method(self) -> None:
        """Set up test fixtures."""
        self.engine = DiscoveryEngine()

    def test_engine_initialization(self) -> None:
        """Test engine initialization."""
        engine = DiscoveryEngine()
        assert engine.detector is not None
        assert engine.scorer is not None
        assert engine.filter_engine is not None
        assert engine.deduplicator is not None
        assert len(engine.providers) == 0

    def test_register_provider(self) -> None:
        """Test registering a provider."""
        provider = ManualProvider()
        self.engine.register_provider(provider)
        assert "manual" in self.engine.providers
        assert self.engine.get_provider("manual") == provider

    def test_register_multiple_providers(self) -> None:
        """Test registering multiple providers."""
        provider1 = ManualProvider()
        provider2 = CSVProvider()
        self.engine.register_provider(provider1)
        self.engine.register_provider(provider2)
        assert len(self.engine.providers) == 2

    def test_get_provider_existing(self) -> None:
        """Test getting an existing provider."""
        provider = ManualProvider()
        self.engine.register_provider(provider)
        assert self.engine.get_provider("manual") == provider

    def test_get_provider_nonexistent(self) -> None:
        """Test getting a non-existent provider."""
        assert self.engine.get_provider("nonexistent") is None

    def test_get_all_providers(self) -> None:
        """Test getting all providers."""
        provider1 = ManualProvider()
        provider2 = CSVProvider()
        self.engine.register_provider(provider1)
        self.engine.register_provider(provider2)
        providers = self.engine.get_all_providers()
        assert len(providers) == 2

    def test_get_stats(self) -> None:
        """Test getting engine statistics."""
        stats = self.engine.get_stats()
        assert "registered_providers" in stats
        assert "provider_count" in stats
        assert "seen_domains" in stats
        assert stats["provider_count"] == 0
        assert stats["seen_domains"] == 0

    @pytest.mark.asyncio
    async def test_discover_provider_not_found(self) -> None:
        """Test discover with non-existent provider."""
        with pytest.raises(ValueError, match="Provider not found"):
            await self.engine.discover("nonexistent")

    @pytest.mark.asyncio
    async def test_discover_manual_provider(self) -> None:
        """Test discover with manual provider."""
        provider = ManualProvider()
        self.engine.register_provider(provider)

        # Use a Shopify URL that will be detected
        leads = await self.engine.discover(
            "manual",
            urls=["https://test-store.myshopify.com"],
        )

        assert len(leads) >= 1
        assert all(isinstance(lead, Lead) for lead in leads)
        assert all(lead.shopify_detected is not None for lead in leads)
        assert all(lead.priority_score is not None for lead in leads)

    @pytest.mark.asyncio
    async def test_discover_sorted_by_priority(self) -> None:
        """Test that discovered leads are sorted by priority score."""
        provider = ManualProvider()
        self.engine.register_provider(provider)

        leads = await self.engine.discover(
            "manual",
            urls=["https://test-store.myshopify.com", "https://another-store.myshopify.com"],
        )

        if len(leads) > 1:
            scores = [lead.priority_score.score if lead.priority_score else 0 for lead in leads]
            assert scores == sorted(scores, reverse=True)

    @pytest.mark.asyncio
    async def test_discover_without_filters(self) -> None:
        """Test discover without applying filters."""
        provider = ManualProvider()
        self.engine.register_provider(provider)

        leads = await self.engine.discover(
            "manual",
            apply_filters=False,
            urls=["https://test-store.myshopify.com"],
        )

        # Without filters, all leads should be returned
        assert len(leads) >= 1

    @pytest.mark.asyncio
    async def test_discover_without_scoring(self) -> None:
        """Test discover without scoring leads."""
        provider = ManualProvider()
        self.engine.register_provider(provider)

        leads = await self.engine.discover(
            "manual",
            score_leads=False,
            urls=["https://test-store.myshopify.com"],
        )

        # Without scoring, priority_score should be None
        assert all(lead.priority_score is None for lead in leads)

    @pytest.mark.asyncio
    async def test_discover_without_deduplication(self) -> None:
        """Test discover without deduplication."""
        provider = ManualProvider()
        self.engine.register_provider(provider)

        leads = await self.engine.discover(
            "manual",
            apply_deduplication=False,
            urls=["https://test-store.myshopify.com", "https://test-store.myshopify.com"],
        )

        # Without deduplication, duplicates may exist
        assert len(leads) == 2

    @pytest.mark.asyncio
    async def test_discover_with_deduplication(self) -> None:
        """Test discover with deduplication."""
        provider = ManualProvider()
        self.engine.register_provider(provider)

        leads = await self.engine.discover(
            "manual",
            apply_deduplication=True,
            urls=["https://test-store.myshopify.com", "https://test-store.myshopify.com"],
        )

        # With deduplication, only one lead should remain
        assert len(leads) == 1

    @pytest.mark.asyncio
    async def test_discover_with_filter_config(self) -> None:
        """Test discover with custom filter config."""
        provider = ManualProvider()
        self.engine.register_provider(provider)

        filter_config = FilterConfig(min_shopify_confidence=0.0)
        engine = DiscoveryEngine(filter_config=filter_config)
        engine.register_provider(provider)

        leads = await engine.discover("manual", urls=["https://test-store.myshopify.com"])

        # With min_confidence=0.0, all leads should pass
        assert len(leads) >= 1

    @pytest.mark.asyncio
    async def test_discover_all_providers(self) -> None:
        """Test discover with all providers."""
        provider = ManualProvider()
        engine = DiscoveryEngine()
        engine.register_provider(provider)

        leads = await engine.discover_all(urls=["https://test-store.myshopify.com"])

        assert len(leads) >= 1
        assert all(isinstance(lead, Lead) for lead in leads)

    @pytest.mark.asyncio
    async def test_discover_all_sorted_by_priority(self) -> None:
        """Test that discover_all sorts by priority."""
        provider = ManualProvider()
        engine = DiscoveryEngine()
        engine.register_provider(provider)

        leads = await engine.discover_all(
            urls=["https://test-store.myshopify.com", "https://another-store.myshopify.com"]
        )

        if len(leads) > 1:
            scores = [lead.priority_score.score if lead.priority_score else 0 for lead in leads]
            assert scores == sorted(scores, reverse=True)

    @pytest.mark.asyncio
    async def test_discover_all_deduplicates(self) -> None:
        """Test that discover_all deduplicates across providers."""
        provider = ManualProvider()
        engine = DiscoveryEngine()
        engine.register_provider(provider)

        leads = await engine.discover_all(
            urls=["https://test-store.myshopify.com", "https://test-store.myshopify.com"],
        )

        # Should deduplicate
        assert len(leads) == 1

    @pytest.mark.asyncio
    async def test_discover_sets_shopify_detection(self) -> None:
        """Test that discover sets Shopify detection."""
        provider = ManualProvider()
        self.engine.register_provider(provider)

        leads = await self.engine.discover(
            "manual",
            urls=["https://test-store.myshopify.com"],
        )

        assert all(hasattr(lead, "shopify_detected") for lead in leads)
        assert all(hasattr(lead, "shopify_confidence") for lead in leads)
        assert all(hasattr(lead, "detection_evidence") for lead in leads)

    @pytest.mark.asyncio
    async def test_discover_sets_priority_score(self) -> None:
        """Test that discover sets priority score."""
        provider = ManualProvider()
        self.engine.register_provider(provider)

        leads = await self.engine.discover(
            "manual",
            urls=["https://test-store.myshopify.com"],
        )

        assert all(lead.priority_score is not None for lead in leads)
        assert all(isinstance(lead.priority_score, PriorityScore) for lead in leads)

    @pytest.mark.asyncio
    async def test_discover_sets_status(self) -> None:
        """Test that discover sets lead status."""
        provider = ManualProvider()
        self.engine.register_provider(provider)

        leads = await self.engine.discover(
            "manual",
            urls=["https://test-store.myshopify.com"],
        )

        assert all(lead.status == LeadStatus.NEW for lead in leads)

    @pytest.mark.asyncio
    async def test_discover_with_custom_detector(self) -> None:
        """Test discover with custom detector."""
        from discovery.shopify_detector import ShopifyDetector

        custom_detector = ShopifyDetector()
        provider = ManualProvider()
        engine = DiscoveryEngine(detector=custom_detector)
        engine.register_provider(provider)

        leads = await engine.discover("manual", urls=["https://test-store.myshopify.com"])
        assert len(leads) >= 1

    @pytest.mark.asyncio
    async def test_discover_with_custom_scorer(self) -> None:
        """Test discover with custom scorer."""
        from discovery.lead_scorer import LeadScorer

        custom_scorer = LeadScorer()
        provider = ManualProvider()
        engine = DiscoveryEngine(scorer=custom_scorer)
        engine.register_provider(provider)

        leads = await engine.discover("manual", urls=["https://test-store.myshopify.com"])
        assert len(leads) >= 1

    @pytest.mark.asyncio
    async def test_discover_empty_urls(self) -> None:
        """Test discover with empty URLs."""
        provider = ManualProvider()
        self.engine.register_provider(provider)

        leads = await self.engine.discover("manual", urls=[])
        assert len(leads) == 0

    @pytest.mark.asyncio
    async def test_discover_updates_stats(self) -> None:
        """Test that discover updates engine stats."""
        provider = ManualProvider()
        self.engine.register_provider(provider)

        await self.engine.discover("manual", urls=["https://test-store.myshopify.com"])

        stats = self.engine.get_stats()
        assert stats["provider_count"] == 1
        assert "manual" in stats["registered_providers"]
