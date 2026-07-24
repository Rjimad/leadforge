"""Priority engine for LeadForge AI.

Generates priority rankings for qualified leads based on
qualification scores, pain levels, and buying signals.
"""

from __future__ import annotations

from typing import Any

from qualification.models import PriorityAssessment, PriorityRank


class PriorityEngine:
    """Generates priority rankings for qualified leads."""

    # Score thresholds for priority ranks
    RANK_THRESHOLDS = {
        PriorityRank.A: (80, 100),
        PriorityRank.B: (60, 79),
        PriorityRank.C: (40, 59),
        PriorityRank.D: (0, 39),
    }

    # Weights for priority calculation
    WEIGHTS = {
        "qualification_score": 0.35,
        "pain_level": 0.30,
        "buying_signals": 0.20,
        "contact_readiness": 0.15,
    }

    def __init__(self) -> None:
        """Initialize priority engine."""
        pass

    def calculate_priority(
        self,
        qualification_score: float,
        pain_level: str,
        buying_signals: list[Any],
        contact_readiness: float,
        store_data: dict[str, Any],
        issues: list[dict[str, Any]],
    ) -> PriorityAssessment:
        """Calculate priority for a lead.

        Args:
            qualification_score: Overall qualification score (0-100).
            pain_level: Pain level string (low, medium, high, critical).
            buying_signals: List of detected buying signals.
            contact_readiness: Contact readiness score (0-100).
            store_data: Store metadata.
            issues: List of audit issues.

        Returns:
            PriorityAssessment with rank and reasoning.
        """
        # Calculate component scores
        qual_score = self._score_qualification(qualification_score)
        pain_score = self._score_pain(pain_level)
        signal_score = self._score_buying_signals(buying_signals)
        contact_score = self._score_contact_readiness(contact_readiness)

        # Calculate weighted total
        total_score = (
            qual_score * self.WEIGHTS["qualification_score"]
            + pain_score * self.WEIGHTS["pain_level"]
            + signal_score * self.WEIGHTS["buying_signals"]
            + contact_score * self.WEIGHTS["contact_readiness"]
        )

        # Normalize to 0-100
        total_score = min(100.0, max(0.0, total_score * 100))

        # Determine rank
        rank = self._determine_rank(total_score)

        # Generate reasoning
        why_worth_contacting = self._generate_why_worth_contacting(
            qualification_score, pain_level, buying_signals, contact_readiness, issues
        )
        first_talking_point = self._generate_first_talking_point(issues, buying_signals)
        recommended_audit_section = self._recommend_audit_section(issues)
        reasoning = self._generate_reasoning(
            qualification_score, pain_level, buying_signals, contact_readiness, total_score
        )

        return PriorityAssessment(
            rank=rank,
            score=total_score,
            why_worth_contacting=why_worth_contacting,
            first_talking_point=first_talking_point,
            recommended_audit_section=recommended_audit_section,
            reasoning=reasoning,
        )

    def _score_qualification(self, qualification_score: float) -> float:
        """Score qualification component (0-1)."""
        return min(qualification_score / 100.0, 1.0)

    def _score_pain(self, pain_level: str) -> float:
        """Score pain component (0-1)."""
        pain_scores = {
            "critical": 1.0,
            "high": 0.8,
            "medium": 0.5,
            "low": 0.2,
        }
        return pain_scores.get(pain_level, 0.0)

    def _score_buying_signals(self, buying_signals: list[Any]) -> float:
        """Score buying signals component (0-1)."""
        if not buying_signals:
            return 0.0

        # More signals = higher score, capped at 1.0
        signal_count = len(buying_signals)
        return min(signal_count / 5.0, 1.0)

    def _score_contact_readiness(self, contact_readiness: float) -> float:
        """Score contact readiness component (0-1)."""
        return min(contact_readiness / 100.0, 1.0)

    def _determine_rank(self, score: float) -> PriorityRank:
        """Determine priority rank from score.

        Args:
            score: Total priority score (0-100).

        Returns:
            PriorityRank enum value.
        """
        for rank, (min_score, max_score) in self.RANK_THRESHOLDS.items():
            if min_score <= score <= max_score:
                return rank
        return PriorityRank.D

    def _generate_why_worth_contacting(
        self,
        qualification_score: float,
        pain_level: str,
        buying_signals: list[Any],
        contact_readiness: float,
        issues: list[dict[str, Any]],
    ) -> str:
        """Generate explanation of why this lead is worth contacting."""
        reasons = []

        if qualification_score >= 70:
            reasons.append("high qualification score indicating strong fit")
        elif qualification_score >= 50:
            reasons.append("moderate qualification score with potential")

        if pain_level in ("high", "critical"):
            reasons.append(f"{pain_level} pain level indicating urgent need for services")
        elif pain_level == "medium":
            reasons.append("medium pain level with clear optimization opportunities")

        if buying_signals:
            signal_types = [str(getattr(s, "signal_type", s)) for s in buying_signals[:3]]
            reasons.append(f"active buying signals: {', '.join(signal_types)}")

        if contact_readiness >= 60:
            reasons.append("good contact readiness for outreach")

        if not reasons:
            reasons.append("potential for service delivery based on audit findings")

        return "; ".join(reasons).capitalize()

    def _generate_first_talking_point(self, issues: list[dict[str, Any]], buying_signals: list[Any]) -> str:
        """Generate recommended first talking point."""
        # Prioritize high-impact issues
        high_impact = [i for i in issues if i.get("severity") in ("critical", "high")]
        if high_impact:
            top_issue = high_impact[0]
            return f"Address {top_issue.get('title', 'key issue')} - {top_issue.get('description', '')[:100]}"

        # Fall back to buying signals
        if buying_signals:
            top_signal = buying_signals[0]
            return f"Discuss {top_signal.signal_type.replace('_', ' ')} - {top_signal.description}"

        return "Review audit findings for optimization opportunities"

    def _recommend_audit_section(self, issues: list[dict[str, Any]]) -> str:
        """Recommend which audit section to highlight first."""
        if not issues:
            return "general_overview"

        # Count issues by category
        category_counts: dict[str, int] = {}
        for issue in issues:
            cat = issue.get("category", "unknown")
            category_counts[cat] = category_counts.get(cat, 0) + 1

        # Find most problematic category
        if category_counts:
            top_category = max(category_counts.items(), key=lambda x: x[1])[0]
            return f"{top_category}_audit"

        return "general_overview"

    def _generate_reasoning(
        self,
        qualification_score: float,
        pain_level: str,
        buying_signals: list[Any],
        contact_readiness: float,
        total_score: float,
    ) -> list[str]:
        """Generate reasoning list for priority assessment."""
        reasoning = []

        reasoning.append(f"Qualification score: {qualification_score:.1f}/100")
        reasoning.append(f"Pain level: {pain_level}")
        reasoning.append(f"Buying signals detected: {len(buying_signals)}")
        reasoning.append(f"Contact readiness: {contact_readiness:.1f}%")
        reasoning.append(f"Total priority score: {total_score:.1f}/100")

        return reasoning
