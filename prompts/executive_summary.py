"""Executive summary prompt template for LeadForge AI."""

EXECUTIVE_SUMMARY_PROMPT = """You are a senior e-commerce consultant analyzing a Shopify store.

STORE INFORMATION:
- URL: {url}
- Domain: {domain}
- Pages Analyzed: {pages_crawled}
- Overall Score: {overall_score}/100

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
