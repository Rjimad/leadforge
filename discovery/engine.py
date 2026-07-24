"""Discovery engine for LeadForge AI."""

from __future__ import annotations

import logging
from typing import Any

from discovery.base import BaseProvider
from discovery.deduplicator import Deduplicator
from discovery.filters import FilterEngine, FilterConfig
from discovery.lead_scorer import LeadScorer
from discovery.models import Lead
from discovery.shopify_detector import ShopifyDetector

logger = logging.getLogger(__name__)


class DiscoveryEngine:
    """Main discovery engine that orchestrates the discovery process."""

    def __init__(
        self,
        detector: ShopifyDetector | None = None,
        scorer: LeadScorer | None = None,
        filter_config: FilterConfig | None = None,
    ) -> None:
        """Initialize discovery engine.

        Args:
            detector: Shopify detector instance.
            scorer: Lead scorer instance.
            filter_config: Filter configuration.
        """
        self.detector = detector or ShopifyDetector()
        self.scorer = scorer or LeadScorer()
        self.filter_engine = FilterEngine(filter_config)
        self.deduplicator = Deduplicator()
        self.providers: dict[str, BaseProvider] = {}

    def register_provider(self, provider: BaseProvider) -> None:
        """Register a discovery provider.

        Args:
            provider: Provider instance to register.
        """
        self.providers[provider.name] = provider
        logger.info(f"Registered discovery provider: {provider.name}")

    def get_provider(self, name: str) -> BaseProvider | None:
        """Get a provider by name.

        Args:
            name: Provider name.

        Returns:
            Provider instance or None.
        """
        return self.providers.get(name)

    def get_all_providers(self) -> list[BaseProvider]:
        """Get all registered providers.

        Returns:
            List of provider instances.
        """
        return list(self.providers.values())

    async def discover(
        self,
        provider_name: str,
        apply_filters: bool = True,
        apply_deduplication: bool = True,
        score_leads: bool = True,
        **kwargs: Any,
    ) -> list[Lead]:
        """Run discovery using a specific provider.

        Args:
            provider_name: Name of the provider to use.
            apply_filters: Whether to apply filters.
            apply_deduplication: Whether to deduplicate leads.
            score_leads: Whether to score leads.
            **kwargs: Additional arguments for the provider.

        Returns:
            List of discovered leads.
        """
        provider = self.get_provider(provider_name)
        if not provider:
            raise ValueError(f"Provider not found: {provider_name}")

        logger.info(f"Starting discovery with provider: {provider_name}")

        # Discover raw leads
        raw_leads = await provider.discover(**kwargs)
        logger.info(f"Discovered {len(raw_leads)} raw leads from {provider_name}")

        # Deduplicate
        if apply_deduplication:
            raw_leads, duplicates = self.deduplicator.deduplicate(raw_leads)
            logger.info(f"Removed {len(duplicates)} duplicate leads")

        # Detect Shopify
        for lead in raw_leads:
            detection_result = await self.detector.detect(lead.website)
            lead.shopify_detected = detection_result.detected
            lead.shopify_confidence = detection_result.confidence
            lead.detection_evidence = detection_result.evidence

        # Apply filters
        if apply_filters:
            leads, rejected = self.filter_engine.apply_filters(raw_leads)
            logger.info(
                f"Filtered to {len(leads)} leads ({len(rejected)} rejected)"
            )
        else:
            leads = raw_leads

        # Score leads
        if score_leads:
            for lead in leads:
                lead.priority_score = self.scorer.score_lead(lead)

        # Sort by priority score
        leads.sort(key=lambda l: l.priority_score.score if l.priority_score else 0, reverse=True)

        logger.info(f"Discovery complete: {len(leads)} qualified leads")
        return leads

    async def discover_all(
        self,
        apply_filters: bool = True,
        apply_deduplication: bool = True,
        score_leads: bool = True,
        **kwargs: Any,
    ) -> list[Lead]:
        """Run discovery using all registered providers.

        Args:
            apply_filters: Whether to apply filters.
            apply_deduplication: Whether to deduplicate leads.
            score_leads: Whether to score leads.
            **kwargs: Additional arguments for providers.

        Returns:
            List of discovered leads.
        """
        all_leads: list[Lead] = []

        for provider in self.get_all_providers():
            try:
                leads = await self.discover(
                    provider_name=provider.name,
                    apply_filters=False,  # Apply filters once at the end
                    apply_deduplication=False,  # Deduplicate once at the end
                    score_leads=False,  # Score once at the end
                    **kwargs,
                )
                all_leads.extend(leads)
            except Exception as e:
                logger.error(f"Error running provider {provider.name}: {e}")

        # Apply deduplication
        if apply_deduplication:
            all_leads, duplicates = self.deduplicator.deduplicate(all_leads)
            logger.info(f"Removed {len(duplicates)} duplicate leads across all providers")

        # Detect Shopify for all leads
        for lead in all_leads:
            detection_result = await self.detector.detect(lead.website)
            lead.shopify_detected = detection_result.detected
            lead.shopify_confidence = detection_result.confidence
            lead.detection_evidence = detection_result.evidence

        # Apply filters
        if apply_filters:
            all_leads, rejected = self.filter_engine.apply_filters(all_leads)
            logger.info(
                f"Filtered to {len(all_leads)} leads ({len(rejected)} rejected)"
            )

        # Score leads
        if score_leads:
            for lead in all_leads:
                lead.priority_score = self.scorer.score_lead(lead)

        # Sort by priority score
        all_leads.sort(
            key=lambda l: l.priority_score.score if l.priority_score else 0,
            reverse=True,
        )

        logger.info(f"Discovery complete: {len(all_leads)} qualified leads from all providers")
        return all_leads

    def get_stats(self) -> dict[str, Any]:
        """Get discovery statistics.

        Returns:
            Statistics dictionary.
        """
        return {
            "registered_providers": list(self.providers.keys()),
            "provider_count": len(self.providers),
            "seen_domains": self.deduplicator.get_seen_count(),
        }
