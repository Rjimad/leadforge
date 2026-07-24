"""Scoring engine for LeadForge AI.

Calculates opportunity scores for issues.
"""

from __future__ import annotations

from analyzers.base import Issue, Severity
from config import settings
from scoring.models import ScoredIssue
from utils.logging_config import get_logger

logger = get_logger(__name__)


class ScoringEngine:
    """Calculates opportunity scores for issues."""

    # Severity weights
    SEVERITY_WEIGHTS = {
        Severity.CRITICAL: 100,
        Severity.HIGH: 75,
        Severity.MEDIUM: 50,
        Severity.LOW: 25,
        Severity.INFO: 10,
    }

    def __init__(
        self,
        severity_weight: float | None = None,
        confidence_weight: float | None = None,
        business_impact_weight: float | None = None,
    ) -> None:
        """Initialize scoring engine.

        Args:
            severity_weight: Weight for severity in score calculation.
            confidence_weight: Weight for confidence in score calculation.
            business_impact_weight: Weight for business impact in score calculation.
        """
        self.severity_weight = severity_weight or settings.scoring_weight_severity
        self.confidence_weight = confidence_weight or settings.scoring_weight_confidence
        self.business_impact_weight = business_impact_weight or settings.scoring_weight_business_impact

    def calculate_opportunity_score(self, issue: Issue) -> ScoredIssue:
        """Calculate opportunity score for an issue.

        Args:
            issue: The issue to score.

        Returns:
            Scored issue with calculated scores.
        """
        # Normalize inputs to 0-100 scale
        severity_score = self.SEVERITY_WEIGHTS.get(issue.severity, 0)
        confidence = min(100.0, max(0.0, issue.confidence))
        business_impact = min(100.0, max(0.0, issue.business_impact))

        # Calculate weighted opportunity score
        opportunity_score = (
            (severity_score * self.severity_weight)
            + (confidence * self.confidence_weight)
            + (business_impact * self.business_impact_weight)
        )

        # Normalize to 0-100
        opportunity_score = min(100.0, max(0.0, opportunity_score))

        return ScoredIssue(
            issue=issue,
            severity_score=severity_score,
            confidence=confidence,
            business_impact=business_impact,
            opportunity_score=opportunity_score,
        )

    def rank_issues(self, issues: list[Issue]) -> list[ScoredIssue]:
        """Rank issues by opportunity score.

        Args:
            issues: List of issues to rank.

        Returns:
            List of scored issues sorted by opportunity score (descending).
        """
        scored_issues = [self.calculate_opportunity_score(issue) for issue in issues]
        return sorted(scored_issues, key=lambda x: x.opportunity_score, reverse=True)

    def get_top_issues(self, issues: list[Issue], limit: int = 10) -> list[ScoredIssue]:
        """Get top issues by opportunity score.

        Args:
            issues: List of issues.
            limit: Maximum number of issues to return.

        Returns:
            Top scored issues.
        """
        ranked = self.rank_issues(issues)
        return ranked[:limit]
