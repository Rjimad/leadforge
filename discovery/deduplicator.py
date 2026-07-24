"""Deduplication engine for discovery leads."""

from __future__ import annotations

from typing import Any

from discovery.models import Lead


class Deduplicator:
    """Removes duplicate leads based on normalized domains."""

    def __init__(self) -> None:
        """Initialize deduplicator."""
        self._seen_domains: set[str] = set()

    def normalize_domain(self, url: str) -> str:
        """Normalize a URL to a canonical domain.

        Args:
            url: URL to normalize.

        Returns:
            Normalized domain string.
        """
        # Remove protocol
        if "://" in url:
            url = url.split("://", 1)[1]

        # Remove path, query, fragment
        if "/" in url:
            url = url.split("/", 1)[0]

        # Remove query parameters
        if "?" in url:
            url = url.split("?", 1)[0]

        # Remove fragments
        if "#" in url:
            url = url.split("#", 1)[0]

        # Remove www.
        if url.startswith("www."):
            url = url[4:]

        # Lowercase
        url = url.lower()

        # Remove trailing dot
        url = url.rstrip(".")

        return url

    def is_duplicate(self, lead: Lead) -> bool:
        """Check if a lead is a duplicate.

        Args:
            lead: Lead to check.

        Returns:
            True if duplicate, False otherwise.
        """
        domain = self.normalize_domain(lead.website)
        return domain in self._seen_domains

    def add_lead(self, lead: Lead) -> None:
        """Add a lead to the seen set.

        Args:
            lead: Lead to add.
        """
        domain = self.normalize_domain(lead.website)
        self._seen_domains.add(domain)

    def deduplicate(self, leads: list[Lead]) -> tuple[list[Lead], list[Lead]]:
        """Remove duplicates from a list of leads.

        Args:
            leads: List of leads to deduplicate.

        Returns:
            Tuple of (unique_leads, duplicate_leads).
        """
        unique: list[Lead] = []
        duplicates: list[Lead] = []

        for lead in leads:
            if self.is_duplicate(lead):
                duplicates.append(lead)
            else:
                self.add_lead(lead)
                unique.append(lead)

        return unique, duplicates

    def reset(self) -> None:
        """Reset the deduplicator state."""
        self._seen_domains.clear()

    def get_seen_count(self) -> int:
        """Get count of seen domains.

        Returns:
            Number of seen domains.
        """
        return len(self._seen_domains)
