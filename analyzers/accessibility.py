"""Accessibility Analyzer for LeadForge AI.

Analyzes accessibility compliance using the Evidence Intelligence Engine.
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


class AccessibilityAnalyzer(BaseAnalyzer):
    """Analyzes accessibility."""

    category = "accessibility"
    description = "Accessibility analysis"

    def __init__(self) -> None:
        """Initialize accessibility analyzer."""
        super().__init__()
        self.confidence_engine = ConfidenceEngine()
        self.evidence_collector = EvidenceCollector()

    async def analyze(self, db: Session, store: Store, page: NormalizedPage) -> list[Issue]:
        """Analyze accessibility of a page.

        Args:
            db: Database session.
            store: Store model.
            page: Normalized page model.

        Returns:
            List of accessibility issues found.
        """
        self.issues = []

        if not page.html:
            self.issues.append(self._unable_to_verify("HTML content", "Page HTML not available"))
            return self.issues

        soup = BeautifulSoup(page.html, "lxml")

        # Extract evidence using the evidence engine
        heading_evidence = self.evidence_collector.collect_headings(soup, page.url, self.__class__.__name__)
        image_evidence = self.evidence_collector.collect_images(soup, page.url, self.__class__.__name__)
        button_evidence = self.evidence_collector.collect_buttons(soup, page.url, self.__class__.__name__)
        form_evidence = self.evidence_collector.collect_forms(soup, page.url, self.__class__.__name__)

        self._check_heading_structure(soup, page, heading_evidence)
        self._check_alt_text(soup, page, image_evidence)
        self._check_aria_labels(soup, page, button_evidence)
        self._check_form_labels(soup, page, form_evidence)
        self._check_semantic_html(soup, page)

        return self.issues

    def _check_heading_structure(self, soup: BeautifulSoup, page: NormalizedPage, heading_evidence: EvidenceCollection) -> None:
        """Check heading structure."""
        headings = soup.find_all(["h1", "h2", "h3", "h4", "h5", "h6"])

        if not headings:
            evidence = EvidenceCollection()
            evidence.add_html_evidence(
                description="No heading tags found",
                selector="h1, h2, h3, h4, h5, h6",
                value="",
                strength=EvidenceStrength.DEFINITIVE,
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="accessibility",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="No heading structure",
                description="Page does not have any heading tags.",
                severity=Severity.HIGH,
                confidence=confidence,
                business_impact=70.0,
                recommendation="Add proper heading structure for screen readers.",
                affected_url=page.url,
                evidence="No heading tags found",
                evidence_collection=evidence,
            ))
            return

        # Check for skipped heading levels
        levels = [int(h.name[1]) for h in headings]
        for i in range(1, len(levels)):
            if levels[i] - levels[i - 1] > 1:
                evidence = EvidenceCollection()
                evidence.add_heading_evidence(
                    description=f"Heading level jumps from H{levels[i-1]} to H{levels[i]}",
                    heading_tag=f"h{levels[i]}",
                    text=f"Jump from H{levels[i-1]} to H{levels[i]}",
                    strength=EvidenceStrength.DEFINITIVE,
                    page_url=page.url,
                    analyzer_source=self.__class__.__name__,
                )

                confidence = self.confidence_engine.calculate_confidence(
                    category="accessibility",
                    evidence_collection=evidence,
                    has_html=bool(page.html),
                )

                self.issues.append(self._create_issue(
                    title="Skipped heading level",
                    description=f"Heading level jumps from H{levels[i-1]} to H{levels[i]}.",
                    severity=Severity.MEDIUM,
                    confidence=confidence,
                    business_impact=50.0,
                    recommendation="Use sequential heading levels (H1-H6).",
                    affected_url=page.url,
                    evidence=f"H{levels[i-1]} -> H{levels[i]}",
                    evidence_collection=evidence,
                ))
                break

    def _check_alt_text(self, soup: BeautifulSoup, page: NormalizedPage, image_evidence: EvidenceCollection) -> None:
        """Check image alt text."""
        images = soup.find_all("img")
        missing_alt = [img for img in images if not img.get("alt")]

        if missing_alt:
            evidence = EvidenceCollection()
            for img in missing_alt:
                evidence.add_image_evidence(
                    description=f"Image missing alt text: {img.get('src', '')}",
                    src=img.get("src", ""),
                    alt_text=None,
                    strength=EvidenceStrength.DEFINITIVE,
                    page_url=page.url,
                    analyzer_source=self.__class__.__name__,
                )

            confidence = self.confidence_engine.calculate_confidence(
                category="accessibility",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="Images missing alt text",
                description=f"{len(missing_alt)} of {len(images)} images are missing alt text.",
                severity=Severity.HIGH,
                confidence=confidence,
                business_impact=70.0,
                recommendation="Add descriptive alt text to all images for screen readers.",
                affected_url=page.url,
                evidence=f"{len(missing_alt)}/{len(images)} images missing alt text",
                evidence_collection=evidence,
            ))

    def _check_aria_labels(self, soup: BeautifulSoup, page: NormalizedPage, button_evidence: EvidenceCollection) -> None:
        """Check for ARIA labels on interactive elements."""
        interactive_elements = soup.find_all(["button", "a", "input", "select", "textarea"])

        missing_aria = []
        for elem in interactive_elements:
            # Skip if has text content
            if elem.get_text(strip=True):
                continue
            # Skip if has aria-label
            if elem.get("aria-label"):
                continue
            # Skip if has title
            if elem.get("title"):
                continue
            missing_aria.append(elem.name)

        if missing_aria:
            evidence = EvidenceCollection()
            for elem_type in set(missing_aria):
                evidence.add_html_evidence(
                    description=f"Interactive element missing accessible name: <{elem_type}>",
                    selector=elem_type,
                    value=elem_type,
                    strength=EvidenceStrength.MODERATE,
                    page_url=page.url,
                    analyzer_source=self.__class__.__name__,
                )

            confidence = self.confidence_engine.calculate_confidence(
                category="accessibility",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="Interactive elements missing labels",
                description=f"{len(missing_aria)} interactive elements lack accessible names.",
                severity=Severity.MEDIUM,
                confidence=confidence,
                business_impact=50.0,
                recommendation="Add aria-label or visible text to all interactive elements.",
                affected_url=page.url,
                evidence=f"Missing labels on: {', '.join(set(missing_aria))}",
                evidence_collection=evidence,
            ))

    def _check_form_labels(self, soup: BeautifulSoup, page: NormalizedPage, form_evidence: EvidenceCollection) -> None:
        """Check form labels."""
        inputs = soup.find_all(["input", "select", "textarea"])

        unlabeled = []
        for inp in inputs:
            # Skip hidden inputs
            if inp.get("type") == "hidden":
                continue
            # Check for associated label
            input_id = inp.get("id")
            if input_id and soup.find("label", attrs={"for": input_id}):
                continue
            # Check for aria-label
            if inp.get("aria-label"):
                continue
            # Check for placeholder (not ideal but better than nothing)
            if inp.get("placeholder"):
                continue
            unlabeled.append(inp.get("name", inp.get("id", "unknown")))

        if unlabeled:
            evidence = EvidenceCollection()
            for name in unlabeled[:5]:
                evidence.add_form_evidence(
                    description=f"Form input missing label: {name}",
                    form_method=None,
                    page_url=page.url,
                    analyzer_source=self.__class__.__name__,
                )

            confidence = self.confidence_engine.calculate_confidence(
                category="accessibility",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="Form inputs missing labels",
                description=f"{len(unlabeled)} form inputs lack proper labels.",
                severity=Severity.HIGH,
                confidence=confidence,
                business_impact=65.0,
                recommendation="Add <label> elements or aria-labels to all form inputs.",
                affected_url=page.url,
                evidence=f"Unlabeled inputs: {', '.join(unlabeled[:5])}",
                evidence_collection=evidence,
            ))

    def _check_semantic_html(self, soup: BeautifulSoup, page: NormalizedPage) -> None:
        """Check for semantic HTML elements."""
        semantic_elements = ["header", "nav", "main", "article", "section", "aside", "footer"]
        found_semantic = sum(1 for tag in semantic_elements if soup.find(tag))

        if found_semantic < 3:
            evidence = EvidenceCollection()
            evidence.add_html_evidence(
                description=f"Only {found_semantic} semantic HTML elements found",
                selector="header, nav, main, article, section, aside, footer",
                value=str(found_semantic),
                strength=EvidenceStrength.MODERATE,
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="accessibility",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="Limited semantic HTML",
                description=f"Only {found_semantic} semantic HTML elements found.",
                severity=Severity.LOW,
                confidence=confidence,
                business_impact=30.0,
                recommendation="Use more semantic HTML5 elements for better accessibility.",
                affected_url=page.url,
                evidence=f"Found {found_semantic}/7 semantic elements",
                evidence_collection=evidence,
            ))
