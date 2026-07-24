"""Shopify-specific scoring engine.

Calculates separate scores for SEO, Conversion, Trust, Content,
Catalog, UX, and Technical aspects of a Shopify store.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class ShopifyScores:
    """Shopify-specific scores."""

    seo_score: float = 0.0
    conversion_score: float = 0.0
    trust_score: float = 0.0
    content_score: float = 0.0
    catalog_score: float = 0.0
    ux_score: float = 0.0
    technical_score: float = 0.0
    overall_opportunity_score: float = 0.0
    score_explanations: dict[str, str] = field(default_factory=dict)


class ShopifyScoringEngine:
    """Calculates Shopify-specific scores."""

    def calculate_scores(
        self,
        seo_issues: list[dict[str, Any]],
        conversion_issues: list[dict[str, Any]],
        trust_issues: list[dict[str, Any]],
        content_issues: list[dict[str, Any]],
        catalog_analysis: dict[str, Any] | None = None,
        ux_issues: list[dict[str, Any]] | None = None,
        technical_issues: list[dict[str, Any]] | None = None,
        opportunities: list[dict[str, Any]] | None = None,
    ) -> ShopifyScores:
        """Calculate all Shopify-specific scores.

        Args:
            seo_issues: SEO issues list.
            conversion_issues: Conversion issues list.
            trust_issues: Trust issues list.
            content_issues: Content issues list.
            catalog_analysis: Catalog analysis results.
            ux_issues: UX issues list.
            technical_issues: Technical issues list.
            opportunities: Identified opportunities.

        Returns:
            ShopifyScores with all calculated scores.
        """
        scores = ShopifyScores()

        # Calculate individual scores
        scores.seo_score = self._calculate_seo_score(seo_issues)
        scores.conversion_score = self._calculate_conversion_score(conversion_issues)
        scores.trust_score = self._calculate_trust_score(trust_issues)
        scores.content_score = self._calculate_content_score(content_issues)
        scores.catalog_score = self._calculate_catalog_score(catalog_analysis)
        scores.ux_score = self._calculate_ux_score(ux_issues or [])
        scores.technical_score = self._calculate_technical_score(technical_issues or [])

        # Calculate overall score
        scores.overall_opportunity_score = self._calculate_overall_score(scores)

        # Generate explanations
        scores.score_explanations = self._generate_explanations(scores)

        return scores

    def _calculate_seo_score(self, issues: list[dict[str, Any]]) -> float:
        """Calculate SEO score (0-100)."""
        if not issues:
            return 100.0

        severity_weights = {"critical": 20, "high": 10, "medium": 5, "low": 2, "info": 1}
        total_deduction = 0

        for issue in issues:
            severity = issue.get("severity", "info")
            weight = severity_weights.get(severity, 1)
            total_deduction += weight

        score = max(0, 100 - total_deduction)
        return round(score, 2)

    def _calculate_conversion_score(self, issues: list[dict[str, Any]]) -> float:
        """Calculate Conversion score (0-100)."""
        if not issues:
            return 100.0

        severity_weights = {"critical": 25, "high": 15, "medium": 8, "low": 3, "info": 1}
        total_deduction = 0

        for issue in issues:
            severity = issue.get("severity", "info")
            weight = severity_weights.get(severity, 1)
            total_deduction += weight

        score = max(0, 100 - total_deduction)
        return round(score, 2)

    def _calculate_trust_score(self, issues: list[dict[str, Any]]) -> float:
        """Calculate Trust score (0-100)."""
        if not issues:
            return 100.0

        severity_weights = {"critical": 30, "high": 15, "medium": 8, "low": 3, "info": 1}
        total_deduction = 0

        for issue in issues:
            severity = issue.get("severity", "info")
            weight = severity_weights.get(severity, 1)
            total_deduction += weight

        score = max(0, 100 - total_deduction)
        return round(score, 2)

    def _calculate_content_score(self, issues: list[dict[str, Any]]) -> float:
        """Calculate Content score (0-100)."""
        if not issues:
            return 100.0

        severity_weights = {"critical": 15, "high": 8, "medium": 4, "low": 2, "info": 1}
        total_deduction = 0

        for issue in issues:
            severity = issue.get("severity", "info")
            weight = severity_weights.get(severity, 1)
            total_deduction += weight

        score = max(0, 100 - total_deduction)
        return round(score, 2)

    def _calculate_catalog_score(self, catalog_analysis: dict[str, Any] | None) -> float:
        """Calculate Catalog score (0-100)."""
        if not catalog_analysis:
            return 50.0

        score = 100.0

        # Deduct for issues
        issues = catalog_analysis.get("issues", [])
        for issue in issues:
            severity = issue.get("severity", "info")
            if severity == "high":
                score -= 15
            elif severity == "medium":
                score -= 8
            elif severity == "low":
                score -= 3

        # Bonus for opportunities
        opportunities = catalog_analysis.get("opportunities", [])
        for opp in opportunities:
            priority = opp.get("priority", "low")
            if priority == "high":
                score += 5
            elif priority == "medium":
                score += 2

        return max(0, min(100, round(score, 2)))

    def _calculate_ux_score(self, issues: list[dict[str, Any]]) -> float:
        """Calculate UX score (0-100)."""
        if not issues:
            return 100.0

        severity_weights = {"critical": 20, "high": 10, "medium": 5, "low": 2, "info": 1}
        total_deduction = 0

        for issue in issues:
            severity = issue.get("severity", "info")
            weight = severity_weights.get(severity, 1)
            total_deduction += weight

        score = max(0, 100 - total_deduction)
        return round(score, 2)

    def _calculate_technical_score(self, issues: list[dict[str, Any]]) -> float:
        """Calculate Technical score (0-100)."""
        if not issues:
            return 100.0

        severity_weights = {"critical": 25, "high": 12, "medium": 6, "low": 2, "info": 1}
        total_deduction = 0

        for issue in issues:
            severity = issue.get("severity", "info")
            weight = severity_weights.get(severity, 1)
            total_deduction += weight

        score = max(0, 100 - total_deduction)
        return round(score, 2)

    def _calculate_overall_score(self, scores: ShopifyScores) -> float:
        """Calculate overall opportunity score."""
        component_scores = [
            scores.seo_score,
            scores.conversion_score,
            scores.trust_score,
            scores.content_score,
            scores.catalog_score,
            scores.ux_score,
            scores.technical_score,
        ]

        valid_scores = [s for s in component_scores if s is not None]
        if not valid_scores:
            return 0.0

        overall = sum(valid_scores) / len(valid_scores)
        return round(overall, 2)

    def _generate_explanations(self, scores: ShopifyScores) -> dict[str, str]:
        """Generate explanations for each score."""
        explanations = {}

        explanations["seo"] = self._explain_score(
            scores.seo_score,
            "SEO",
            ["Search engine visibility", "meta tags", "structured data", "canonical tags"],
        )
        explanations["conversion"] = self._explain_score(
            scores.conversion_score,
            "Conversion",
            ["checkout flow", "call-to-action", "payment options", "express checkout"],
        )
        explanations["trust"] = self._explain_score(
            scores.trust_score,
            "Trust",
            ["security badges", "reviews", "return policy", "contact information"],
        )
        explanations["content"] = self._explain_score(
            scores.content_score,
            "Content",
            ["product descriptions", "blog content", "buying guides", "FAQ"],
        )
        explanations["catalog"] = self._explain_score(
            scores.catalog_score,
            "Catalog",
            ["product organization", "collection structure", "filtering", "variants"],
        )
        explanations["ux"] = self._explain_score(
            scores.ux_score,
            "UX",
            ["navigation", "mobile experience", "page speed", "accessibility"],
        )
        explanations["technical"] = self._explain_score(
            scores.technical_score,
            "Technical",
            ["HTTPS", "broken links", "redirects", "core web vitals"],
        )

        return explanations

    def _explain_score(self, score: float, category: str, factors: list[str]) -> str:
        """Generate explanation for a score."""
        if score >= 90:
            return f"Excellent {category} - all key factors ({', '.join(factors[:3])}) are well optimized"
        elif score >= 70:
            return f"Good {category} - minor improvements possible in {', '.join(factors[:2])}"
        elif score >= 50:
            return f"Fair {category} - needs improvement in {', '.join(factors[:3])}"
        else:
            return f"Poor {category} - significant issues in {', '.join(factors[:3])}"
