"""Content Analyzer for LeadForge AI.

Analyzes content quality and readability using the Evidence Intelligence Engine.
"""

from __future__ import annotations

from analyzers.base import BaseAnalyzer, Issue, Severity
from database.models.store import Store
from evidence.models import (
    EvidenceCollection,
    EvidenceStrength,
)
from models.normalized_page import NormalizedPage
from scoring.confidence_engine import ConfidenceEngine
from sqlalchemy.orm import Session
from utils.logging_config import get_logger

logger = get_logger(__name__)


class ContentAnalyzer(BaseAnalyzer):
    """Analyzes content quality."""

    category = "content"
    description = "Content quality and readability analysis"

    def __init__(self) -> None:
        """Initialize content analyzer."""
        super().__init__()
        self.confidence_engine = ConfidenceEngine()

    async def analyze(self, db: Session, store: Store, page: NormalizedPage) -> list[Issue]:
        """Analyze page content.

        Args:
            db: Database session.
            store: Store model.
            page: Normalized page model.

        Returns:
            List of content issues found.
        """
        self.issues = []

        if not page.text_content:
            self.issues.append(self._unable_to_verify("Text content", "Page text content not available"))
            return self.issues

        self._check_word_count(page)
        self._check_readability(page)
        self._check_duplicate_content(page)

        return self.issues

    def _check_word_count(self, page: NormalizedPage) -> None:
        """Check word count."""
        word_count = page.word_count or 0

        if word_count < 50:
            evidence = EvidenceCollection()
            evidence.add_text_evidence(
                description=f"Page has only {word_count} words (recommended: 300+)",
                text_content=page.text_content[:200] if page.text_content else "",
                strength=EvidenceStrength.DEFINITIVE,
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="content",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="Thin content",
                description=f"Page has only {word_count} words. Recommended: 300+ words.",
                severity=Severity.HIGH,
                confidence=confidence,
                business_impact=70.0,
                recommendation="Add more substantial content to the page.",
                affected_url=page.url,
                evidence=f"Word count: {word_count}",
                evidence_collection=evidence,
            ))
        elif word_count < 200:
            evidence = EvidenceCollection()
            evidence.add_text_evidence(
                description=f"Page has {word_count} words (recommended: 300+)",
                text_content=page.text_content[:200] if page.text_content else "",
                strength=EvidenceStrength.DEFINITIVE,
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="content",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="Low word count",
                description=f"Page has {word_count} words. Recommended: 300+ words.",
                severity=Severity.MEDIUM,
                confidence=confidence,
                business_impact=50.0,
                recommendation="Consider adding more content.",
                affected_url=page.url,
                evidence=f"Word count: {word_count}",
                evidence_collection=evidence,
            ))

    def _check_readability(self, page: NormalizedPage) -> None:
        """Check readability (basic heuristics)."""
        text = page.text_content or ""
        sentences = text.split(".")
        words = text.split()

        if not sentences or not words:
            return

        avg_sentence_length = len(words) / len(sentences)

        if avg_sentence_length > 25:
            evidence = EvidenceCollection()
            evidence.add_text_evidence(
                description=f"Average sentence length is {avg_sentence_length:.1f} words (recommended: 15-20)",
                text_content=f"Average sentence length: {avg_sentence_length:.1f} words",
                strength=EvidenceStrength.MODERATE,
                page_url=page.url,
                analyzer_source=self.__class__.__name__,
            )

            confidence = self.confidence_engine.calculate_confidence(
                category="content",
                evidence_collection=evidence,
                has_html=bool(page.html),
            )

            self.issues.append(self._create_issue(
                title="Long sentences detected",
                description=f"Average sentence length is {avg_sentence_length:.1f} words. Recommended: 15-20 words.",
                severity=Severity.LOW,
                confidence=confidence,
                business_impact=30.0,
                recommendation="Break up long sentences for better readability.",
                affected_url=page.url,
                evidence=f"Avg sentence length: {avg_sentence_length:.1f} words",
                evidence_collection=evidence,
            ))

    def _check_duplicate_content(self, page: NormalizedPage) -> None:
        """Check for duplicate content (basic check)."""
        # This is a simplified check - in production, compare against other pages
        text = page.text_content or ""

        # Check for repeated paragraphs
        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
        unique_paragraphs = set(paragraphs)

        if len(paragraphs) > 0:
            duplicate_ratio = 1 - (len(unique_paragraphs) / len(paragraphs))
            if duplicate_ratio > 0.3:
                evidence = EvidenceCollection()
                evidence.add_text_evidence(
                    description=f"{duplicate_ratio:.0%} of content appears to be duplicated",
                    text_content=f"Duplicate ratio: {duplicate_ratio:.0%}",
                    strength=EvidenceStrength.MODERATE,
                    page_url=page.url,
                    analyzer_source=self.__class__.__name__,
                )

                confidence = self.confidence_engine.calculate_confidence(
                    category="content",
                    evidence_collection=evidence,
                    has_html=bool(page.html),
                )

                self.issues.append(self._create_issue(
                    title="Duplicate content detected",
                    description=f"{duplicate_ratio:.0%} of content appears to be duplicated.",
                    severity=Severity.MEDIUM,
                    confidence=confidence,
                    business_impact=50.0,
                    recommendation="Review and remove duplicate content.",
                    affected_url=page.url,
                    evidence=f"Duplicate ratio: {duplicate_ratio:.0%}",
                    evidence_collection=evidence,
                ))
