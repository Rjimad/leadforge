"""Product Analyzer for LeadForge AI.

Analyzes product pages for optimization opportunities using the Evidence Intelligence Engine.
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


class ProductAnalyzer(BaseAnalyzer):
    """Analyzes product pages."""

    category = "product"
    description = "Product page analysis"

    def __init__(self) -> None:
        """Initialize product analyzer."""
        super().__init__()
        self.confidence_engine = ConfidenceEngine()
        self.evidence_collector = EvidenceCollector()

    async def analyze(self, db: Session, store: Store, page: NormalizedPage) -> list[Issue]:
        """Analyze a product page.

        Args:
            db: Database session.
            store: Store model.
            page: Normalized page model.

        Returns:
            List of product issues found.
        """
        self.issues = []

        if page.page_type and str(page.page_type) not in ("product", "PageType.PRODUCT"):
            return self.issues

        if not page.html:
            self.issues.append(self._unable_to_verify("HTML content", "Page HTML not available"))
            return self.issues

        soup = BeautifulSoup(page.html, "lxml")

        # Extract evidence using the evidence engine
        image_evidence = self.evidence_collector.collect_images(soup, page.url, self.__class__.__name__)
        form_evidence = self.evidence_collector.collect_forms(soup, page.url, self.__class__.__name__)

        self._check_description(soup, page)
        self._check_images(soup, page, image_evidence)
        self._check_variants(soup, page)
        self._check_reviews(soup, page)
        self._check_trust_signals(soup, page)

        return self.issues

    def _check_description(self, soup: BeautifulSoup, page: NormalizedPage) -> None:
        """Check product description quality."""
        # Look for product description
        desc_selectors = [
            ".product-description",
            ".product__description",
            "[data-product-description]",
            ".product-single__description",
        ]

        description_text = ""
        for selector in desc_selectors:
            elem = soup.select_one(selector)
            if elem:
                description_text = elem.get_text(strip=True)
                break

        if not description_text:
            evidence = EvidenceCollection()
            evidence.add_html_evidence(
                description="No product description found",
                selector=", ".join(desc_selectors),
                value="",
                strength=EvidenceStrength.DEFINITIVE,
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="product",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="Missing product description",
                description="Product page does not have a visible description.",
                severity=Severity.HIGH,
                confidence=confidence,
                business_impact=75.0,
                recommendation="Add a detailed product description with features and benefits.",
                affected_url=page.url,
                evidence="No product description found",
                evidence_collection=evidence,
            ))
        elif len(description_text.split()) < 50:
            evidence = EvidenceCollection()
            evidence.add_text_evidence(
                description=f"Product description is only {len(description_text.split())} words",
                text_content=description_text[:200],
                strength=EvidenceStrength.DEFINITIVE,
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="product",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="Product description too short",
                description=f"Product description is only {len(description_text.split())} words.",
                severity=Severity.MEDIUM,
                confidence=confidence,
                business_impact=60.0,
                recommendation="Expand product description to at least 100 words.",
                affected_url=page.url,
                evidence=f"Description length: {len(description_text.split())} words",
                evidence_collection=evidence,
            ))

    def _check_images(self, soup: BeautifulSoup, page: NormalizedPage, image_evidence: EvidenceCollection) -> None:
        """Check product images."""
        images = soup.find_all("img")
        product_images = [img for img in images if "product" in img.get("src", "").lower()]

        if len(product_images) < 3:
            evidence = EvidenceCollection()
            for img in product_images[:3]:
                evidence.add_image_evidence(
                    description=f"Product image: {img.get('src', '')}",
                    src=img.get("src", ""),
                    strength=EvidenceStrength.DEFINITIVE,
                    page_url=page.url,
                    analyzer_source=self.__class__.__name__,
                )

            confidence = self.confidence_engine.calculate_confidence(
                category="product",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="Insufficient product images",
                description=f"Product has only {len(product_images)} images. Recommended: 3+ images.",
                severity=Severity.MEDIUM,
                confidence=confidence,
                business_impact=65.0,
                recommendation="Add more product images from different angles.",
                affected_url=page.url,
                evidence=f"Found {len(product_images)} product images",
                evidence_collection=evidence,
            ))

    def _check_variants(self, soup: BeautifulSoup, page: NormalizedPage) -> None:
        """Check for product variants."""
        has_variants = bool(soup.find("select", attrs={"name": lambda x: x and "option" in x.lower()}))

        if not has_variants:
            # Check for variant swatches
            has_swatches = bool(soup.find_all("button", attrs={"data-value": True}))
            if not has_swatches:
                evidence = EvidenceCollection()
                evidence.add_html_evidence(
                    description="No product variants detected",
                    selector="select, button[data-value]",
                    value="",
                    strength=EvidenceStrength.MODERATE,
                    page_url=page.url,
                    analyzer_source=self.__class__.__name__,
                )

                confidence = self.confidence_engine.calculate_confidence(
                    category="product",
                    evidence_collection=evidence,
                    has_html=bool(page.html),
                )

                self.issues.append(self._create_issue(
                    title="No product variants detected",
                    description="Product page does not appear to have variants.",
                    severity=Severity.INFO,
                    confidence=confidence,
                    business_impact=30.0,
                    recommendation="Consider adding product variants if applicable.",
                    affected_url=page.url,
                    evidence="No variant selectors found",
                    evidence_collection=evidence,
                ))

    def _check_reviews(self, soup: BeautifulSoup, page: NormalizedPage) -> None:
        """Check for product reviews."""
        review_indicators = [
            ".product-reviews",
            ".review",
            "[data-review]",
            ".loox-rating",
            ".yotpo",
        ]

        has_reviews = any(soup.select_one(sel) for sel in review_indicators)

        if not has_reviews:
            evidence = EvidenceCollection()
            evidence.add_html_evidence(
                description="No product reviews section found",
                selector=", ".join(review_indicators),
                value="",
                strength=EvidenceStrength.MODERATE,
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="product",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="No product reviews",
                description="Product page does not have reviews.",
                severity=Severity.MEDIUM,
                confidence=confidence,
                business_impact=55.0,
                recommendation="Add product reviews to build trust and increase conversions.",
                affected_url=page.url,
                evidence="No review section found",
                evidence_collection=evidence,
            ))

    def _check_trust_signals(self, soup: BeautifulSoup, page: NormalizedPage) -> None:
        """Check for trust signals on product page."""
        trust_indicators = [
            "free shipping",
            "money back",
            "guarantee",
            "secure checkout",
            "ssl",
            "trust badge",
            "payment secure",
        ]

        text = soup.get_text().lower()
        found_indicators = [ind for ind in trust_indicators if ind in text]

        if not found_indicators:
            evidence = EvidenceCollection()
            evidence.add_text_evidence(
                description="No trust signals found on product page",
                text_content=", ".join(trust_indicators),
                strength=EvidenceStrength.MODERATE,
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="product",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="Missing trust signals",
                description="Product page lacks trust signals like guarantees or secure checkout badges.",
                severity=Severity.MEDIUM,
                confidence=confidence,
                business_impact=50.0,
                recommendation="Add trust badges, guarantees, and secure checkout indicators.",
                affected_url=page.url,
                evidence="No trust signals found",
                evidence_collection=evidence,
            ))
