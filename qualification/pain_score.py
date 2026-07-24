"""Pain score calculation for LeadForge AI.

Estimates how much value services could provide to a lead
based on audit results, without estimating revenue.
"""

from __future__ import annotations

from typing import Any

from qualification.models import PainLevel, PainScore


class PainScoreCalculator:
    """Calculates pain score based on audit findings."""

    # Severity weights for pain calculation
    SEVERITY_WEIGHTS = {
        "critical": 10,
        "high": 7,
        "medium": 4,
        "low": 2,
        "info": 1,
    }

    # Category weights (some categories indicate more pain)
    CATEGORY_WEIGHTS = {
        "technical": 1.2,
        "seo": 1.1,
        "performance": 1.15,
        "accessibility": 1.0,
        "trust": 1.3,
        "content": 1.0,
        "product": 1.2,
        "collection": 1.1,
        "homepage": 1.0,
        "checkout": 1.25,
        "navigation": 1.0,
    }

    # Pain thresholds
    PAIN_THRESHOLDS = {
        PainLevel.LOW: (0, 20),
        PainLevel.MEDIUM: (21, 50),
        PainLevel.HIGH: (51, 80),
        PainLevel.CRITICAL: (81, 100),
    }

    def __init__(self) -> None:
        """Initialize pain score calculator."""
        pass

    def calculate_pain_score(
        self,
        issues: list[dict[str, Any]],
        store_data: dict[str, Any],
        buying_signals: list[Any] | None = None,
    ) -> PainScore:
        """Calculate pain score for a lead.

        Args:
            issues: List of audit issues.
            store_data: Store metadata and scores.
            buying_signals: Optional list of detected buying signals.

        Returns:
            PainScore with level and reasoning.
        """
        if not issues:
            return PainScore(
                level=PainLevel.LOW,
                reasoning="No significant issues detected. Store appears well-maintained.",
                evidence=[],
            )

        # Calculate raw pain score
        raw_score = self._calculate_raw_pain(issues, store_data)

        # Adjust for buying signals
        if buying_signals:
            raw_score = self._adjust_for_signals(raw_score, buying_signals)

        # Normalize to 0-100
        normalized_score = min(100.0, max(0.0, raw_score))

        # Determine pain level
        pain_level = self._determine_pain_level(normalized_score)

        # Generate reasoning
        reasoning, evidence = self._generate_reasoning(issues, store_data, pain_level, normalized_score)

        return PainScore(
            level=pain_level,
            reasoning=reasoning,
            evidence=evidence,
        )

    def _calculate_raw_pain(
        self, issues: list[dict[str, Any]], store_data: dict[str, Any]
    ) -> float:
        """Calculate raw pain score from issues.

        Args:
            issues: List of audit issues.
            store_data: Store metadata.

        Returns:
            Raw pain score.
        """
        total_pain = 0.0

        for issue in issues:
            severity = issue.get("severity", "info")
            category = issue.get("category", "unknown")
            business_impact = issue.get("business_impact", 0.0)
            confidence = issue.get("confidence", 0.0)

            # Base weight from severity
            severity_weight = self.SEVERITY_WEIGHTS.get(severity, 1)

            # Category multiplier
            category_multiplier = self.CATEGORY_WEIGHTS.get(category, 1.0)

            # Business impact factor (0-1)
            impact_factor = min(business_impact / 100.0, 1.0)

            # Confidence factor (0-1)
            confidence_factor = min(confidence / 100.0, 1.0)

            # Calculate pain contribution
            pain_contribution = (
                severity_weight
                * category_multiplier
                * (1.0 + impact_factor)
                * (0.5 + confidence_factor * 0.5)
            )

            total_pain += pain_contribution

        # Adjust based on overall store health
        overall_score = store_data.get("overall_score")
        if overall_score is not None:
            # Lower overall score = more pain
            health_factor = max(0.0, (100.0 - overall_score) / 100.0)
            total_pain *= 1.0 + health_factor

        return total_pain

    def _adjust_for_signals(self, raw_score: float, buying_signals: list[Any]) -> float:
        """Adjust pain score based on buying signals.

        Args:
            raw_score: Raw pain score.
            buying_signals: List of buying signals.

        Returns:
            Adjusted pain score.
        """
        if not buying_signals:
            return raw_score

        # Each signal adds some pain
        signal_multiplier = 1.0 + (len(buying_signals) * 0.1)
        return raw_score * signal_multiplier

    def _determine_pain_level(self, score: float) -> PainLevel:
        """Determine pain level from score.

        Args:
            score: Normalized pain score (0-100).

        Returns:
            PainLevel enum value.
        """
        for level, (min_score, max_score) in self.PAIN_THRESHOLDS.items():
            if min_score <= score <= max_score:
                return level
        return PainLevel.LOW

    def _generate_reasoning(
        self,
        issues: list[dict[str, Any]],
        store_data: dict[str, Any],
        pain_level: PainLevel,
        score: float,
    ) -> tuple[str, list[str]]:
        """Generate reasoning for pain score.

        Args:
            issues: List of audit issues.
            store_data: Store metadata.
            pain_level: Determined pain level.
            score: Normalized pain score.

        Returns:
            Tuple of (reasoning, evidence_list).
        """
        evidence = []
        reasoning_parts = []

        # Count issues by severity
        severity_counts = {}
        for issue in issues:
            severity = issue.get("severity", "info")
            severity_counts[severity] = severity_counts.get(severity, 0) + 1

        # Build reasoning based on pain level
        if pain_level == PainLevel.CRITICAL:
            reasoning_parts.append(
                f"Critical pain level (score: {score:.1f}/100). "
                "Store has severe issues requiring immediate attention."
            )
            if severity_counts.get("critical", 0) > 0:
                evidence.append(f"{severity_counts['critical']} critical issues found")
            if severity_counts.get("high", 0) > 0:
                evidence.append(f"{severity_counts['high']} high-severity issues found")

        elif pain_level == PainLevel.HIGH:
            reasoning_parts.append(
                f"High pain level (score: {score:.1f}/100). "
                "Store has significant issues that are impacting performance."
            )
            if severity_counts.get("high", 0) > 0:
                evidence.append(f"{severity_counts['high']} high-severity issues found")
            if severity_counts.get("medium", 0) > 0:
                evidence.append(f"{severity_counts['medium']} medium-severity issues found")

        elif pain_level == PainLevel.MEDIUM:
            reasoning_parts.append(
                f"Medium pain level (score: {score:.1f}/100). "
                "Store has some issues that could benefit from optimization."
            )
            if severity_counts.get("medium", 0) > 0:
                evidence.append(f"{severity_counts['medium']} medium-severity issues found")

        else:
            reasoning_parts.append(
                f"Low pain level (score: {score:.1f}/100). "
                "Store is in good condition with minor optimization opportunities."
            )

        # Add category-specific evidence
        category_counts = {}
        for issue in issues:
            cat = issue.get("category", "unknown")
            category_counts[cat] = category_counts.get(cat, 0) + 1

        if category_counts:
            top_categories = sorted(category_counts.items(), key=lambda x: x[1], reverse=True)[:3]
            for cat, count in top_categories:
                evidence.append(f"{count} {cat} issues")

        # Add overall score context
        overall_score = store_data.get("overall_score")
        if overall_score is not None:
            evidence.append(f"Overall store score: {overall_score:.1f}/100")

        reasoning = " ".join(reasoning_parts)
        return reasoning, evidence
