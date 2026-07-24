"""CSV provider for discovery."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

from discovery.models import Lead
from discovery.providers.base import BaseDiscoveryProvider


class CSVProvider(BaseDiscoveryProvider):
    """Discovers leads from a CSV file."""

    name = "csv"
    description = "Discovers leads from CSV file"

    def __init__(self) -> None:
        """Initialize CSV provider."""
        pass

    async def discover(self, **kwargs: Any) -> list[Lead]:
        """Discover leads from a CSV file.

        Args:
            **kwargs: Must include 'file_path' parameter.

        Returns:
            List of discovered leads.
        """
        file_path = kwargs.get("file_path")
        if not file_path:
            raise ValueError("file_path is required for CSV provider")

        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"CSV file not found: {file_path}")

        leads: list[Lead] = []

        with open(path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)

            for row in reader:
                lead = self._parse_row(row)
                if lead:
                    leads.append(lead)

        return leads

    def _parse_row(self, row: dict[str, str]) -> Lead | None:
        """Parse a CSV row into a Lead.

        Args:
            row: CSV row as dictionary.

        Returns:
            Lead instance or None if invalid.
        """
        website = row.get("website") or row.get("url") or row.get("domain")
        if not website:
            return None

        # Ensure URL has protocol
        if not website.startswith(("http://", "https://")):
            website = f"https://{website}"

        return Lead(
            store_name=row.get("store_name", row.get("name", "")),
            website=website,
            country=row.get("country", "").upper() or None,
            language=row.get("language", "").lower() or None,
            niche=row.get("niche", "") or None,
            currency=row.get("currency", "").upper() or None,
            discovery_source="csv",
            raw_data=dict(row),
        )
