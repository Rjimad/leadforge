"""Outreach context generation for LeadForge AI.

Generates structured outreach context based on verified audit evidence.
No marketing fluff - everything references verified audit findings.
"""

from __future__ import annotations

from typing import Any

from qualification.models import OutreachContext


class OutreachContextGenerator:
    """Generates outreach context from audit data."""

    # Templates for outreach content
    OPENING_TEMPLATES = [
        "I analyzed {domain} and found {issue_count} issues that could be impacting your sales.",
        "Your store at {domain} has {issue_count} optimization opportunities we can help with.",
        "I reviewed {domain} and identified {issue_count} areas for improvement.",
        "The audit of {domain} revealed {issue_count} issues affecting your conversion rate.",
    ]

    VALUE_PROPOSITIONS = [
        "We specialize in fixing {issues} for Shopify stores like yours.",
        "Our team can resolve {issues} to help you recover lost revenue.",
        "We've helped similar stores fix {issues} and increase their conversion rates.",
        "Let us handle {issues} so you can focus on growing your business.",
    ]

    SUBJECT_LINE_TEMPLATES = [
        "Quick question about {domain}",
        "Found {issue_count} issues on {domain}",
        "Opportunity for {domain}",
        "Audit results for {domain}",
        "How to fix {top_issue} on {domain}",
    ]

    FOLLOW_UP_ANGLES = [
        "Share a case study of a similar store that fixed similar issues",
        "Offer a free 15-minute consultation to discuss the findings",
        "Provide a prioritized action plan for the top 3 issues",
        "Send before/after screenshots of similar fixes",
    ]

    def __init__(self) -> None:
        """Initialize outreach context generator."""
        pass

    def generate_outreach_context(
        self,
        store_data: dict[str, Any],
        issues: list[dict[str, Any]],
        buying_signals: list[Any] | None = None,
        qualification_score: float = 0.0,
    ) -> OutreachContext:
        """Generate outreach context for a lead.

        Args:
            store_data: Store metadata.
            issues: List of audit issues.
            buying_signals: Optional list of buying signals.
            qualification_score: Overall qualification score.

        Returns:
            OutreachContext with all outreach materials.
        """
        domain = store_data.get("domain", "your store")

        # Get top issues (sorted by opportunity score)
        sorted_issues = sorted(
            issues,
            key=lambda x: x.get("opportunity_score", 0),
            reverse=True,
        )
        top_issues = sorted_issues[:5]

        # Get top strengths (issues with low opportunity scores or positive findings)
        strengths = self._identify_strengths(issues, store_data)
        top_strengths = strengths[:3]

        # Generate opening sentence
        best_opening = self._generate_opening_sentence(domain, top_issues)

        # Generate value proposition
        best_value_prop = self._generate_value_proposition(top_issues, domain)

        # Generate subject lines
        subject_lines = self._generate_subject_lines(domain, top_issues)

        # Generate follow-up angle
        follow_up_angle = self._generate_follow_up_angle(top_issues, buying_signals)

        return OutreachContext(
            top_issues=top_issues,
            top_strengths=top_strengths,
            best_opening_sentence=best_opening,
            best_value_proposition=best_value_prop,
            suggested_subject_lines=subject_lines,
            recommended_follow_up_angle=follow_up_angle,
            raw_data={
                "total_issues": len(issues),
                "qualification_score": qualification_score,
                "domain": domain,
            },
        )

    def _identify_strengths(
        self, issues: list[dict[str, Any]], store_data: dict[str, Any]
    ) -> list[dict[str, Any]]:
        """Identify store strengths from audit data."""
        strengths = []

        # Check for positive indicators in store data
        overall_score = store_data.get("overall_score")
        if overall_score and overall_score >= 70:
            strengths.append({
                "type": "overall_health",
                "description": f"Good overall store health score ({overall_score:.1f}/100)",
                "evidence": f"Overall score: {overall_score:.1f}/100",
            })

        # Check for specific category strengths
        category_scores = {
            "seo": store_data.get("seo_score"),
            "technical": store_data.get("technical_score"),
            "performance": store_data.get("performance_score"),
            "accessibility": store_data.get("accessibility_score"),
        }

        for category, score in category_scores.items():
            if score and score >= 75:
                strengths.append({
                    "type": f"{category}_strength",
                    "description": f"Strong {category} score ({score:.1f}/100)",
                    "evidence": f"{category.capitalize()} score: {score:.1f}/100",
                })

        # Check for low-issue categories
        category_issue_counts: dict[str, int] = {}
        for issue in issues:
            cat = issue.get("category", "unknown")
            category_issue_counts[cat] = category_issue_counts.get(cat, 0) + 1

        for category, count in category_issue_counts.items():
            if count == 0:
                strengths.append({
                    "type": f"{category}_clean",
                    "description": f"No {category} issues detected",
                    "evidence": f"0 {category} issues found",
                })

        # Check for theme modernity
        if store_data.get("theme_modern") or store_data.get("is_os_2_0"):
            strengths.append({
                "type": "modern_theme",
                "description": "Store uses modern Shopify OS 2.0 theme",
                "evidence": "OS 2.0 theme detected",
            })

        return strengths

    def _generate_opening_sentence(self, domain: str, top_issues: list[dict[str, Any]]) -> str:
        """Generate best opening sentence."""
        issue_count = len(top_issues)
        if issue_count == 0:
            return f"I analyzed {domain} and found several optimization opportunities."

        top_issue = top_issues[0]
        issue_type = top_issue.get("category", "optimization")
        severity = top_issue.get("severity", "moderate")

        templates = [
            f"I analyzed {domain} and found {issue_count} issues, including a {severity} {issue_type} problem that's likely impacting your sales.",
            f"Your store at {domain} has {issue_count} optimization opportunities, with a critical {issue_type} issue standing out.",
            f"I reviewed {domain} and identified {issue_count} areas for improvement, starting with {issue_type}.",
        ]

        # Select template based on severity
        if severity == "critical":
            return templates[0]
        elif severity == "high":
            return templates[1]
        else:
            return templates[2]

    def _generate_value_proposition(self, top_issues: list[dict[str, Any]], domain: str) -> str:
        """Generate best value proposition."""
        if not top_issues:
            return "We can help optimize your store for better performance and conversions."

        # Summarize top issues
        issue_categories = [i.get("category", "optimization") for i in top_issues[:3]]
        unique_categories = list(dict.fromkeys(issue_categories))  # Preserve order, remove duplicates

        if len(unique_categories) == 1:
            issues_text = f"{unique_categories[0]} issues"
        elif len(unique_categories) == 2:
            issues_text = f"{unique_categories[0]} and {unique_categories[1]} issues"
        else:
            issues_text = f"{', '.join(unique_categories[:-1])}, and {unique_categories[-1]} issues"

        templates = [
            f"We specialize in fixing {issues_text} for Shopify stores like {domain}.",
            f"Our team can resolve {issues_text} to help you recover lost revenue from {domain}.",
            f"We've helped similar stores fix {issues_text} and increase their conversion rates.",
        ]

        return templates[0]

    def _generate_subject_lines(self, domain: str, top_issues: list[dict[str, Any]]) -> list[str]:
        """Generate suggested subject lines."""
        subject_lines = []

        issue_count = len(top_issues)
        top_issue = top_issues[0] if top_issues else None

        # Basic subject lines
        subject_lines.append(f"Quick question about {domain}")
        subject_lines.append(f"Found {issue_count} issues on {domain}")

        if top_issue:
            issue_title = top_issue.get("title", "optimization")
            # Simplify the issue title for subject line
            simple_title = issue_title.split(":")[0].split("-")[0].strip()
            subject_lines.append(f"How to fix {simple_title} on {domain}")
            subject_lines.append(f"Opportunity for {domain}: {simple_title}")

        subject_lines.append(f"Audit results for {domain}")

        return subject_lines[:5]  # Return top 5

    def _generate_follow_up_angle(
        self, top_issues: list[dict[str, Any]], buying_signals: list[Any] | None
    ) -> str:
        """Generate recommended follow-up angle."""
        if not top_issues:
            return "Share general optimization tips and case studies"

        # Select follow-up based on top issue
        top_issue = top_issues[0]
        category = top_issue.get("category", "general")
        severity = top_issue.get("severity", "medium")

        if severity == "critical":
            return "Share a case study of a similar store that fixed similar critical issues and saw immediate results"
        elif category == "seo":
            return "Provide a prioritized SEO action plan with expected traffic impact"
        elif category == "technical":
            return "Offer a technical health check and performance benchmark report"
        elif category == "product":
            return "Share product page optimization examples and conversion lift data"
        else:
            return "Offer a free 15-minute consultation to discuss the findings and create an action plan"
