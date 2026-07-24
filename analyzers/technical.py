"""Technical Analyzer for LeadForge AI.

Analyzes technical SEO and website health using the Evidence Intelligence Engine.
"""

from __future__ import annotations

from bs4 import BeautifulSoup

from analyzers.base import BaseAnalyzer, Issue, Severity
from database.models.store import Store
from evidence.models import EvidenceCollection, EvidenceStrength
from models.normalized_page import NormalizedPage
from scoring.confidence_engine import ConfidenceEngine
from sqlalchemy.orm import Session
from utils.logging_config import get_logger

logger = get_logger(__name__)


class TechnicalAnalyzer(BaseAnalyzer):
    """Analyzes technical aspects of pages."""

    category = "technical"
    description = "Technical SEO and website health analysis"

    def __init__(self) -> None:
        """Initialize technical analyzer."""
        super().__init__()
        self.confidence_engine = ConfidenceEngine()

    async def analyze(self, db: Session, store: Store, page: NormalizedPage) -> list[Issue]:
        """Analyze technical aspects of a page.

        Args:
            db: Database session.
            store: Store model.
            page: Normalized page model.

        Returns:
            List of technical issues found.
        """
        self.issues = []

        if not page.html:
            self.issues.append(self._unable_to_verify("HTML content", "Page HTML not available"))
            return self.issues

        soup = BeautifulSoup(page.html, "lxml")

        self._check_https(page)
        self._check_status_code(page)
        self._check_robots_meta(soup, page)
        self._check_lazy_loading(soup, page)
        self._check_image_sizes(soup, page)

        return self.issues

    def _check_https(self, page: NormalizedPage) -> None:
        """Check if page uses HTTPS."""
        if page.url and not page.url.startswith("https://"):
            evidence = EvidenceCollection()
            evidence.add_html_evidence(
                description=f"Page URL uses HTTP instead of HTTPS: {page.url}",
                selector="url",
                value=page.url,
                strength=EvidenceStrength.DEFINITIVE,
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="technical",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="Page not using HTTPS",
                description="Page is served over HTTP instead of HTTPS.",
                severity=Severity.CRITICAL,
                confidence=confidence,
                business_impact=95.0,
                recommendation="Enable HTTPS on the entire site.",
                affected_url=page.url,
                evidence=f"URL: {page.url}",
                evidence_collection=evidence,
            ))

    def _check_status_code(self, page: NormalizedPage) -> None:
        """Check HTTP status code."""
        if page.status_code and page.status_code >= 400:
            evidence = EvidenceCollection()
            evidence.add_html_evidence(
                description=f"Page returned HTTP error status: {page.status_code}",
                selector="status_code",
                value=str(page.status_code),
                strength=EvidenceStrength.DEFINITIVE,
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="technical",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title=f"HTTP error {page.status_code}",
                description=f"Page returned HTTP status code {page.status_code}.",
                severity=Severity.CRITICAL,
                confidence=confidence,
                business_impact=90.0,
                recommendation="Fix the server error or restore the page.",
                affected_url=page.url,
                evidence=f"Status code: {page.status_code}",
                evidence_collection=evidence,
            ))
        elif page.status_code and page.status_code >= 300:
            evidence = EvidenceCollection()
            evidence.add_html_evidence(
                description=f"Page returns redirect status: {page.status_code}",
                selector="status_code",
                value=str(page.status_code),
                strength=EvidenceStrength.DEFINITIVE,
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="technical",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title=f"HTTP redirect {page.status_code}",
                description=f"Page returns redirect status code {page.status_code}.",
                severity=Severity.LOW,
                confidence=confidence,
                business_impact=30.0,
                recommendation="Ensure redirects are necessary and properly configured.",
                affected_url=page.url,
                evidence=f"Status code: {page.status_code}",
                evidence_collection=evidence,
            ))

    def _check_robots_meta(self, soup: BeautifulSoup, page: NormalizedPage) -> None:
        """Check robots meta tag."""
        robots = soup.find("meta", attrs={"name": "robots"})
        if robots:
            content = robots.get("content", "").lower()
            if "noindex" in content:
                evidence = EvidenceCollection()
                evidence.add_meta_evidence(
                    description="Page has noindex directive",
                    meta_name="robots",
                    value=content,
                    page_url=page.url,
                    analyzer_source=self.__class__.__name__,
                )

                confidence = self.confidence_engine.calculate_confidence(
                    category="technical",
                    evidence_collection=evidence,
                    has_html=bool(page.html),
                )

                self.issues.append(self._create_issue(
                    title="Page set to noindex",
                    description="Page has noindex directive in robots meta tag.",
                    severity=Severity.HIGH,
                    confidence=confidence,
                    business_impact=80.0,
                    recommendation="Remove noindex if page should be indexed.",
                    affected_element='<meta name="robots">',
                    affected_url=page.url,
                    evidence=f"Robots content: {content}",
                    evidence_collection=evidence,
                ))
            if "nofollow" in content:
                evidence = EvidenceCollection()
                evidence.add_meta_evidence(
                    description="Page has nofollow directive",
                    meta_name="robots",
                    value=content,
                    page_url=page.url,
                    analyzer_source=self.__class__.__name__,
                )

                confidence = self.confidence_engine.calculate_confidence(
                    category="technical",
                    evidence_collection=evidence,
                    has_html=bool(page.html),
                )

                self.issues.append(self._create_issue(
                    title="Page set to nofollow",
                    description="Page has nofollow directive in robots meta tag.",
                    severity=Severity.MEDIUM,
                    confidence=confidence,
                    business_impact=50.0,
                    recommendation="Remove nofollow if links should be followed.",
                    affected_element='<meta name="robots">',
                    affected_url=page.url,
                    evidence=f"Robots content: {content}",
                    evidence_collection=evidence,
                ))

    def _check_lazy_loading(self, soup: BeautifulSoup, page: NormalizedPage) -> None:
        """Check for lazy loading on images."""
        images = soup.find_all("img")
        if not images:
            return

        lazy_images = [img for img in images if img.get("loading") == "lazy"]
        lazy_ratio = len(lazy_images) / len(images) if images else 0

        if lazy_ratio < 0.5 and len(images) > 5:
            evidence = EvidenceCollection()
            evidence.add_html_evidence(
                description=f"Only {lazy_ratio:.0%} of images use lazy loading",
                selector="img[loading]",
                value=f"{len(lazy_images)}/{len(images)}",
                strength=EvidenceStrength.MODERATE,
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="technical",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="Insufficient lazy loading",
                description=f"Only {lazy_ratio:.0%} of images use lazy loading.",
                severity=Severity.LOW,
                confidence=confidence,
                business_impact=30.0,
                recommendation="Add loading='lazy' to below-the-fold images.",
                affected_element="<img>",
                affected_url=page.url,
                evidence=f"{len(lazy_images)}/{len(images)} images lazy loaded",
                evidence_collection=evidence,
            ))

    def _check_image_sizes(self, soup: BeautifulSoup, page: NormalizedPage) -> None:
        """Check for potentially large images."""
        images = soup.find_all("img")
        large_images = []

        for img in images:
            src = img.get("src", "")
            # Check for common large image indicators
            if any(x in src.lower() for x in ["large", "original", "full", "2048", "4096"]):
                large_images.append(src)

        if large_images:
            evidence = EvidenceCollection()
            for src in large_images[:3]:
                evidence.add_html_evidence(
                    description=f"Potentially large image: {src}",
                    selector="img",
                    value=src,
                    strength=EvidenceStrength.MODERATE,
                    page_url=page.url,
                    analyzer_source=self.__class__.__name__,
                )

            confidence = self.confidence_engine.calculate_confidence(
                category="technical",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="Potentially large images",
                description=f"Found {len(large_images)} potentially large images.",
                severity=Severity.MEDIUM,
                confidence=confidence,
                business_impact=40.0,
                recommendation="Optimize images and use responsive images.",
                affected_element="<img>",
                affected_url=page.url,
                evidence=f"Large images: {', '.join(large_images[:3])}",
                evidence_collection=evidence,
            ))
