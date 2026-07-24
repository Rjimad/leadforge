"""Trust Analyzer for LeadForge AI.

Analyzes trust signals and business credibility using the Evidence Intelligence Engine.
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


class TrustAnalyzer(BaseAnalyzer):
    """Analyzes trust signals."""

    category = "trust"
    description = "Trust and credibility analysis"

    def __init__(self) -> None:
        """Initialize trust analyzer."""
        super().__init__()
        self.confidence_engine = ConfidenceEngine()
        self.evidence_collector = EvidenceCollector()

    async def analyze(self, db: Session, store: Store, page: NormalizedPage) -> list[Issue]:
        """Analyze trust signals on a page.

        Args:
            db: Database session.
            store: Store model.
            page: Normalized page model.

        Returns:
            List of trust issues found.
        """
        self.issues = []

        if not page.html:
            self.issues.append(self._unable_to_verify("HTML content", "Page HTML not available"))
            return self.issues

        soup = BeautifulSoup(page.html, "lxml")

        # Extract evidence using the evidence engine
        link_evidence = self.evidence_collector.collect_links(soup, page.url, self.__class__.__name__)
        policy_evidence = self.evidence_collector.collect_policies(soup, page.url, self.__class__.__name__)

        self._check_contact_info(soup, page)
        self._check_policies(soup, page, policy_evidence)
        self._check_social_links(soup, page, link_evidence)
        self._check_company_info(soup, page)

        return self.issues

    def _check_contact_info(self, soup: BeautifulSoup, page: NormalizedPage) -> None:
        """Check for contact information."""
        text = soup.get_text().lower()

        has_phone = any(char.isdigit() for char in text if any(
            pattern in text[max(0, text.index(char) - 5):text.index(char) + 15]
            for pattern in ["phone", "call", "tel"]
        ))

        has_email = "@" in text and "." in text

        has_address = any(word in text for word in ["address", "location", "street", "avenue"])

        missing = []
        if not has_phone:
            missing.append("phone number")
        if not has_email:
            missing.append("email address")
        if not has_address:
            missing.append("physical address")

        if missing:
            evidence = EvidenceCollection()
            evidence.add_text_evidence(
                description=f"Missing contact information: {', '.join(missing)}",
                text_content=f"Missing: {', '.join(missing)}",
                strength=EvidenceStrength.MODERATE,
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="trust",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="Missing contact information",
                description=f"Page is missing: {', '.join(missing)}",
                severity=Severity.HIGH if len(missing) > 1 else Severity.MEDIUM,
                confidence=confidence,
                business_impact=65.0,
                recommendation="Add clear contact information to build trust.",
                affected_url=page.url,
                evidence=f"Missing: {', '.join(missing)}",
                evidence_collection=evidence,
            ))

    def _check_policies(self, soup: BeautifulSoup, page: NormalizedPage, policy_evidence: EvidenceCollection) -> None:
        """Check for policy pages."""
        policy_keywords = [
            "privacy policy",
            "terms of service",
            "refund policy",
            "shipping policy",
            "return policy",
        ]

        text = soup.get_text().lower()
        found_policies = [kw for kw in policy_keywords if kw in text]

        if len(found_policies) < 2:
            evidence = EvidenceCollection()
            for policy in found_policies:
                evidence.add_policy_evidence(
                    description=f"Policy found: {policy}",
                    policy_type=policy.replace(" policy", "").replace(" of service", ""),
                    policy_url=page.url,
                    strength=EvidenceStrength.DEFINITIVE,
                    page_url=page.url,
                    analyzer_source=self.__class__.__name__,
                )

            confidence = self.confidence_engine.calculate_confidence(
                category="trust",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="Missing policy pages",
                description=f"Only {len(found_policies)} policy pages found. Recommended: all policies.",
                severity=Severity.MEDIUM,
                confidence=confidence,
                business_impact=55.0,
                recommendation="Add all necessary policy pages (privacy, terms, refund, shipping, returns).",
                affected_url=page.url,
                evidence=f"Found: {', '.join(found_policies) if found_policies else 'none'}",
                evidence_collection=evidence,
            ))

    def _check_social_links(self, soup: BeautifulSoup, page: NormalizedPage, link_evidence: EvidenceCollection) -> None:
        """Check for social media links."""
        social_platforms = ["facebook", "twitter", "instagram", "linkedin", "youtube", "tiktok"]
        links = soup.find_all("a", href=True)

        found_social = []
        for link in links:
            href = link.get("href", "").lower()
            for platform in social_platforms:
                if platform in href:
                    found_social.append(platform)

        if not found_social:
            evidence = EvidenceCollection()
            evidence.add_link_evidence(
                description="No social media links found",
                href="",
                link_text="No social links",
                strength=EvidenceStrength.MODERATE,
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="trust",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="No social media links",
                description="Page does not link to social media profiles.",
                severity=Severity.LOW,
                confidence=confidence,
                business_impact=35.0,
                recommendation="Add links to social media profiles.",
                affected_url=page.url,
                evidence="No social media links found",
                evidence_collection=evidence,
            ))

    def _check_company_info(self, soup: BeautifulSoup, page: NormalizedPage) -> None:
        """Check for company information."""
        company_keywords = ["about us", "our story", "our team", "company", "founded"]

        text = soup.get_text().lower()
        has_company_info = any(kw in text for kw in company_keywords)

        if not has_company_info:
            evidence = EvidenceCollection()
            evidence.add_text_evidence(
                description="No company information found",
                text_content=", ".join(company_keywords),
                strength=EvidenceStrength.MODERATE,
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="trust",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="Missing company information",
                description="Page does not contain company information.",
                severity=Severity.LOW,
                confidence=confidence,
                business_impact=30.0,
                recommendation="Add an about page with company information.",
                affected_url=page.url,
                evidence="No company information found",
                evidence_collection=evidence,
            ))
