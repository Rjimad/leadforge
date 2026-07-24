"""Homepage Analyzer for LeadForge AI.

Analyzes homepage for CRO and UX opportunities using the Evidence Intelligence Engine.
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


class HomepageAnalyzer(BaseAnalyzer):
    """Analyzes homepage elements."""

    category = "homepage"
    description = "Homepage CRO and UX analysis"

    def __init__(self) -> None:
        """Initialize homepage analyzer."""
        super().__init__()
        self.confidence_engine = ConfidenceEngine()
        self.evidence_collector = EvidenceCollector()

    async def analyze(self, db: Session, store: Store, page: NormalizedPage) -> list[Issue]:
        """Analyze a homepage.

        Args:
            db: Database session.
            store: Store model.
            page: Normalized page model.

        Returns:
            List of homepage issues found.
        """
        self.issues = []

        if page.page_type and str(page.page_type) not in ("homepage", "PageType.HOMEPAGE"):
            return self.issues

        if not page.html:
            self.issues.append(self._unable_to_verify("HTML content", "Page HTML not available"))
            return self.issues

        soup = BeautifulSoup(page.html, "lxml")

        # Extract evidence using the evidence engine
        nav_evidence = self.evidence_collector.collect_navigation(soup, page.url, self.__class__.__name__)
        button_evidence = self.evidence_collector.collect_buttons(soup, page.url, self.__class__.__name__)
        form_evidence = self.evidence_collector.collect_forms(soup, page.url, self.__class__.__name__)
        policy_evidence = self.evidence_collector.collect_policies(soup, page.url, self.__class__.__name__)

        self._check_hero_section(soup, page)
        self._check_ctas(soup, page, button_evidence)
        self._check_featured_products(soup, page)
        self._check_trust_signals(soup, page, policy_evidence)
        self._check_social_proof(soup, page)
        self._check_newsletter(soup, page, form_evidence)
        self._check_navigation(soup, page, nav_evidence)
        self._check_footer(soup, page)

        return self.issues

    def _check_hero_section(self, soup: BeautifulSoup, page: NormalizedPage) -> None:
        """Check for hero section."""
        hero_selectors = [
            ".hero",
            ".hero-section",
            ".banner",
            ".slideshow",
            ".hero-banner",
            "[data-hero]",
        ]

        has_hero = any(soup.select_one(sel) for sel in hero_selectors)

        if not has_hero:
            evidence = EvidenceCollection()
            evidence.add_html_evidence(
                description="No hero section found",
                selector=", ".join(hero_selectors),
                value="",
                strength=EvidenceStrength.MODERATE,
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="homepage",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="Missing hero section",
                description="Homepage does not have a hero section.",
                severity=Severity.HIGH,
                confidence=confidence,
                business_impact=75.0,
                recommendation="Add a compelling hero section with a clear value proposition.",
                affected_url=page.url,
                evidence="No hero section found",
                evidence_collection=evidence,
            ))

    def _check_ctas(self, soup: BeautifulSoup, page: NormalizedPage, button_evidence: EvidenceCollection) -> None:
        """Check for call-to-action buttons."""
        cta_keywords = ["shop", "buy", "get started", "learn more", "sign up", "subscribe"]
        buttons = soup.find_all(["a", "button"])

        cta_count = 0
        for button in buttons:
            text = button.get_text(strip=True).lower()
            if any(kw in text for kw in cta_keywords):
                cta_count += 1

        if cta_count < 2:
            evidence = EvidenceCollection()
            evidence.add_button_evidence(
                description=f"Only {cta_count} CTAs found (recommended: 2+)",
                button_text=f"{cta_count} CTAs",
                strength=EvidenceStrength.MODERATE,
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="homepage",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="Insufficient CTAs",
                description=f"Homepage has only {cta_count} clear call-to-action buttons.",
                severity=Severity.MEDIUM,
                confidence=confidence,
                business_impact=65.0,
                recommendation="Add more prominent CTAs to guide users.",
                affected_url=page.url,
                evidence=f"Found {cta_count} CTAs",
                evidence_collection=evidence,
            ))

    def _check_featured_products(self, soup: BeautifulSoup, page: NormalizedPage) -> None:
        """Check for featured products."""
        featured_selectors = [
            ".featured-products",
            ".featured-collection",
            ".product-grid",
            ".product-list",
        ]

        has_featured = any(soup.select_one(sel) for sel in featured_selectors)

        if not has_featured:
            evidence = EvidenceCollection()
            evidence.add_html_evidence(
                description="No featured products section found",
                selector=", ".join(featured_selectors),
                value="",
                strength=EvidenceStrength.MODERATE,
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="homepage",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="No featured products",
                description="Homepage does not showcase featured products.",
                severity=Severity.MEDIUM,
                confidence=confidence,
                business_impact=60.0,
                recommendation="Add a featured products section to showcase bestsellers.",
                affected_url=page.url,
                evidence="No featured products section found",
                evidence_collection=evidence,
            ))

    def _check_trust_signals(self, soup: BeautifulSoup, page: NormalizedPage, policy_evidence: EvidenceCollection) -> None:
        """Check for trust signals."""
        trust_keywords = [
            "free shipping",
            "money back",
            "guarantee",
            "secure",
            "ssl",
            "trusted",
            "reviews",
            "rating",
        ]

        text = soup.get_text().lower()
        found_signals = [kw for kw in trust_keywords if kw in text]

        if len(found_signals) < 2:
            evidence = EvidenceCollection()
            evidence.add_text_evidence(
                description=f"Only {len(found_signals)} trust signals found",
                text_content=f"Found signals: {', '.join(found_signals)}",
                strength=EvidenceStrength.MODERATE,
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="homepage",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="Missing trust signals",
                description="Homepage lacks trust signals like guarantees or reviews.",
                severity=Severity.MEDIUM,
                confidence=confidence,
                business_impact=55.0,
                recommendation="Add trust badges, guarantees, and social proof.",
                affected_url=page.url,
                evidence=f"Found {len(found_signals)} trust signals",
                evidence_collection=evidence,
            ))

    def _check_social_proof(self, soup: BeautifulSoup, page: NormalizedPage) -> None:
        """Check for social proof."""
        social_selectors = [
            ".testimonials",
            ".reviews",
            ".social-proof",
            ".customer-reviews",
        ]

        has_social = any(soup.select_one(sel) for sel in social_selectors)

        if not has_social:
            evidence = EvidenceCollection()
            evidence.add_html_evidence(
                description="No social proof section found",
                selector=", ".join(social_selectors),
                value="",
                strength=EvidenceStrength.MODERATE,
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="homepage",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="No social proof",
                description="Homepage does not have social proof elements.",
                severity=Severity.LOW,
                confidence=confidence,
                business_impact=40.0,
                recommendation="Add testimonials, reviews, or customer logos.",
                affected_url=page.url,
                evidence="No social proof section found",
                evidence_collection=evidence,
            ))

    def _check_newsletter(self, soup: BeautifulSoup, page: NormalizedPage, form_evidence: EvidenceCollection) -> None:
        """Check for newsletter signup."""
        newsletter_selectors = [
            ".newsletter",
            ".email-signup",
            ".subscribe",
            '[id*="newsletter"]',
            '[class*="newsletter"]',
        ]

        has_newsletter = any(soup.select_one(sel) for sel in newsletter_selectors)

        if not has_newsletter:
            evidence = EvidenceCollection()
            evidence.add_form_evidence(
                description="No newsletter signup form found",
                form_method=None,
                strength=EvidenceStrength.MODERATE,
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="homepage",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="No newsletter signup",
                description="Homepage does not have a newsletter signup form.",
                severity=Severity.LOW,
                confidence=confidence,
                business_impact=35.0,
                recommendation="Add a newsletter signup form to capture leads.",
                affected_url=page.url,
                evidence="No newsletter form found",
                evidence_collection=evidence,
            ))

    def _check_navigation(self, soup: BeautifulSoup, page: NormalizedPage, nav_evidence: EvidenceCollection) -> None:
        """Check navigation."""
        nav = soup.find("nav")
        if not nav:
            evidence = EvidenceCollection()
            evidence.add_html_evidence(
                description="No <nav> element found",
                selector="nav",
                value="",
                strength=EvidenceStrength.DEFINITIVE,
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="homepage",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="Missing navigation",
                description="Homepage does not have a navigation menu.",
                severity=Severity.CRITICAL,
                confidence=confidence,
                business_impact=90.0,
                recommendation="Add a clear navigation menu.",
                affected_url=page.url,
                evidence="No <nav> element found",
                evidence_collection=evidence,
            ))

    def _check_footer(self, soup: BeautifulSoup, page: NormalizedPage) -> None:
        """Check footer."""
        footer = soup.find("footer")
        if not footer:
            evidence = EvidenceCollection()
            evidence.add_html_evidence(
                description="No <footer> element found",
                selector="footer",
                value="",
                strength=EvidenceStrength.DEFINITIVE,
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="homepage",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="Missing footer",
                description="Homepage does not have a footer.",
                severity=Severity.MEDIUM,
                confidence=confidence,
                business_impact=50.0,
                recommendation="Add a footer with important links and information.",
                affected_url=page.url,
                evidence="No <footer> element found",
                evidence_collection=evidence,
            ))
