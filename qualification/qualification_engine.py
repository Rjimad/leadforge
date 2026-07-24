"""Qualification engine for LeadForge AI.

Calculates overall qualification scores for audited stores based on
multiple components including audit results, technical quality, SEO,
CRO, trust signals, and store completeness.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from qualification.buying_signals import BuyingSignalDetector
from qualification.contact_readiness import ContactReadinessAssessor
from qualification.models import (
    BuyingSignal,
    ContactReadiness,
    OutreachContext,
    PainScore,
    PriorityAssessment,
    QualifiedLead,
    QualificationComponent,
    QualificationScore,
)
from qualification.outreach_context import OutreachContextGenerator
from qualification.pain_score import PainScoreCalculator
from qualification.priority_engine import PriorityEngine


class QualificationEngine:
    """Calculates qualification scores for audited stores."""

    # Component weights for overall score
    COMPONENT_WEIGHTS = {
        "audit_opportunity": 0.20,
        "high_impact_issues": 0.10,
        "quick_wins": 0.10,
        "technical_quality": 0.15,
        "seo_quality": 0.15,
        "cro_quality": 0.10,
        "trust_signals": 0.10,
        "store_completeness": 0.05,
        "theme_modernity": 0.05,
    }

    # Quick win criteria (easy fixes with high impact)
    QUICK_WIN_CRITERIA = {
        "fix_difficulty": "easy",
        "min_opportunity_score": 50.0,
        "max_effort": "low",
    }

    def __init__(self) -> None:
        """Initialize qualification engine."""
        self.signal_detector = BuyingSignalDetector()
        self.pain_calculator = PainScoreCalculator()
        self.priority_engine = PriorityEngine()
        self.contact_assessor = ContactReadinessAssessor()
        self.outreach_generator = OutreachContextGenerator()

    def qualify_lead(
        self,
        lead_id: str,
        domain: str,
        store_name: str,
        store_data: dict[str, Any],
        issues: list[dict[str, Any]],
        pages: list[dict[str, Any]] | None = None,
        theme_data: dict[str, Any] | None = None,
    ) -> QualifiedLead:
        """Qualify a lead based on audit results.

        Args:
            lead_id: Lead identifier.
            domain: Store domain.
            store_name: Store name.
            store_data: Store metadata and scores.
            issues: List of audit issues.
            pages: Optional list of crawled pages.
            theme_data: Optional theme detection data.

        Returns:
            Fully QualifiedLead with all assessments.
        """
        # Calculate qualification score
        qualification_score = self._calculate_qualification_score(
            store_data, issues, theme_data
        )

        # Detect buying signals
        buying_signals = self.signal_detector.detect_signals(
            store_data, issues, pages, theme_data
        )

        # Calculate pain score
        pain_score = self.pain_calculator.calculate_pain_score(
            issues, store_data, buying_signals
        )

        # Assess contact readiness
        contact_readiness = self.contact_assessor.assess_readiness(store_data, pages)

        # Calculate priority
        priority = self.priority_engine.calculate_priority(
            qualification_score=qualification_score.overall_score,
            pain_level=pain_score.level.value,
            buying_signals=buying_signals,
            contact_readiness=contact_readiness.readiness_score,
            store_data=store_data,
            issues=issues,
        )

        # Generate outreach context
        outreach_context = self.outreach_generator.generate_outreach_context(
            store_data, issues, buying_signals, qualification_score.overall_score
        )

        # Generate audit summary
        audit_summary = self._generate_audit_summary(
            store_data, issues, qualification_score, pain_score, buying_signals
        )

        return QualifiedLead(
            lead_id=lead_id,
            domain=domain,
            store_name=store_name,
            qualification_score=qualification_score,
            pain_score=pain_score,
            priority=priority,
            buying_signals=buying_signals,
            contact_readiness=contact_readiness,
            outreach_context=outreach_context,
            audit_summary=audit_summary,
            qualified_at=datetime.now().isoformat(),
        )

    def _calculate_qualification_score(
        self,
        store_data: dict[str, Any],
        issues: list[dict[str, Any]],
        theme_data: dict[str, Any] | None,
    ) -> QualificationScore:
        """Calculate overall qualification score.

        Args:
            store_data: Store metadata and scores.
            issues: List of audit issues.
            theme_data: Optional theme detection data.

        Returns:
            QualificationScore with all components.
        """
        components = []

        # 1. Audit Opportunity Score (0-100)
        audit_opportunity = self._score_audit_opportunity(issues)
        components.append(QualificationComponent(
            name="Audit Opportunity Score",
            score=audit_opportunity,
            max_score=100.0,
            explanation=self._explain_audit_opportunity(issues, audit_opportunity),
            evidence=self._get_audit_evidence(issues),
        ))

        # 2. High-Impact Issues (0-100)
        high_impact_score, high_impact_count = self._score_high_impact_issues(issues)
        components.append(QualificationComponent(
            name="High-Impact Issues",
            score=high_impact_score,
            max_score=100.0,
            explanation=f"{high_impact_count} high-impact issues found. "
                        f"More issues = higher opportunity for services.",
            evidence=[f"{high_impact_count} critical/high severity issues"],
        ))

        # 3. Quick Wins (0-100)
        quick_wins_score, quick_wins_count = self._score_quick_wins(issues)
        components.append(QualificationComponent(
            name="Quick Wins",
            score=quick_wins_score,
            max_score=100.0,
            explanation=f"{quick_wins_count} quick wins identified. "
                        f"Easy fixes with good ROI increase lead attractiveness.",
            evidence=[f"{quick_wins_count} easy-to-fix issues with high impact"],
        ))

        # 4. Technical Quality (0-100)
        technical_quality = self._score_technical_quality(store_data, issues)
        components.append(QualificationComponent(
            name="Technical Quality",
            score=technical_quality,
            max_score=100.0,
            explanation=self._explain_technical_quality(store_data, issues, technical_quality),
            evidence=self._get_technical_evidence(issues),
        ))

        # 5. SEO Quality (0-100)
        seo_quality = self._score_seo_quality(store_data, issues)
        components.append(QualificationComponent(
            name="SEO Quality",
            score=seo_quality,
            max_score=100.0,
            explanation=self._explain_seo_quality(store_data, issues, seo_quality),
            evidence=self._get_seo_evidence(issues),
        ))

        # 6. CRO Quality (0-100)
        cro_quality = self._score_cro_quality(store_data, issues)
        components.append(QualificationComponent(
            name="CRO Quality",
            score=cro_quality,
            max_score=100.0,
            explanation=self._explain_cro_quality(store_data, issues, cro_quality),
            evidence=self._get_cro_evidence(issues),
        ))

        # 7. Trust Signals (0-100)
        trust_signals = self._score_trust_signals(store_data, issues)
        components.append(QualificationComponent(
            name="Trust Signals",
            score=trust_signals,
            max_score=100.0,
            explanation=self._explain_trust_signals(store_data, issues, trust_signals),
            evidence=self._get_trust_evidence(issues),
        ))

        # 8. Store Completeness (0-100)
        store_completeness = self._score_store_completeness(store_data, issues)
        components.append(QualificationComponent(
            name="Store Completeness",
            score=store_completeness,
            max_score=100.0,
            explanation=self._explain_store_completeness(store_data, issues, store_completeness),
            evidence=self._get_completeness_evidence(issues),
        ))

        # 9. Theme Modernity (0-100)
        theme_modernity = self._score_theme_modernity(theme_data)
        components.append(QualificationComponent(
            name="Theme Modernity",
            score=theme_modernity,
            max_score=100.0,
            explanation=self._explain_theme_modernity(theme_data, theme_modernity),
            evidence=self._get_theme_evidence(theme_data),
        ))

        # 10. Recently Updated (bonus)
        recently_updated = self._check_recently_updated(store_data, issues, theme_data)

        # Calculate weighted overall score
        overall_score = sum(
            component.score * self.COMPONENT_WEIGHTS.get(component.name.lower().replace(" ", "_"), 0.1)
            for component in components
        )
        overall_score = min(100.0, max(0.0, overall_score))

        # Generate explanation
        explanation = self._generate_qualification_explanation(
            overall_score, components, high_impact_count, quick_wins_count
        )

        return QualificationScore(
            overall_score=overall_score,
            components=components,
            audit_opportunity_score=audit_opportunity,
            high_impact_issues_count=high_impact_count,
            quick_wins_count=quick_wins_count,
            technical_quality=technical_quality,
            seo_quality=seo_quality,
            cro_quality=cro_quality,
            trust_signals=trust_signals,
            store_completeness=store_completeness,
            theme_modernity=theme_modernity,
            recently_updated=recently_updated,
            explanation=explanation,
        )

    def _score_audit_opportunity(self, issues: list[dict[str, Any]]) -> float:
        """Score audit opportunity based on issues."""
        if not issues:
            return 0.0

        # Average opportunity score of all issues
        avg_opportunity = sum(i.get("opportunity_score", 0) for i in issues) / len(issues)
        return min(avg_opportunity, 100.0)

    def _score_high_impact_issues(self, issues: list[dict[str, Any]]) -> tuple[float, int]:
        """Score high-impact issues."""
        high_impact = [i for i in issues if i.get("severity") in ("critical", "high")]
        count = len(high_impact)

        if count == 0:
            return 0.0, 0

        # Score based on count and severity
        score = min(count * 15.0, 100.0)
        return score, count

    def _score_quick_wins(self, issues: list[dict[str, Any]]) -> tuple[float, int]:
        """Score quick wins."""
        quick_wins = [
            i for i in issues
            if i.get("fix_difficulty") == "easy"
            and i.get("opportunity_score", 0) >= 50.0
        ]
        count = len(quick_wins)

        if count == 0:
            return 0.0, 0

        score = min(count * 20.0, 100.0)
        return score, count

    def _score_technical_quality(self, store_data: dict[str, Any], issues: list[dict[str, Any]]) -> float:
        """Score technical quality."""
        technical_score = store_data.get("technical_score")
        if technical_score is not None:
            return technical_score

        # Fallback: calculate from issues
        tech_issues = [i for i in issues if i.get("category") == "technical"]
        if not tech_issues:
            return 80.0  # Assume good if no tech issues

        avg_opportunity = sum(i.get("opportunity_score", 0) for i in tech_issues) / len(tech_issues)
        return max(0.0, 100.0 - avg_opportunity)

    def _score_seo_quality(self, store_data: dict[str, Any], issues: list[dict[str, Any]]) -> float:
        """Score SEO quality."""
        seo_score = store_data.get("seo_score")
        if seo_score is not None:
            return seo_score

        seo_issues = [i for i in issues if i.get("category") == "seo"]
        if not seo_issues:
            return 80.0

        avg_opportunity = sum(i.get("opportunity_score", 0) for i in seo_issues) / len(seo_issues)
        return max(0.0, 100.0 - avg_opportunity)

    def _score_cro_quality(self, store_data: dict[str, Any], issues: list[dict[str, Any]]) -> float:
        """Score CRO (Conversion Rate Optimization) quality."""
        # CRO is derived from product, checkout, and collection issues
        cro_categories = {"product", "checkout", "collection", "homepage"}
        cro_issues = [i for i in issues if i.get("category") in cro_categories]

        if not cro_issues:
            return 75.0

        avg_opportunity = sum(i.get("opportunity_score", 0) for i in cro_issues) / len(cro_issues)
        return max(0.0, 100.0 - avg_opportunity)

    def _score_trust_signals(self, store_data: dict[str, Any], issues: list[dict[str, Any]]) -> float:
        """Score trust signals."""
        trust_issues = [i for i in issues if i.get("category") == "trust"]

        if not trust_issues:
            return 85.0

        # Each trust issue reduces score
        penalty = len(trust_issues) * 10.0
        return max(0.0, 100.0 - penalty)

    def _score_store_completeness(self, store_data: dict[str, Any], issues: list[dict[str, Any]]) -> float:
        """Score store completeness."""
        # Check for missing essential pages
        completeness_issues = [
            i for i in issues
            if "missing" in i.get("title", "").lower()
            or "not found" in i.get("description", "").lower()
        ]

        if not completeness_issues:
            return 90.0

        penalty = len(completeness_issues) * 8.0
        return max(0.0, 100.0 - penalty)

    def _score_theme_modernity(self, theme_data: dict[str, Any] | None) -> float:
        """Score theme modernity."""
        if not theme_data:
            return 50.0  # Unknown

        if theme_data.get("is_os_2_0"):
            return 90.0

        if theme_data.get("theme_name"):
            return 70.0

        return 50.0

    def _check_recently_updated(
        self, store_data: dict[str, Any], issues: list[dict[str, Any]], theme_data: dict[str, Any] | None
    ) -> bool:
        """Check if store appears recently updated."""
        # OS 2.0 theme suggests recent update
        if theme_data and theme_data.get("is_os_2_0"):
            return True

        # Low issue count might suggest new store
        if len(issues) < 5:
            return True

        return False

    def _explain_audit_opportunity(self, issues: list[dict[str, Any]], score: float) -> str:
        """Explain audit opportunity score."""
        if not issues:
            return "No issues found - limited opportunity for services."

        if score >= 70:
            return "High audit opportunity score. Store has many issues with high opportunity scores, indicating strong potential for service delivery."
        elif score >= 40:
            return "Moderate audit opportunity score. Store has several issues that could benefit from optimization services."
        else:
            return "Low audit opportunity score. Store has few or low-impact issues."

    def _explain_technical_quality(
        self, store_data: dict[str, Any], issues: list[dict[str, Any]], score: float
    ) -> str:
        """Explain technical quality score."""
        tech_issues = [i for i in issues if i.get("category") == "technical"]
        if not tech_issues:
            return "No technical issues detected. Store appears technically sound."

        critical_tech = [i for i in tech_issues if i.get("severity") == "critical"]
        if critical_tech:
            return f"Store has {len(critical_tech)} critical technical issues requiring immediate attention."

        return f"Store has {len(tech_issues)} technical issues that need addressing."

    def _explain_seo_quality(
        self, store_data: dict[str, Any], issues: list[dict[str, Any]], score: float
    ) -> str:
        """Explain SEO quality score."""
        seo_issues = [i for i in issues if i.get("category") == "seo"]
        if not seo_issues:
            return "No SEO issues detected. Store appears well-optimized for search."

        high_seo = [i for i in seo_issues if i.get("severity") in ("critical", "high")]
        if high_seo:
            return f"Store has {len(high_seo)} high-severity SEO issues affecting search visibility."

        return f"Store has {len(seo_issues)} SEO issues that could be improved."

    def _explain_cro_quality(
        self, store_data: dict[str, Any], issues: list[dict[str, Any]], score: float
    ) -> str:
        """Explain CRO quality score."""
        cro_categories = {"product", "checkout", "collection", "homepage"}
        cro_issues = [i for i in issues if i.get("category") in cro_categories]

        if not cro_issues:
            return "No conversion issues detected. Store appears optimized for conversions."

        return f"Store has {len(cro_issues)} conversion-related issues that may be impacting sales."

    def _explain_trust_signals(
        self, store_data: dict[str, Any], issues: list[dict[str, Any]], score: float
    ) -> str:
        """Explain trust signals score."""
        trust_issues = [i for i in issues if i.get("category") == "trust"]
        if not trust_issues:
            return "Good trust signals detected. Store appears credible."

        return f"Store has {len(trust_issues)} trust-related issues that may affect customer confidence."

    def _explain_store_completeness(
        self, store_data: dict[str, Any], issues: list[dict[str, Any]], score: float
    ) -> str:
        """Explain store completeness score."""
        completeness_issues = [
            i for i in issues
            if "missing" in i.get("title", "").lower()
        ]

        if not completeness_issues:
            return "Store appears complete with all essential pages present."

        return f"Store is missing {len(completeness_issues)} essential pages or elements."

    def _explain_theme_modernity(
        self, theme_data: dict[str, Any] | None, score: float
    ) -> str:
        """Explain theme modernity score."""
        if not theme_data:
            return "Theme information not available."

        if theme_data.get("is_os_2_0"):
            return "Store uses modern Shopify OS 2.0 theme architecture."

        if theme_data.get("theme_name"):
            return f"Store uses {theme_data.get('theme_name')} theme."

        return "Theme could not be determined."

    def _get_audit_evidence(self, issues: list[dict[str, Any]]) -> list[str]:
        """Get audit evidence."""
        if not issues:
            return ["No issues found during audit"]

        evidence = [f"Total issues found: {len(issues)}"]
        severity_counts: dict[str, int] = {}
        for issue in issues:
            sev = issue.get("severity", "info")
            severity_counts[sev] = severity_counts.get(sev, 0) + 1

        for sev, count in sorted(severity_counts.items()):
            evidence.append(f"{count} {sev} issues")

        return evidence

    def _get_technical_evidence(self, issues: list[dict[str, Any]]) -> list[str]:
        """Get technical evidence."""
        tech_issues = [i for i in issues if i.get("category") == "technical"]
        if not tech_issues:
            return ["No technical issues detected"]

        return [i.get("title", "") for i in tech_issues[:5]]

    def _get_seo_evidence(self, issues: list[dict[str, Any]]) -> list[str]:
        """Get SEO evidence."""
        seo_issues = [i for i in issues if i.get("category") == "seo"]
        if not seo_issues:
            return ["No SEO issues detected"]

        return [i.get("title", "") for i in seo_issues[:5]]

    def _get_cro_evidence(self, issues: list[dict[str, Any]]) -> list[str]:
        """Get CRO evidence."""
        cro_categories = {"product", "checkout", "collection", "homepage"}
        cro_issues = [i for i in issues if i.get("category") in cro_categories]
        if not cro_issues:
            return ["No conversion issues detected"]

        return [i.get("title", "") for i in cro_issues[:5]]

    def _get_trust_evidence(self, issues: list[dict[str, Any]]) -> list[str]:
        """Get trust evidence."""
        trust_issues = [i for i in issues if i.get("category") == "trust"]
        if not trust_issues:
            return ["Good trust signals detected"]

        return [i.get("title", "") for i in trust_issues[:5]]

    def _get_completeness_evidence(self, issues: list[dict[str, Any]]) -> list[str]:
        """Get completeness evidence."""
        completeness_issues = [
            i for i in issues
            if "missing" in i.get("title", "").lower()
        ]
        if not completeness_issues:
            return ["All essential pages present"]

        return [i.get("title", "") for i in completeness_issues[:5]]

    def _get_theme_evidence(self, theme_data: dict[str, Any] | None) -> list[str]:
        """Get theme evidence."""
        if not theme_data:
            return ["Theme data not available"]

        evidence = []
        if theme_data.get("theme_name"):
            evidence.append(f"Theme: {theme_data['theme_name']}")
        if theme_data.get("is_os_2_0"):
            evidence.append("OS 2.0 compatible")
        if theme_data.get("theme_version"):
            evidence.append(f"Version: {theme_data['theme_version']}")

        return evidence or ["Theme could not be determined"]

    def _generate_qualification_explanation(
        self,
        overall_score: float,
        components: list[QualificationComponent],
        high_impact_count: int,
        quick_wins_count: int,
    ) -> str:
        """Generate overall qualification explanation."""
        if overall_score >= 80:
            base = f"Excellent qualification score ({overall_score:.1f}/100). "
        elif overall_score >= 60:
            base = f"Good qualification score ({overall_score:.1f}/100). "
        elif overall_score >= 40:
            base = f"Moderate qualification score ({overall_score:.1f}/100). "
        else:
            base = f"Low qualification score ({overall_score:.1f}/100). "

        details = []
        if high_impact_count > 0:
            details.append(f"{high_impact_count} high-impact issues")
        if quick_wins_count > 0:
            details.append(f"{quick_wins_count} quick wins")

        if details:
            base += "Store has " + ", ".join(details) + " indicating strong service potential."

        return base

    def _generate_audit_summary(
        self,
        store_data: dict[str, Any],
        issues: list[dict[str, Any]],
        qualification_score: QualificationScore,
        pain_score: PainScore,
        buying_signals: list[BuyingSignal],
    ) -> str:
        """Generate concise audit summary."""
        parts = []

        # Store info
        domain = store_data.get("domain", "unknown")
        parts.append(f"Audit of {domain}")

        # Issue summary
        total_issues = len(issues)
        parts.append(f"found {total_issues} issues")

        # Severity breakdown
        severity_counts: dict[str, int] = {}
        for issue in issues:
            sev = issue.get("severity", "info")
            severity_counts[sev] = severity_counts.get(sev, 0) + 1

        if severity_counts:
            parts.append("(" + ", ".join(f"{count} {sev}" for sev, count in severity_counts.items()) + ")")

        # Qualification
        parts.append(f"Qualification score: {qualification_score.overall_score:.1f}/100")

        # Pain
        parts.append(f"Pain level: {pain_score.level.value}")

        # Signals
        if buying_signals:
            parts.append(f"{len(buying_signals)} buying signals detected")

        return ". ".join(parts) + "."
