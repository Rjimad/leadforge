"""Collection Analyzer for LeadForge AI.

Analyzes collection/category pages using the Evidence Intelligence Engine.
"""

from __future__ import annotations

from bs4 import BeautifulSoup

from analyzers.base import BaseAnalyzer, Issue, Severity
from database.models.store import Store
from evidence.collector import EvidenceCollector
from evidence.models import (
    EvidenceCollection,
    EvidenceStrength,
)
from models.normalized_page import NormalizedPage
from scoring.confidence_engine import ConfidenceEngine
from sqlalchemy.orm import Session
from utils.logging_config import get_logger

logger = get_logger(__name__)


class CollectionAnalyzer(BaseAnalyzer):
    """Analyzes collection pages."""

    category = "collection"
    description = "Collection page analysis"

    def __init__(self) -> None:
        """Initialize collection analyzer."""
        super().__init__()
        self.confidence_engine = ConfidenceEngine()
        self.evidence_collector = EvidenceCollector()

    async def analyze(self, db: Session, store: Store, page: NormalizedPage) -> list[Issue]:
        """Analyze a collection page.

        Args:
            db: Database session.
            store: Store model.
            page: Normalized page model.

        Returns:
            List of collection issues found.
        """
        self.issues = []

        if page.page_type and str(page.page_type) not in ("collection", "PageType.COLLECTION"):
            return self.issues

        if not page.html:
            self.issues.append(self._unable_to_verify("HTML content", "Page HTML not available"))
            return self.issues

        soup = BeautifulSoup(page.html, "lxml")

        # Extract evidence using the evidence engine
        link_evidence = self.evidence_collector.collect_links(soup, page.url, self.__class__.__name__)

        self._check_description(soup, page)
        self._check_filters(soup, page)
        self._check_sorting(soup, page)
        self._check_pagination(soup, page, link_evidence)
        self._check_product_count(soup, page, link_evidence)

        return self.issues

    def _check_description(self, soup: BeautifulSoup, page: NormalizedPage) -> None:
        """Check collection description."""
        desc_selectors = [
            ".collection-description",
            ".collection__description",
            ".collection-hero__description",
        ]

        description = None
        for selector in desc_selectors:
            elem = soup.select_one(selector)
            if elem:
                description = elem.get_text(strip=True)
                break

        if not description:
            evidence = EvidenceCollection()
            evidence.add_html_evidence(
                description="No collection description found",
                selector=", ".join(desc_selectors),
                value="",
                strength=EvidenceStrength.DEFINITIVE,
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="collection",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="Missing collection description",
                description="Collection page does not have a description.",
                severity=Severity.MEDIUM,
                confidence=confidence,
                business_impact=60.0,
                recommendation="Add a descriptive collection description with relevant keywords.",
                affected_url=page.url,
                evidence="No collection description found",
                evidence_collection=evidence,
            ))

    def _check_filters(self, soup: BeautifulSoup, page: NormalizedPage) -> None:
        """Check for filtering options."""
        filter_selectors = [
            ".filter",
            ".filters",
            "[data-filter]",
            ".sidebar-filter",
        ]

        has_filters = any(soup.select_one(sel) for sel in filter_selectors)

        if not has_filters:
            evidence = EvidenceCollection()
            evidence.add_html_evidence(
                description="No filtering options found",
                selector=", ".join(filter_selectors),
                value="",
                strength=EvidenceStrength.MODERATE,
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="collection",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="No filtering options",
                description="Collection page does not have filtering options.",
                severity=Severity.LOW,
                confidence=confidence,
                business_impact=40.0,
                recommendation="Add filtering options (price, size, color, etc.) to improve UX.",
                affected_url=page.url,
                evidence="No filter controls found",
                evidence_collection=evidence,
            ))

    def _check_sorting(self, soup: BeautifulSoup, page: NormalizedPage) -> None:
        """Check for sorting options."""
        sort_selectors = [
            "select[name*='sort']",
            ".sort-by",
            "[data-sort]",
        ]

        has_sorting = any(soup.select_one(sel) for sel in sort_selectors)

        if not has_sorting:
            evidence = EvidenceCollection()
            evidence.add_html_evidence(
                description="No sorting options found",
                selector=", ".join(sort_selectors),
                value="",
                strength=EvidenceStrength.MODERATE,
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="collection",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="No sorting options",
                description="Collection page does not have sorting options.",
                severity=Severity.LOW,
                confidence=confidence,
                business_impact=30.0,
                recommendation="Add sorting options (price, popularity, newest, etc.).",
                affected_url=page.url,
                evidence="No sort controls found",
                evidence_collection=evidence,
            ))

    def _check_pagination(self, soup: BeautifulSoup, page: NormalizedPage, link_evidence: EvidenceCollection) -> None:
        """Check for pagination."""
        pagination_selectors = [
            ".pagination",
            ".pagination__nav",
            "[data-pagination]",
            ".page-number",
        ]

        has_pagination = any(soup.select_one(sel) for sel in pagination_selectors)

        if not has_pagination:
            # Check if there are many products (inferred from links)
            product_links = soup.find_all("a", href=lambda x: x and "/products/" in x)
            if len(product_links) > 20:
                evidence = EvidenceCollection()
                evidence.add_link_evidence(
                    description=f"Found {len(product_links)} product links without pagination",
                    href="",
                    link_text=f"{len(product_links)} products",
                    strength=EvidenceStrength.MODERATE,
                    page_url=page.url,
                    analyzer_source=self.__class__.__name__,
                )

                confidence = self.confidence_engine.calculate_confidence(
                    category="collection",
                    evidence_collection=evidence,
                    has_html=bool(page.html),
                )

                self.issues.append(self._create_issue(
                    title="No pagination detected",
                    description="Collection has many products but no pagination.",
                    severity=Severity.MEDIUM,
                    confidence=confidence,
                    business_impact=50.0,
                    recommendation="Add pagination to improve page load times and UX.",
                    affected_url=page.url,
                    evidence=f"Found {len(product_links)} product links without pagination",
                    evidence_collection=evidence,
                ))

    def _check_product_count(self, soup: BeautifulSoup, page: NormalizedPage, link_evidence: EvidenceCollection) -> None:
        """Check product count."""
        product_links = soup.find_all("a", href=lambda x: x and "/products/" in x)
        product_count = len(set(link.get("href") for link in product_links))

        if product_count < 4:
            evidence = EvidenceCollection()
            evidence.add_link_evidence(
                description=f"Collection has only {product_count} products",
                href="",
                link_text=f"{product_count} products",
                strength=EvidenceStrength.DEFINITIVE,
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="collection",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="Low product count",
                description=f"Collection has only {product_count} products.",
                severity=Severity.INFO,
                confidence=confidence,
                business_impact=20.0,
                recommendation="Consider adding more products or merging with similar collections.",
                affected_url=page.url,
                evidence=f"Product count: {product_count}",
                evidence_collection=evidence,
            ))
