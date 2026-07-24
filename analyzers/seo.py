"""SEO Analyzer for LeadForge AI.

Analyzes SEO elements on pages using the Evidence Intelligence Engine.
"""

from __future__ import annotations

from bs4 import BeautifulSoup

from analyzers.base import BaseAnalyzer, Issue, Severity
from database.models.store import Store
from evidence.collector import EvidenceCollector
from evidence.extractor import EvidenceExtractor
from evidence.models import EvidenceCollection, EvidenceStrength
from models.normalized_page import NormalizedPage
from scoring.confidence_engine import ConfidenceEngine
from sqlalchemy.orm import Session
from utils.logging_config import get_logger

logger = get_logger(__name__)


class SEOAnalyzer(BaseAnalyzer):
    """Analyzes SEO elements on pages."""

    category = "seo"
    description = "SEO element analysis"

    def __init__(self) -> None:
        """Initialize SEO analyzer."""
        super().__init__()
        self.confidence_engine = ConfidenceEngine()
        self.evidence_collector = EvidenceCollector()
        self.evidence_extractor = EvidenceExtractor()

    async def analyze(self, db: Session, store: Store, page: NormalizedPage) -> list[Issue]:
        """Analyze SEO elements on a page.

        Args:
            db: Database session.
            store: Store model.
            page: Normalized page model.

        Returns:
            List of SEO issues found.
        """
        self.issues = []

        if not page.html:
            self.issues.append(self._unable_to_verify("HTML content", "Page HTML not available"))
            return self.issues

        soup = BeautifulSoup(page.html, "lxml")

        # Extract evidence using the evidence engine
        meta_evidence = self.evidence_extractor.extract_meta(page, self.__class__.__name__)
        heading_evidence = self.evidence_extractor.extract_headings(page, self.__class__.__name__)
        schema_evidence = self.evidence_extractor.extract_schema(page, self.__class__.__name__)

        self._check_title(soup, page, meta_evidence)
        self._check_meta_description(soup, page, meta_evidence)
        self._check_h1(soup, page, heading_evidence)
        self._check_canonical(soup, page, meta_evidence)
        self._check_json_ld(soup, page, schema_evidence)
        self._check_open_graph(soup, page, meta_evidence)
        self._check_twitter_cards(soup, page, meta_evidence)
        self._check_alt_text(soup, page)
        self._check_heading_structure(soup, page, heading_evidence)

        return self.issues

    def _check_title(self, soup: BeautifulSoup, page: NormalizedPage, meta_evidence: EvidenceCollection) -> None:
        """Check page title."""
        title = soup.find("title")
        title_text = title.get_text(strip=True) if title else None

        if not title_text:
            evidence = EvidenceCollection()
            evidence.add_html_evidence(
                description="No <title> tag found in HTML",
                selector="title",
                value="",
                strength=EvidenceStrength.DEFINITIVE,
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="seo",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="Missing page title",
                description="Page does not have a title tag.",
                severity=Severity.CRITICAL,
                confidence=confidence,
                business_impact=90.0,
                recommendation="Add a descriptive title tag (50-60 characters).",
                affected_element="<title>",
                affected_url=page.url,
                evidence="No <title> tag found",
                evidence_collection=evidence,
            ))
        elif len(title_text) < 30:
            evidence = EvidenceCollection()
            evidence.add_html_evidence(
                description=f"Title is only {len(title_text)} characters",
                selector="title",
                value=title_text,
                strength=EvidenceStrength.DEFINITIVE,
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="seo",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="Title too short",
                description=f"Page title is only {len(title_text)} characters. Recommended: 50-60 characters.",
                severity=Severity.MEDIUM,
                confidence=confidence,
                business_impact=60.0,
                recommendation="Expand title to 50-60 characters with relevant keywords.",
                affected_element="<title>",
                affected_url=page.url,
                evidence=f"Title: '{title_text}' ({len(title_text)} chars)",
                evidence_collection=evidence,
            ))
        elif len(title_text) > 60:
            evidence = EvidenceCollection()
            evidence.add_html_evidence(
                description=f"Title is {len(title_text)} characters (recommended: 50-60)",
                selector="title",
                value=title_text,
                strength=EvidenceStrength.DEFINITIVE,
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="seo",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="Title too long",
                description=f"Page title is {len(title_text)} characters. Recommended: 50-60 characters.",
                severity=Severity.LOW,
                confidence=confidence,
                business_impact=40.0,
                recommendation="Shorten title to 50-60 characters.",
                affected_element="<title>",
                affected_url=page.url,
                evidence=f"Title: '{title_text}' ({len(title_text)} chars)",
                evidence_collection=evidence,
            ))

    def _check_meta_description(self, soup: BeautifulSoup, page: NormalizedPage, meta_evidence: EvidenceCollection) -> None:
        """Check meta description."""
        meta_desc = soup.find("meta", attrs={"name": "description"})
        desc_text = meta_desc.get("content", "").strip() if meta_desc else None

        if not desc_text:
            evidence = EvidenceCollection()
            evidence.add_meta_evidence(
                description="No meta description tag found",
                meta_name="description",
                value="",
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="seo",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="Missing meta description",
                description="Page does not have a meta description.",
                severity=Severity.HIGH,
                confidence=confidence,
                business_impact=70.0,
                recommendation="Add a compelling meta description (150-160 characters).",
                affected_element='<meta name="description">',
                affected_url=page.url,
                evidence="No meta description found",
                evidence_collection=evidence,
            ))
        elif len(desc_text) < 120:
            evidence = EvidenceCollection()
            evidence.add_meta_evidence(
                description=f"Meta description is only {len(desc_text)} characters",
                meta_name="description",
                value=desc_text,
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="seo",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="Meta description too short",
                description=f"Meta description is only {len(desc_text)} characters. Recommended: 150-160 characters.",
                severity=Severity.MEDIUM,
                confidence=confidence,
                business_impact=50.0,
                recommendation="Expand meta description to 150-160 characters.",
                affected_element='<meta name="description">',
                affected_url=page.url,
                evidence=f"Description: '{desc_text}' ({len(desc_text)} chars)",
                evidence_collection=evidence,
            ))

    def _check_h1(self, soup: BeautifulSoup, page: NormalizedPage, heading_evidence: EvidenceCollection) -> None:
        """Check H1 tag."""
        h1_tags = soup.find_all("h1")

        if not h1_tags:
            evidence = EvidenceCollection()
            evidence.add_html_evidence(
                description="No H1 tag found",
                selector="h1",
                value="",
                strength=EvidenceStrength.DEFINITIVE,
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="seo",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="Missing H1 tag",
                description="Page does not have an H1 tag.",
                severity=Severity.HIGH,
                confidence=confidence,
                business_impact=70.0,
                recommendation="Add a single H1 tag with the main keyword.",
                affected_element="<h1>",
                affected_url=page.url,
                evidence="No H1 tag found",
                evidence_collection=evidence,
            ))
        elif len(h1_tags) > 1:
            evidence = EvidenceCollection()
            for h1 in h1_tags:
                evidence.add_html_evidence(
                    description=f"Found H1: {h1.get_text(strip=True)}",
                    selector="h1",
                    value=h1.get_text(strip=True),
                    strength=EvidenceStrength.DEFINITIVE,
                    page_url=page.url,
                    analyzer_source=self.__class__.__name__,
                )

            confidence = self.confidence_engine.calculate_confidence(
                category="seo",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="Multiple H1 tags",
                description=f"Page has {len(h1_tags)} H1 tags. Recommended: 1 H1 tag per page.",
                severity=Severity.MEDIUM,
                confidence=confidence,
                business_impact=50.0,
                recommendation="Use only one H1 tag per page.",
                affected_element="<h1>",
                affected_url=page.url,
                evidence=f"Found {len(h1_tags)} H1 tags",
                evidence_collection=evidence,
            ))

    def _check_canonical(self, soup: BeautifulSoup, page: NormalizedPage, meta_evidence: EvidenceCollection) -> None:
        """Check canonical URL."""
        canonical = soup.find("link", rel="canonical")
        canonical_url = canonical.get("href", "").strip() if canonical else None

        if not canonical_url:
            evidence = EvidenceCollection()
            evidence.add_html_evidence(
                description="No canonical URL found",
                selector='link[rel="canonical"]',
                value="",
                strength=EvidenceStrength.DEFINITIVE,
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="seo",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="Missing canonical URL",
                description="Page does not have a canonical URL.",
                severity=Severity.MEDIUM,
                confidence=confidence,
                business_impact=60.0,
                recommendation="Add a canonical URL to prevent duplicate content issues.",
                affected_element='<link rel="canonical">',
                affected_url=page.url,
                evidence="No canonical URL found",
                evidence_collection=evidence,
            ))

    def _check_json_ld(self, soup: BeautifulSoup, page: NormalizedPage, schema_evidence: EvidenceCollection) -> None:
        """Check JSON-LD structured data."""
        has_json_ld = bool(soup.find("script", type="application/ld+json"))

        if not has_json_ld:
            evidence = EvidenceCollection()
            evidence.add_html_evidence(
                description="No JSON-LD structured data found",
                selector='script[type="application/ld+json"]',
                value="",
                strength=EvidenceStrength.DEFINITIVE,
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="seo",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="Missing structured data",
                description="Page does not have JSON-LD structured data.",
                severity=Severity.MEDIUM,
                confidence=confidence,
                business_impact=50.0,
                recommendation="Add JSON-LD structured data for better search visibility.",
                affected_element="<script type='application/ld+json'>",
                affected_url=page.url,
                evidence="No JSON-LD found",
                evidence_collection=evidence,
            ))

    def _check_open_graph(self, soup: BeautifulSoup, page: NormalizedPage, meta_evidence: EvidenceCollection) -> None:
        """Check Open Graph tags."""
        og_title = soup.find("meta", property="og:title")
        og_desc = soup.find("meta", property="og:description")
        og_image = soup.find("meta", property="og:image")

        missing = []
        if not og_title:
            missing.append("og:title")
        if not og_desc:
            missing.append("og:description")
        if not og_image:
            missing.append("og:image")

        if missing:
            evidence = EvidenceCollection()
            for tag in missing:
                evidence.add_meta_evidence(
                    description=f"Missing Open Graph tag: {tag}",
                    meta_name=tag.replace("og:", ""),
                    value="",
                    page_url=page.url,
                    analyzer_source=self.__class__.__name__,
                )

            confidence = self.confidence_engine.calculate_confidence(
                category="seo",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="Missing Open Graph tags",
                description=f"Page is missing Open Graph tags: {', '.join(missing)}",
                severity=Severity.LOW,
                confidence=confidence,
                business_impact=40.0,
                recommendation="Add Open Graph tags for better social sharing.",
                affected_element="<meta property='og:*'>",
                affected_url=page.url,
                evidence=f"Missing: {', '.join(missing)}",
                evidence_collection=evidence,
            ))

    def _check_twitter_cards(self, soup: BeautifulSoup, page: NormalizedPage, meta_evidence: EvidenceCollection) -> None:
        """Check Twitter Card tags."""
        twitter_card = soup.find("meta", attrs={"name": "twitter:card"})

        if not twitter_card:
            evidence = EvidenceCollection()
            evidence.add_meta_evidence(
                description="No Twitter Card tags found",
                meta_name="twitter:card",
                value="",
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="seo",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="Missing Twitter Card tags",
                description="Page does not have Twitter Card tags.",
                severity=Severity.LOW,
                confidence=confidence,
                business_impact=30.0,
                recommendation="Add Twitter Card tags for better Twitter sharing.",
                affected_element="<meta name='twitter:*'>",
                affected_url=page.url,
                evidence="No Twitter Card tags found",
                evidence_collection=evidence,
            ))

    def _check_alt_text(self, soup: BeautifulSoup, page: NormalizedPage) -> None:
        """Check image alt text."""
        images = soup.find_all("img")
        missing_alt = [img for img in images if not img.get("alt", "").strip()]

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
                category="seo",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="Images missing alt text",
                description=f"{len(missing_alt)} of {len(images)} images are missing alt text.",
                severity=Severity.MEDIUM,
                confidence=confidence,
                business_impact=50.0,
                recommendation="Add descriptive alt text to all images.",
                affected_element="<img>",
                affected_url=page.url,
                evidence=f"{len(missing_alt)}/{len(images)} images missing alt text",
                evidence_collection=evidence,
            ))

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
                category="seo",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="No heading structure",
                description="Page does not have any heading tags.",
                severity=Severity.HIGH,
                confidence=confidence,
                business_impact=70.0,
                recommendation="Add proper heading structure (H1-H6) for better SEO.",
                affected_element="<h1>, <h2>, <h3>...",
                affected_url=page.url,
                evidence="No heading tags found",
                evidence_collection=evidence,
            ))
