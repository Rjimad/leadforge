"""Evidence matcher for LeadForge AI.

Merges duplicate findings from multiple analyzers.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from evidence.models import Evidence, EvidenceCollection, EvidenceStrength


@dataclass
class MergedIssue:
    """Represents a merged issue from multiple analyzers."""

    title: str
    description: str
    category: str
    severity: str
    confidence: float
    business_impact: float
    recommendation: str
    evidence_collection: EvidenceCollection
    source_analyzers: list[str] = field(default_factory=list)
    merged: bool = True

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return {
            "title": self.title,
            "description": self.description,
            "category": self.category,
            "severity": self.severity,
            "confidence": self.confidence,
            "business_impact": self.business_impact,
            "recommendation": self.recommendation,
            "evidence": self.evidence_collection.to_list(),
            "source_analyzers": self.source_analyzers,
            "merged": self.merged,
        }


class EvidenceMatcher:
    """Merges duplicate findings from multiple analyzers.

    Example:
        SEO analyzer and Content analyzer both report "Missing H1".
        Return one issue with two evidence sources.
    """

    # Threshold for considering issues as duplicates
    SIMILARITY_THRESHOLD = 0.7

    def __init__(self) -> None:
        """Initialize evidence matcher."""
        pass

    def find_duplicates(
        self,
        issues: list[dict[str, Any]],
    ) -> list[tuple[int, int, float]]:
        """Find duplicate issues in a list.

        Args:
            issues: List of issue dictionaries.

        Returns:
            List of tuples (index1, index2, similarity_score) for duplicates.
        """
        duplicates: list[tuple[int, int, float]] = []

        for i in range(len(issues)):
            for j in range(i + 1, len(issues)):
                similarity = self._calculate_similarity(issues[i], issues[j])
                if similarity >= self.SIMILARITY_THRESHOLD:
                    duplicates.append((i, j, similarity))

        return duplicates

    def merge_issues(
        self,
        issue1: dict[str, Any],
        issue2: dict[str, Any],
    ) -> MergedIssue:
        """Merge two duplicate issues into one.

        Args:
            issue1: First issue dictionary.
            issue2: Second issue dictionary.

        Returns:
            MergedIssue combining both issues.
        """
        # Use the higher severity
        severity_order = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}
        sev1 = severity_order.get(issue1.get("severity", "info"), 4)
        sev2 = severity_order.get(issue2.get("severity", "info"), 4)
        merged_severity = issue1.get("severity", "info") if sev1 <= sev2 else issue2.get("severity", "info")

        # Use the higher confidence
        merged_confidence = max(
            issue1.get("confidence", 0.0),
            issue2.get("confidence", 0.0),
        )

        # Use the higher business impact
        merged_impact = max(
            issue1.get("business_impact", 0.0),
            issue2.get("business_impact", 0.0),
        )

        # Combine evidence collections
        evidence1 = issue1.get("evidence_collection")
        evidence2 = issue2.get("evidence_collection")

        if evidence1 and evidence2:
            merged_evidence = EvidenceCollection(
                evidences=evidence1.evidences + evidence2.evidences,
                category=evidence1.category or evidence2.category,
                page_url=evidence1.page_url or evidence2.page_url,
            )
            # Mark all evidence as merged
            for e in merged_evidence.evidences:
                e.merged = True
        elif evidence1:
            merged_evidence = evidence1
        elif evidence2:
            merged_evidence = evidence2
        else:
            merged_evidence = EvidenceCollection()

        # Combine source analyzers
        sources1 = issue1.get("analyzer", "").split(",") if issue1.get("analyzer") else []
        sources2 = issue2.get("analyzer", "").split(",") if issue2.get("analyzer") else []
        all_sources = list(set(sources1 + sources2))

        # Use the longer description
        desc1 = issue1.get("description", "")
        desc2 = issue2.get("description", "")
        merged_description = desc1 if len(desc1) >= len(desc2) else desc2

        # Use the longer recommendation
        rec1 = issue1.get("recommendation", "")
        rec2 = issue2.get("recommendation", "")
        merged_recommendation = rec1 if len(rec1) >= len(rec2) else rec2

        return MergedIssue(
            title=issue1.get("title", issue2.get("title", "")),
            description=merged_description,
            category=issue1.get("category", issue2.get("category", "")),
            severity=merged_severity,
            confidence=merged_confidence,
            business_impact=merged_impact,
            recommendation=merged_recommendation,
            evidence_collection=merged_evidence,
            source_analyzers=all_sources,
        )

    def deduplicate_issues(
        self,
        issues: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        """Remove duplicate issues from a list.

        Args:
            issues: List of issue dictionaries.

        Returns:
            Deduplicated list of issue dictionaries.
        """
        if not issues:
            return []

        duplicates = self.find_duplicates(issues)

        # Track which indices to remove
        to_remove: set[int] = set()
        merged_issues: list[dict[str, Any]] = []

        for i, j, similarity in duplicates:
            if i in to_remove or j in to_remove:
                continue

            merged = self.merge_issues(issues[i], issues[j])
            merged_issues.append(merged.to_dict())
            to_remove.add(i)
            to_remove.add(j)

        # Add non-duplicate issues
        for idx, issue in enumerate(issues):
            if idx not in to_remove:
                merged_issues.append(issue)

        return merged_issues

    def _calculate_similarity(
        self,
        issue1: dict[str, Any],
        issue2: dict[str, Any],
    ) -> float:
        """Calculate similarity between two issues.

        Args:
            issue1: First issue dictionary.
            issue2: Second issue dictionary.

        Returns:
            Similarity score (0-1).
        """
        # Compare titles
        title1 = issue1.get("title", "").lower()
        title2 = issue2.get("title", "").lower()

        if not title1 or not title2:
            return 0.0

        # Simple word overlap similarity
        words1 = set(title1.split())
        words2 = set(title2.split())

        if not words1 or not words2:
            return 0.0

        intersection = words1 & words2
        union = words1 | words2

        jaccard = len(intersection) / len(union) if union else 0.0

        # Also compare categories
        cat1 = issue1.get("category", "").lower()
        cat2 = issue2.get("category", "").lower()
        category_match = 1.0 if cat1 == cat2 else 0.0

        # Weighted combination
        return (jaccard * 0.7) + (category_match * 0.3)
