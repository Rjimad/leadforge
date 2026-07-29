"""Shopify-specific AI prompts.

Prompt templates for Gemini AI integration for Shopify-specific analysis.
"""

from __future__ import annotations

from typing import Any


def get_executive_summary_prompt(
    store_data: dict[str, Any],
    shopify_analysis: dict[str, Any],
) -> str:
    """Get executive summary prompt for Shopify analysis.

    Args:
        store_data: Store information.
        shopify_analysis: Shopify analysis results.

    Returns:
        Prompt string.
    """
    scores = shopify_analysis.get("scores", {})
    issues = shopify_analysis.get("verified_issues", [])
    opportunities = shopify_analysis.get("verified_opportunities", [])

    prompt = f"""You are a Shopify expert analyzing a Shopify store.

Store: {store_data.get('domain', 'Unknown')}
URL: {store_data.get('url', '')}

SCORES:
- SEO: {scores.get('seo_score', 0):.1f}/100
- Conversion: {scores.get('conversion_score', 0):.1f}/100
- Trust: {scores.get('trust_score', 0):.1f}/100
- Content: {scores.get('content_score', 0):.1f}/100
- Catalog: {scores.get('catalog_score', 0):.1f}/100
- UX: {scores.get('ux_score', 0):.1f}/100
- Technical: {scores.get('technical_score', 0):.1f}/100
- Overall: {scores.get('overall_opportunity_score', 0):.1f}/100

ISSUES FOUND: {len(issues)}
OPPORTUNITIES IDENTIFIED: {len(opportunities)}

TOP ISSUES:
"""
    for issue in issues[:5]:
        prompt += f"- [{issue.get('severity', 'unknown').upper()}] {issue.get('description', '')}\n"

    prompt += "\nTOP OPPORTUNITIES:\n"
    for opp in opportunities[:5]:
        prompt += f"- [{opp.get('priority', 'unknown').upper()}] {opp.get('description', '')}\n"

    prompt += """
Generate a concise executive summary (3-4 paragraphs) that:
1. Highlights the store's current state and key scores
2. Identifies the most critical issues that need immediate attention
3. Describes the biggest opportunities for growth
4. Provides a prioritized action plan

Do NOT estimate revenue gains or promise ranking improvements.
Focus on actionable insights backed by the evidence provided.
"""
    return prompt


def get_audit_report_prompt(
    store_data: dict[str, Any],
    shopify_analysis: dict[str, Any],
) -> str:
    """Get detailed audit report prompt for Shopify analysis.

    Args:
        store_data: Store information.
        shopify_analysis: Shopify analysis results.

    Returns:
        Prompt string.
    """
    scores = shopify_analysis.get("scores", {})
    issues = shopify_analysis.get("verified_issues", [])
    opportunities = shopify_analysis.get("verified_opportunities", [])
    quick_wins = shopify_analysis.get("quick_wins", [])
    high_impact = shopify_analysis.get("high_impact_improvements", [])

    prompt = f"""You are a Shopify expert creating a detailed audit report.

Store: {store_data.get('domain', 'Unknown')}
URL: {store_data.get('url', '')}

SCORES:
- SEO: {scores.get('seo_score', 0):.1f}/100
- Conversion: {scores.get('conversion_score', 0):.1f}/100
- Trust: {scores.get('trust_score', 0):.1f}/100
- Content: {scores.get('content_score', 0):.1f}/100
- Catalog: {scores.get('catalog_score', 0):.1f}/100
- UX: {scores.get('ux_score', 0):.1f}/100
- Technical: {scores.get('technical_score', 0):.1f}/100
- Overall: {scores.get('overall_opportunity_score', 0):.1f}/100

ISSUES ({len(issues)} total):
"""
    for issue in issues:
        prompt += f"- [{issue.get('severity', 'unknown').upper()}] {issue.get('description', '')}\n"
        prompt += f"  Evidence: {issue.get('evidence', '')}\n"
        prompt += f"  Recommendation: {issue.get('recommendation', '')}\n\n"

    prompt += f"\nOPPORTUNITIES ({len(opportunities)} total):\n"
    for opp in opportunities:
        prompt += f"- [{opp.get('priority', 'unknown').upper()}] {opp.get('description', '')}\n"
        prompt += f"  Recommendation: {opp.get('recommendation', '')}\n\n"

    prompt += f"\nQUICK WINS ({len(quick_wins)} total):\n"
    for qw in quick_wins:
        prompt += f"- {qw.get('issue', '')}: {qw.get('recommendation', '')}\n"

    prompt += f"\nHIGH IMPACT IMPROVEMENTS ({len(high_impact)} total):\n"
    for hi in high_impact:
        prompt += f"- {hi.get('improvement', '')}: {hi.get('reason', '')}\n"

    prompt += """
Create a detailed audit report with the following sections:
1. Executive Summary
2. Store Strengths
3. Verified Issues (grouped by category)
4. Verified Opportunities (grouped by type)
5. Quick Wins
6. High Impact Improvements
7. Priority Matrix
8. Implementation Roadmap

For each issue and opportunity:
- Explain WHY it matters
- Provide specific, actionable recommendations
- Include implementation difficulty (Easy/Medium/Hard)
- Do NOT estimate revenue gains or promise ranking improvements

Format in clean Markdown.
"""
    return prompt
