"""Evidence extractor for LeadForge AI.

Extracts evidence from NormalizedPage objects for use by analyzers.
"""

from __future__ import annotations

from typing import Any
from urllib.parse import urlparse

from bs4 import BeautifulSoup

from evidence.collector import EvidenceCollector
from evidence.models import EvidenceCollection, EvidenceStrength
from models.normalized_page import NormalizedPage


class EvidenceExtractor:
    """Extracts evidence from NormalizedPage objects.

    This class provides methods to extract all relevant evidence
    from a page for use by analyzers.
    """

    def __init__(self) -> None:
        """Initialize evidence extractor."""
        self.collector = EvidenceCollector()

    def extract_from_page(
        self,
        page: NormalizedPage,
        analyzer_source: str | None = None,
    ) -> EvidenceCollection:
        """Extract all evidence from a NormalizedPage.

        Args:
            page: NormalizedPage to extract evidence from.
            analyzer_source: Name of the analyzer requesting evidence.

        Returns:
            EvidenceCollection with all extracted evidence.
        """
        if not page.html:
            return EvidenceCollection(
                page_url=page.url,
                analyzer_source=analyzer_source,
            )

        soup = BeautifulSoup(page.html, "lxml")
        return self.collector.collect_all(
            soup=soup,
            page_url=page.url,
            analyzer_source=analyzer_source,
        )

    def extract_meta(
        self,
        page: NormalizedPage,
        analyzer_source: str | None = None,
    ) -> EvidenceCollection:
        """Extract meta evidence from a page.

        Args:
            page: NormalizedPage to extract evidence from.
            analyzer_source: Name of the analyzer requesting evidence.

        Returns:
            EvidenceCollection with meta evidence.
        """
        if not page.html:
            return EvidenceCollection(page_url=page.url, analyzer_source=analyzer_source)

        soup = BeautifulSoup(page.html, "lxml")
        return self.collector.collect_meta(soup, page.url, analyzer_source)

    def extract_headings(
        self,
        page: NormalizedPage,
        analyzer_source: str | None = None,
    ) -> EvidenceCollection:
        """Extract heading evidence from a page.

        Args:
            page: NormalizedPage to extract evidence from.
            analyzer_source: Name of the analyzer requesting evidence.

        Returns:
            EvidenceCollection with heading evidence.
        """
        if not page.html:
            return EvidenceCollection(page_url=page.url, analyzer_source=analyzer_source)

        soup = BeautifulSoup(page.html, "lxml")
        return self.collector.collect_headings(soup, page.url, analyzer_source)

    def extract_links(
        self,
        page: NormalizedPage,
        analyzer_source: str | None = None,
    ) -> EvidenceCollection:
        """Extract link evidence from a page.

        Args:
            page: NormalizedPage to extract evidence from.
            analyzer_source: Name of the analyzer requesting evidence.

        Returns:
            EvidenceCollection with link evidence.
        """
        if not page.html:
            return EvidenceCollection(page_url=page.url, analyzer_source=analyzer_source)

        soup = BeautifulSoup(page.html, "lxml")
        return self.collector.collect_links(soup, page.url, analyzer_source)

    def extract_images(
        self,
        page: NormalizedPage,
        analyzer_source: str | None = None,
    ) -> EvidenceCollection:
        """Extract image evidence from a page.

        Args:
            page: NormalizedPage to extract evidence from.
            analyzer_source: Name of the analyzer requesting evidence.

        Returns:
            EvidenceCollection with image evidence.
        """
        if not page.html:
            return EvidenceCollection(page_url=page.url, analyzer_source=analyzer_source)

        soup = BeautifulSoup(page.html, "lxml")
        return self.collector.collect_images(soup, page.url, analyzer_source)

    def extract_schema(
        self,
        page: NormalizedPage,
        analyzer_source: str | None = None,
    ) -> EvidenceCollection:
        """Extract schema evidence from a page.

        Args:
            page: NormalizedPage to extract evidence from.
            analyzer_source: Name of the analyzer requesting evidence.

        Returns:
            EvidenceCollection with schema evidence.
        """
        if not page.html:
            return EvidenceCollection(page_url=page.url, analyzer_source=analyzer_source)

        soup = BeautifulSoup(page.html, "lxml")
        return self.collector.collect_schema(soup, page.url, analyzer_source)

    def extract_navigation(
        self,
        page: NormalizedPage,
        analyzer_source: str | None = None,
    ) -> EvidenceCollection:
        """Extract navigation evidence from a page.

        Args:
            page: NormalizedPage to extract evidence from.
            analyzer_source: Name of the analyzer requesting evidence.

        Returns:
            EvidenceCollection with navigation evidence.
        """
        if not page.html:
            return EvidenceCollection(page_url=page.url, analyzer_source=analyzer_source)

        soup = BeautifulSoup(page.html, "lxml")
        return self.collector.collect_navigation(soup, page.url, analyzer_source)

    def extract_buttons(
        self,
        page: NormalizedPage,
        analyzer_source: str | None = None,
    ) -> EvidenceCollection:
        """Extract button evidence from a page.

        Args:
            page: NormalizedPage to extract evidence from.
            analyzer_source: Name of the analyzer requesting evidence.

        Returns:
            EvidenceCollection with button evidence.
        """
        if not page.html:
            return EvidenceCollection(page_url=page.url, analyzer_source=analyzer_source)

        soup = BeautifulSoup(page.html, "lxml")
        return self.collector.collect_buttons(soup, page.url, analyzer_source)

    def extract_forms(
        self,
        page: NormalizedPage,
        analyzer_source: str | None = None,
    ) -> EvidenceCollection:
        """Extract form evidence from a page.

        Args:
            page: NormalizedPage to extract evidence from.
            analyzer_source: Name of the analyzer requesting evidence.

        Returns:
            EvidenceCollection with form evidence.
        """
        if not page.html:
            return EvidenceCollection(page_url=page.url, analyzer_source=analyzer_source)

        soup = BeautifulSoup(page.html, "lxml")
        return self.collector.collect_forms(soup, page.url, analyzer_source)

    def extract_text_content(
        self,
        page: NormalizedPage,
        analyzer_source: str | None = None,
        max_length: int = 500,
    ) -> EvidenceCollection:
        """Extract text content evidence from a page.

        Args:
            page: NormalizedPage to extract evidence from.
            analyzer_source: Name of the analyzer requesting evidence.
            max_length: Maximum text length to collect.

        Returns:
            EvidenceCollection with text content evidence.
        """
        if not page.html:
            return EvidenceCollection(page_url=page.url, analyzer_source=analyzer_source)

        soup = BeautifulSoup(page.html, "lxml")
        return self.collector.collect_text_content(
            soup, page.url, analyzer_source, max_length
        )

    def extract_policies(
        self,
        page: NormalizedPage,
        analyzer_source: str | None = None,
    ) -> EvidenceCollection:
        """Extract policy link evidence from a page.

        Args:
            page: NormalizedPage to extract evidence from.
            analyzer_source: Name of the analyzer requesting evidence.

        Returns:
            EvidenceCollection with policy evidence.
        """
        if not page.html:
            return EvidenceCollection(page_url=page.url, analyzer_source=analyzer_source)

        soup = BeautifulSoup(page.html, "lxml")
        return self.collector.collect_policies(soup, page.url, analyzer_source)

    def extract_from_preparsed(
        self,
        page: NormalizedPage,
        analyzer_source: str | None = None,
    ) -> EvidenceCollection:
        """Extract evidence from pre-parsed NormalizedPage fields.

        Uses pre-parsed fields (h1_tags, images, etc.) when available
        for better performance.

        Args:
            page: NormalizedPage to extract evidence from.
            analyzer_source: Name of the analyzer requesting evidence.

        Returns:
            EvidenceCollection with extracted evidence.
        """
        collection = EvidenceCollection(
            page_url=page.url,
            analyzer_source=analyzer_source,
        )

        # Use pre-parsed headings if available
        if page.h1_tags:
            for h1 in page.h1_tags:
                collection.add_heading_evidence(
                    description="H1 heading found (pre-parsed)",
                    heading_tag="h1",
                    text=h1,
                    strength=EvidenceStrength.DEFINITIVE,
                    page_url=page.url,
                    analyzer_source=analyzer_source,
                )

        if page.h2_tags:
            for h2 in page.h2_tags:
                collection.add_heading_evidence(
                    description="H2 heading found (pre-parsed)",
                    heading_tag="h2",
                    text=h2,
                    strength=EvidenceStrength.DEFINITIVE,
                    page_url=page.url,
                    analyzer_source=analyzer_source,
                )

        if page.h3_tags:
            for h3 in page.h3_tags:
                collection.add_heading_evidence(
                    description="H3 heading found (pre-parsed)",
                    heading_tag="h3",
                    text=h3,
                    strength=EvidenceStrength.DEFINITIVE,
                    page_url=page.url,
                    analyzer_source=analyzer_source,
                )

        # Use pre-parsed images if available
        if page.images:
            for img in page.images:
                src = img.get("src", "") if isinstance(img, dict) else str(img)
                alt = img.get("alt", "") if isinstance(img, dict) else None
                collection.add_image_evidence(
                    description=f"Image found (pre-parsed): {src[:50] if src else '(no src)'}",
                    src=src,
                    alt_text=alt if alt else None,
                    strength=EvidenceStrength.DEFINITIVE,
                    page_url=page.url,
                    analyzer_source=analyzer_source,
                )

        return collection
