"""Outreach prompt templates for LeadForge AI."""

OUTREACH_EMAIL_PROMPT = """You are a professional e-commerce consultant writing a personalized cold outreach email.

STORE INFORMATION:
- URL: {url}
- Domain: {domain}
- Overall Score: {overall_score}/100

TOP OPPORTUNITIES:
{issues_text}

TASK:
Write a personalized cold outreach email to {recipient_name} that:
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

LINKEDIN_MESSAGE_PROMPT = """You are a professional e-commerce consultant writing a LinkedIn message.

STORE INFORMATION:
- URL: {url}
- Domain: {domain}

TOP OPPORTUNITIES:
{issues_text}

TASK:
Write a concise LinkedIn message to {recipient_name} that:
1. Is personalized to their store
2. Mentions 1-2 specific opportunities
3. Offers value without being pushy
4. Ends with a clear call-to-action
5. Is under 300 characters (LinkedIn message limit)

FORMAT:
[message body]

Never guess - only mention verified findings.
"""
