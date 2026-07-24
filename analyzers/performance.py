"""Performance Analyzer for LeadForge AI.

Analyzes performance-related issues using the Evidence Intelligence Engine.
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


class PerformanceAnalyzer(BaseAnalyzer):
    """Analyzes performance issues."""

    category = "performance"
    description = "Performance analysis"

    def __init__(self) -> None:
        """Initialize performance analyzer."""
        super().__init__()
        self.confidence_engine = ConfidenceEngine()
        self.evidence_collector = EvidenceCollector()

    async def analyze(self, db: Session, store: Store, page: NormalizedPage) -> list[Issue]:
        """Analyze performance of a page.

        Args:
            db: Database session.
            store: Store model.
            page: Normalized page model.

        Returns:
            List of performance issues found.
        """
        self.issues = []

        if not page.html:
            self.issues.append(self._unable_to_verify("HTML content", "Page HTML not available"))
            return self.issues

        soup = BeautifulSoup(page.html, "lxml")

        # Extract evidence using the evidence engine
        image_evidence = self.evidence_collector.collect_images(soup, page.url, self.__class__.__name__)

        self._check_large_images(soup, page, image_evidence)
        self._check_dom_size(soup, page)
        self._check_javascript(soup, page)
        self._check_css(soup, page)

        return self.issues

    def _check_large_images(self, soup: BeautifulSoup, page: NormalizedPage, image_evidence: EvidenceCollection) -> None:
        """Check for potentially large images."""
        images = soup.find_all("img")
        large_images = []

        for img in images:
            src = img.get("src", "")
            # Check for size indicators in URL
            if any(x in src.lower() for x in ["large", "original", "full", "2048", "4096", "master"]):
                large_images.append(src)

        if large_images:
            evidence = EvidenceCollection()
            for src in large_images[:3]:
                evidence.add_image_evidence(
                    description=f"Potentially large image: {src}",
                    src=src,
                    strength=EvidenceStrength.MODERATE,
                    page_url=page.url,
                    analyzer_source=self.__class__.__name__,
                )

            confidence = self.confidence_engine.calculate_confidence(
                category="performance",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="Potentially large images",
                description=f"Found {len(large_images)} potentially large images.",
                severity=Severity.MEDIUM,
                confidence=confidence,
                business_impact=40.0,
                recommendation="Optimize images and use responsive image techniques.",
                affected_url=page.url,
                evidence=f"Large images: {', '.join(large_images[:3])}",
                evidence_collection=evidence,
            ))

    def _check_dom_size(self, soup: BeautifulSoup, page: NormalizedPage) -> None:
        """Check DOM size."""
        all_elements = soup.find_all(True)
        dom_size = len(all_elements)

        if dom_size > 1500:
            evidence = EvidenceCollection()
            evidence.add_html_evidence(
                description=f"Page has {dom_size} DOM elements (recommended: < 1500)",
                selector="body",
                value=str(dom_size),
                strength=EvidenceStrength.MODERATE,
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="performance",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="Large DOM size",
                description=f"Page has {dom_size} DOM elements. Recommended: < 1500.",
                severity=Severity.MEDIUM,
                confidence=confidence,
                business_impact=45.0,
                recommendation="Reduce DOM size by removing unnecessary elements.",
                affected_url=page.url,
                evidence=f"DOM size: {dom_size} elements",
                evidence_collection=evidence,
            ))

    def _check_javascript(self, soup: BeautifulSoup, page: NormalizedPage) -> None:
        """Check for JavaScript-heavy pages."""
        scripts = soup.find_all("script")
        inline_scripts = [s for s in scripts if not s.get("src")]

        if len(scripts) > 20:
            evidence = EvidenceCollection()
            evidence.add_html_evidence(
                description=f"Page has {len(scripts)} script tags",
                selector="script",
                value=str(len(scripts)),
                strength=EvidenceStrength.MODERATE,
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="performance",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="JavaScript-heavy page",
                description=f"Page has {len(scripts)} script tags.",
                severity=Severity.LOW,
                confidence=confidence,
                business_impact=35.0,
                recommendation="Consider reducing JavaScript or deferring non-critical scripts.",
                affected_url=page.url,
                evidence=f"Script count: {len(scripts)}",
                evidence_collection=evidence,
            ))

    def _check_css(self, soup: BeautifulSoup, page: NormalizedPage) -> None:
        """Check for CSS issues."""
        styles = soup.find_all("style")
        style_attrs = soup.find_all(attrs={"style": True})

        inline_styles = len(style_attrs)

        if inline_styles > 50:
            evidence = EvidenceCollection()
            evidence.add_html_evidence(
                description=f"Page has {inline_styles} elements with inline styles",
                selector="[style]",
                value=str(inline_styles),
                strength=EvidenceStrength.MODERATE,
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="performance",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="Excessive inline styles",
                description=f"Page has {inline_styles} elements with inline styles.",
                severity=Severity.LOW,
                confidence=confidence,
                business_impact=25.0,
                recommendation="Move inline styles to external CSS files.",
                affected_url=page.url,
                evidence=f"Inline styles: {inline_styles}",
                evidence_collection=evidence,
            ))
