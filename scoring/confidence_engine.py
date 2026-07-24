"""Confidence engine for LeadForge AI.

Calculates confidence scores for analysis findings based on evidence quality.
"""

from __future__ import annotations

from typing import Any

from models.evidence import EvidenceCollection, EvidenceStrength


class ConfidenceEngine:
    """Calculates confidence scores for analysis findings.

    Uses evidence-based scoring to determine how confident we are
    that a finding is accurate and actionable.
    """

    # Base confidence adjustments by category
    CATEGORY_BASE_CONFIDENCE = {
        "seo": 90.0,
        "technical": 85.0,
        "performance": 80.0,
        "accessibility": 85.0,
        "trust": 75.0,
        "content": 80.0,
        "product": 85.0,
        "collection": 85.0,
        "homepage": 80.0,
    }

    # Evidence strength multipliers
    STRENGTH_MULTIPLIERS = {
        EvidenceStrength.DEFINITIVE: 1.0,
        EvidenceStrength.STRONG: 0.9,
        EvidenceStrength.MODERATE: 0.75,
        EvidenceStrength.WEAK: 0.5,
        EvidenceStrength.INFERRED: 0.3,
    }

    def __init__(self) -> None:
        """Initialize confidence engine."""
        pass

    def calculate_confidence(
        self,
        category: str,
        evidence_collection: EvidenceCollection,
        has_html: bool = True,
        is_dynamic_content: bool = False,
    ) -> float:
        """Calculate confidence score for a finding.

        Args:
            category: Analysis category.
            evidence_collection: Collection of evidence.
            has_html: Whether HTML content was available.
            is_dynamic_content: Whether the content is dynamically loaded.

        Returns:
            Confidence score (0-100).
        """
        # Start with base confidence for category
        base_confidence = self.CATEGORY_BASE_CONFIDENCE.get(category, 70.0)

        # If no HTML available, reduce confidence significantly
        if not has_html:
            base_confidence *= 0.3

        # If dynamic content, reduce confidence
        if is_dynamic_content:
            base_confidence *= 0.7

        # Calculate evidence-based confidence
        evidence_confidence = evidence_collection.calculate_confidence()

        # Blend base confidence with evidence confidence
        # Evidence confidence is weighted more heavily when we have good evidence
        if evidence_collection.evidences:
            blended = (base_confidence * 0.3) + (evidence_confidence * 0.7)
        else:
            # No evidence, use base confidence but cap it lower
            blended = base_confidence * 0.5

        return min(100.0, max(0.0, blended))

    def calculate_business_impact(
        self,
        category: str,
        severity: str,
        affects_conversion: bool = False,
        affects_seo: bool = False,
        affects_trust: bool = False,
    ) -> float:
        """Calculate business impact score.

        Args:
            category: Analysis category.
            severity: Issue severity.
            affects_conversion: Whether the issue affects conversion.
            affects_seo: Whether the issue affects SEO.
            affects_trust: Whether the issue affects trust.

        Returns:
            Business impact score (0-100).
        """
        # Base impact by severity
        severity_impact = {
            "critical": 95.0,
            "high": 80.0,
            "medium": 50.0,
            "low": 25.0,
            "info": 10.0,
        }
        base_impact = severity_impact.get(severity, 50.0)

        # Adjust based on affected areas
        multiplier = 1.0
        if affects_conversion:
            multiplier += 0.2
        if affects_seo:
            multiplier += 0.15
        if affects_trust:
            multiplier += 0.15

        # Category-specific adjustments
        category_multipliers = {
            "seo": 1.2 if affects_seo else 1.0,
            "technical": 1.1,
            "performance": 1.15,
            "accessibility": 1.0,
            "trust": 1.3 if affects_trust else 1.0,
            "content": 1.1,
            "product": 1.2 if affects_conversion else 1.0,
            "collection": 1.15 if affects_conversion else 1.0,
            "homepage": 1.2,
        }

        multiplier *= category_multipliers.get(category, 1.0)

        return min(100.0, base_impact * multiplier)

    def calculate_opportunity_score(
        self,
        confidence: float,
        business_impact: float,
        fix_difficulty: str | None = None,
    ) -> float:
        """Calculate opportunity score.

        Args:
            confidence: Confidence score.
            business_impact: Business impact score.
            fix_difficulty: Estimated fix difficulty.

        Returns:
            Opportunity score (0-100).
        """
        # Base opportunity is product of confidence and impact
        opportunity = (confidence * business_impact) / 100.0

        # Adjust for fix difficulty
        difficulty_multipliers = {
            "easy": 1.2,
            "medium": 1.0,
            "hard": 0.8,
            "unknown": 1.0,
        }
        multiplier = difficulty_multipliers.get(fix_difficulty, 1.0)

        return min(100.0, opportunity * multiplier)
