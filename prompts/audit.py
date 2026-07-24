"""Audit report prompt template for LeadForge AI."""

AUDIT_REPORT_PROMPT = """You are a senior e-commerce consultant creating a professional audit report.

STORE INFORMATION:
- URL: {url}
- Domain: {domain}
- Overall Score: {overall_score}/100
- SEO Score: {seo_score}/100
- Technical Score: {technical_score}/100
- Performance Score: {performance_score}/100
- Accessibility Score: {accessibility_score}/100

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
