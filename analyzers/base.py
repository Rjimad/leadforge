"""Base analyzer class for LeadForge AI.

All analyzers inherit from this base class.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from sqlalchemy.orm import Session

from database.models.store import Store
from models.evidence import Evidence, EvidenceCollection, EvidenceStrength
from models.normalized_page import NormalizedPage
from scoring.confidence_engine import ConfidenceEngine
from utils.logging_config import get_logger

logger = get_logger(__name__)


class Severity(str, Enum):
    """Issue severity levels."""

    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


@dataclass
class Issue:
    """Represents an analysis issue."""

    category: str
    subcategory: str | None = None
    analyzer: str = ""
    title: str = ""
    description: str = ""
    affected_element: str | None = None
    affected_url: str | None = None
    evidence: str | None = None
    severity: Severity = Severity.INFO
    confidence: float = 0.0
    business_impact: float = 0.0
    opportunity_score: float = 0.0
    recommendation: str = ""
    fix_difficulty: str | None = None
    estimated_effort: str | None = None
    raw_data: dict[str, Any] | None = None
    evidence_collection: EvidenceCollection | None = None


class BaseAnalyzer(ABC):
    """Abstract base class for all analyzers."""

    category: str = "base"
    description: str = "Base analyzer"

    def __init__(self) -> None:
        """Initialize analyzer."""
        self.issues: list[Issue] = []
        self.confidence_engine = ConfidenceEngine()

    @abstractmethod
    async def analyze(self, db: Session, store: Store, page: NormalizedPage) -> list[Issue]:
        """Analyze a page and return issues.

        Args:
            db: Database session.
            store: Store model.
            page: Normalized page model.

        Returns:
            List of issues found.
        """
        pass

    def _create_issue(
        self,
        title: str,
        description: str,
        severity: Severity = Severity.INFO,
        confidence: float = 0.0,
        business_impact: float = 0.0,
        recommendation: str = "",
        affected_element: str | None = None,
        affected_url: str | None = None,
        evidence: str | None = None,
        subcategory: str | None = None,
        fix_difficulty: str | None = None,
        estimated_effort: str | None = None,
        raw_data: dict[str, Any] | None = None,
        evidence_collection: EvidenceCollection | None = None,
    ) -> Issue:
        """Create an issue with defaults.

        Args:
            title: Issue title.
            description: Issue description.
            severity: Issue severity.
            confidence: Confidence score (0-100).
            business_impact: Business impact score (0-100).
            recommendation: Recommended fix.
            affected_element: Affected HTML element.
            affected_url: Affected URL.
            evidence: Evidence of the issue.
            subcategory: Issue subcategory.
            fix_difficulty: Estimated fix difficulty.
            estimated_effort: Estimated effort to fix.
            raw_data: Raw analysis data.
            evidence_collection: Collection of evidence.

        Returns:
            Issue instance.
        """
        return Issue(
            category=self.category,
            subcategory=subcategory,
            analyzer=self.__class__.__name__,
            title=title,
            description=description,
            affected_element=affected_element,
            affected_url=affected_url,
            evidence=evidence,
            severity=severity,
            confidence=confidence,
            business_impact=business_impact,
            recommendation=recommendation,
            fix_difficulty=fix_difficulty,
            estimated_effort=estimated_effort,
            raw_data=raw_data,
            evidence_collection=evidence_collection,
        )

    def _unable_to_verify(self, element: str, reason: str) -> Issue:
        """Create an 'unable to verify' issue.

        Args:
            element: Element that could not be verified.
            reason: Reason for inability to verify.

        Returns:
            Issue instance.
        """
        return self._create_issue(
            title=f"Unable to verify: {element}",
            description=f"Could not verify {element}. {reason}",
            severity=Severity.INFO,
            confidence=0.0,
            business_impact=0.0,
            recommendation="Unable to verify - manual review required",
            evidence=f"Unable to verify: {reason}",
        )

    def _create_evidence_collection(self) -> EvidenceCollection:
        """Create a new evidence collection.

        Returns:
            New EvidenceCollection instance.
        """
        return EvidenceCollection()
