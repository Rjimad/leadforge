"""Markdown report generator for LeadForge AI."""

from __future__ import annotations

from typing import Any


class MarkdownReportGenerator:
    """Generates Markdown reports."""

    def generate(
        self,
        store_data: dict[str, Any],
        issues_data: list[dict[str, Any]],
        ai_content: dict[str, Any],
    ) -> str:
        """Generate Markdown report.

        Args:
            store_data: Store data.
            issues_data: Issues data.
            ai_content: AI-generated content.

        Returns:
            Markdown report string.
        """
        lines = []

        # Header
        lines.append(f"# Audit Report: {store_data.get('domain', 'Unknown')}")
        lines.append("")
        lines.append(f"**URL:** {store_data.get('url', 'Unknown')}")
        lines.append(f"**Generated:** {store_data.get('last_analyzed_at', 'Unknown')}")
        lines.append("")

        # Scores
        lines.append("## Scores")
        lines.append("")
        lines.append("| Category | Score |")
        lines.append("|----------|-------|")
        lines.append(f"| Overall | {store_data.get('overall_score', 'N/A')}/100 |")
        lines.append(f"| SEO | {store_data.get('seo_score', 'N/A')}/100 |")
        lines.append(f"| Technical | {store_data.get('technical_score', 'N/A')}/100 |")
        lines.append(f"| Performance | {store_data.get('performance_score', 'N/A')}/100 |")
        lines.append(f"| Accessibility | {store_data.get('accessibility_score', 'N/A')}/100 |")
        lines.append("")

        # Executive Summary
        if ai_content.get("executive_summary"):
            lines.append("## Executive Summary")
            lines.append("")
            lines.append(ai_content["executive_summary"])
            lines.append("")

        # Issues by severity
        lines.append("## Issues by Severity")
        lines.append("")

        for severity in ["critical", "high", "medium", "low", "info"]:
            severity_issues = [i for i in issues_data if i.get("severity") == severity]
            if severity_issues:
                lines.append(f"### {severity.upper()} ({len(severity_issues)})")
                lines.append("")
                for issue in severity_issues:
                    lines.append(f"#### {issue.get('title', 'Unknown')}")
                    lines.append("")
                    lines.append(f"- **Category:** {issue.get('category', 'Unknown')}")
                    lines.append(f"- **Page:** {issue.get('affected_url', 'Unknown')}")
                    lines.append(f"- **Confidence:** {issue.get('confidence', 0)}%")
                    lines.append(f"- **Opportunity Score:** {issue.get('opportunity_score', 0)}")
                    lines.append("")
                    lines.append(f"**Description:** {issue.get('description', '')}")
                    lines.append("")
                    if issue.get("evidence"):
                        lines.append(f"**Evidence:** {issue['evidence']}")
                        lines.append("")
                    lines.append(f"**Recommendation:** {issue.get('recommendation', '')}")
                    lines.append("")

        # Full Audit
        if ai_content.get("audit_report"):
            lines.append("## Full Audit Report")
            lines.append("")
            lines.append(ai_content["audit_report"])
            lines.append("")

        return "\n".join(lines)
