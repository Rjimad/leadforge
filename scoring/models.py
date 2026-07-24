"""Scoring models for LeadForge AI."""

from __future__ import annotations

from dataclasses import dataclass

from analyzers.base import Issue


@dataclass
class ScoredIssue:
    """Represents an issue with calculated scores."""

    issue: Issue
    severity_score: float = 0.0
    confidence: float = 0.0
    business_impact: float = 0.0
    opportunity_score: float = 0.0

    def __lt__(self, other: "ScoredIssue") -> bool:
        """Compare by opportunity score."""
        return self.opportunity_score < other.opportunity_score

    def __repr__(self) -> str:
        return (
            f"ScoredIssue(title={self.issue.title!r}, "
            f"severity={self.issue.severity.value}, "
            f"score={self.opportunity_score:.1f})"
        )
