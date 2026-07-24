"""Filtering engine for discovery leads."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any
from urllib.parse import urlparse

from discovery.models import Lead


@dataclass
class FilterConfig:
    """Configuration for lead filtering."""

    countries: list[str] | None = None
    languages: list[str] | None = None
    niches: list[str] | None = None
    require_https: bool = False
    min_shopify_confidence: float = 0.7
    require_reachable: bool = False
    blacklist: list[str] = field(default_factory=list)
    whitelist: list[str] | None = None


class FilterEngine:
    """Rule-based filtering engine for discovery leads."""

    def __init__(self, config: FilterConfig | None = None) -> None:
        """Initialize filter engine.

        Args:
            config: Filter configuration.
        """
        self.config = config or FilterConfig()

    def apply_filters(self, leads: list[Lead]) -> tuple[list[Lead], list[Lead]]:
        """Apply filters to leads.

        Args:
            leads: List of leads to filter.

        Returns:
            Tuple of (accepted_leads, rejected_leads).
        """
        accepted: list[Lead] = []
        rejected: list[Lead] = []

        for lead in leads:
            if self._passes_all_filters(lead):
                accepted.append(lead)
            else:
                rejected.append(lead)

        return accepted, rejected

    def _passes_all_filters(self, lead: Lead) -> bool:
        """Check if lead passes all filters.

        Args:
            lead: Lead to check.

        Returns:
            True if passes all filters, False otherwise.
        """
        # Check blacklist
        if self._is_blacklisted(lead):
            return False

        # Check whitelist (if set, only allow whitelisted)
        if self.config.whitelist is not None:
            if not self._is_whitelisted(lead):
                return False

        # Check country
        if self.config.countries and lead.country:
            if lead.country not in self.config.countries:
                return False

        # Check language
        if self.config.languages and lead.language:
            if lead.language not in self.config.languages:
                return False

        # Check niche
        if self.config.niches and lead.niche:
            if lead.niche not in self.config.niches:
                return False

        # Check HTTPS requirement
        if self.config.require_https:
            if not lead.website.startswith("https://"):
                return False

        # Check Shopify confidence
        if lead.shopify_confidence < self.config.min_shopify_confidence:
            return False

        # Check reachability (placeholder - would need actual HTTP check)
        if self.config.require_reachable:
            # In a real implementation, this would make an HTTP request
            pass

        return True

    def _is_blacklisted(self, lead: Lead) -> bool:
        """Check if lead is blacklisted.

        Args:
            lead: Lead to check.

        Returns:
            True if blacklisted, False otherwise.
        """
        domain = self._extract_domain(lead.website)
        for blacklisted in self.config.blacklist:
            if blacklisted in domain or domain in blacklisted:
                return True
        return False

    def _is_whitelisted(self, lead: Lead) -> bool:
        """Check if lead is whitelisted.

        Args:
            lead: Lead to check.

        Returns:
            True if whitelisted, False otherwise.
        """
        if not self.config.whitelist:
            return True

        domain = self._extract_domain(lead.website)
        for whitelisted in self.config.whitelist:
            if whitelisted in domain or domain in whitelisted:
                return True
        return False

    def _extract_domain(self, url: str) -> str:
        """Extract domain from URL.

        Args:
            url: URL to extract domain from.

        Returns:
            Domain string.
        """
        try:
            parsed = urlparse(url)
            domain = parsed.netloc.lower()
            return domain if domain else url.lower()
        except Exception:
            return url.lower()

    def get_filter_stats(self, total: int, accepted: int, rejected: int) -> dict[str, Any]:
        """Get filtering statistics.

        Args:
            total: Total leads.
            accepted: Accepted leads.
            rejected: Rejected leads.

        Returns:
            Statistics dictionary.
        """
        return {
            "total": total,
            "accepted": accepted,
            "rejected": rejected,
            "acceptance_rate": (accepted / total * 100) if total > 0 else 0,
        }
