"""Prompt templates for LeadForge AI.

Contains all prompt templates for Gemini AI.
"""

from __future__ import annotations

from typing import Any


class PromptTemplates:
    """Prompt templates for various AI tasks."""

    @staticmethod
    def executive_summary(store_data: dict[str, Any], issues: list[dict[str, Any]]) -> str:
        """Generate executive summary prompt.

        Args:
            store_data: Store information.
            issues: List of issues found.

        Returns:
            Prompt string.
        """
        issues_summary = "\n".join([
            f"- [{issue.get('severity', 'unknown').upper()}] {issue.get('title', 'Unknown')}: "
            f"{issue.get('description', '')[:100]}..."
            for issue in issues[:20]  # Limit to top 20
        ])

        return f"""You are a senior e-commerce consultant analyzing a Shopify store.

STORE INFORMATION:
- URL: {store_data.get('url', 'Unknown')}
- Domain: {store_data.get('domain', 'Unknown')}
- Pages Analyzed: {store_data.get('pages_crawled', 0)}
- Overall Score: {store_data.get('overall_score', 'N/A')}/100

TOP ISSUES FOUND:
{issues_summary}

TASK:
Write a concise executive summary (3-5 paragraphs) that:
1. Provides an overview of the store's current state
2. Highlights the most critical issues
3. Quantifies the business impact
4. Recommends immediate actions

Be specific, data-driven, and professional. Never guess - only report on verified findings.
If something cannot be verified, state "Unable to verify" instead of guessing.
"""

    @staticmethod
    def audit_report(store_data: dict[str, Any], issues: list[dict[str, Any]]) -> str:
        """Generate audit report prompt.

        Args:
            store_data: Store information.
            issues: List of issues found.

        Returns:
            Prompt string.
        """
        issues_json = json.dumps(issues, indent=2)

        return f"""You are a senior e-commerce consultant creating a professional audit report.

STORE INFORMATION:
- URL: {store_data.get('url', 'Unknown')}
- Domain: {store_data.get('domain', 'Unknown')}
- Overall Score: {store_data.get('overall_score', 'N/A')}/100
- SEO Score: {store_data.get('seo_score', 'N/A')}/100
- Technical Score: {store_data.get('technical_score', 'N/A')}/100
- Performance Score: {store_data.get('performance_score', 'N/A')}/100
- Accessibility Score: {store_data.get('accessibility_score', 'N/A')}/100

ISSUES DATA (JSON):
{issues_json}

TASK:
Create a professional audit report with the following sections:

1. EXECUTIVE SUMMARY
   - Brief overview of findings
   - Key metrics and scores

2. CRITICAL ISSUES
   - List all critical severity issues with:
     * Affected page
     * Evidence
     * Business impact
     * Recommendation

3. HIGH PRIORITY ISSUES
   - List all high severity issues

4. MEDIUM PRIORITY ISSUES
   - List all medium severity issues

5. LOW PRIORITY ISSUES
   - List all low severity issues

6. RECOMMENDATIONS
   - Prioritized action items
   - Estimated effort for each

FORMAT:
Use Markdown formatting. Be specific and actionable.
Never guess - only report on verified findings.
If something cannot be verified, state "Unable to verify" instead of guessing.
"""

    @staticmethod
    def outreach_email(
        store_data: dict[str, Any],
        issues: list[dict[str, Any]],
        recipient_name: str | None = None,
    ) -> str:
        """Generate outreach email prompt.

        Args:
            store_data: Store information.
            issues: List of issues found.
            recipient_name: Recipient name.

        Returns:
            Prompt string.
        """
        top_issues = sorted(issues, key=lambda x: x.get("opportunity_score", 0), reverse=True)[:5]
        issues_text = "\n".join([
            f"- {issue.get('title', 'Unknown')}: {issue.get('description', '')[:100]}..."
            for issue in top_issues
        ])

        recipient = recipient_name or "Store Owner"

        return f"""You are a professional e-commerce consultant writing a personalized cold outreach email.

STORE INFORMATION:
- URL: {store_data.get('url', 'Unknown')}
- Domain: {store_data.get('domain', 'Unknown')}
- Overall Score: {store_data.get('overall_score', 'N/A')}/100

TOP OPPORTUNITIES:
{issues_text}

TASK:
Write a personalized cold outreach email to {recipient} that:
1. Has an attention-grabbing subject line
2. Mentions specific, verified issues (not generic)
3. Explains the business impact
4. Offers a clear next step
5. Is concise (under 200 words)
6. Is professional but not pushy

FORMAT:
Subject: [subject line]

[email body]

Never guess - only mention verified findings.
If something cannot be verified, do not mention it.
"""

    @staticmethod
    def linkedin_message(
        store_data: dict[str, Any],
        issues: list[dict[str, Any]],
        recipient_name: str | None = None,
    ) -> str:
        """Generate LinkedIn message prompt.

        Args:
            store_data: Store information.
            issues: List of issues found.
            recipient_name: Recipient name.

        Returns:
            Prompt string.
        """
        top_issues = sorted(issues, key=lambda x: x.get("opportunity_score", 0), reverse=True)[:3]
        issues_text = "\n".join([
            f"- {issue.get('title', 'Unknown')}"
            for issue in top_issues
        ])

        recipient = recipient_name or "there"

        return f"""You are a professional e-commerce consultant writing a LinkedIn message.

STORE INFORMATION:
- URL: {store_data.get('url', 'Unknown')}
- Domain: {store_data.get('domain', 'Unknown')}

TOP OPPORTUNITIES:
{issues_text}

TASK:
Write a concise LinkedIn message to {recipient} that:
1. Is personalized to their store
2. Mentions 1-2 specific opportunities
3. Offers value without being pushy
4. Ends with a clear call-to-action
5. Is under 300 characters (LinkedIn message limit)

FORMAT:
[message body]

Never guess - only mention verified findings.
"""


import json
