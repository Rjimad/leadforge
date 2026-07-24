"""Structured output parsing for LeadForge AI.

Handles parsing and validation of AI-generated structured output.
"""

from __future__ import annotations

import json
from typing import Any

from pydantic import BaseModel, Field
from utils.logging_config import get_logger

logger = get_logger(__name__)


class ExecutiveSummaryOutput(BaseModel):
    """Structured output for executive summary."""

    overview: str = Field(description="Brief overview of the store's current state")
    critical_issues: list[str] = Field(description="List of critical issues")
    business_impact: str = Field(description="Quantified business impact")
    immediate_actions: list[str] = Field(description="Recommended immediate actions")


class AuditReportOutput(BaseModel):
    """Structured output for audit report."""

    executive_summary: str = Field(description="Executive summary")
    critical_issues: list[dict[str, Any]] = Field(description="Critical issues")
    high_priority_issues: list[dict[str, Any]] = Field(description="High priority issues")
    medium_priority_issues: list[dict[str, Any]] = Field(description="Medium priority issues")
    low_priority_issues: list[dict[str, Any]] = Field(description="Low priority issues")
    recommendations: list[dict[str, Any]] = Field(description="Prioritized recommendations")


class OutreachEmailOutput(BaseModel):
    """Structured output for outreach email."""

    subject: str = Field(description="Email subject line")
    body: str = Field(description="Email body")
    personalization_notes: str = Field(description="Notes on personalization")


class StructuredOutputParser:
    """Parser for structured AI output."""

    @staticmethod
    def parse_executive_summary(text: str) -> ExecutiveSummaryOutput:
        """Parse executive summary from text.

        Args:
            text: Raw text from AI.

        Returns:
            Structured output.
        """
        try:
            # Try to parse as JSON first
            data = json.loads(text)
            return ExecutiveSummaryOutput(**data)
        except (json.JSONDecodeError, ValueError):
            # Fall back to text parsing
            return StructuredOutputParser._parse_executive_summary_text(text)

    @staticmethod
    def _parse_executive_summary_text(text: str) -> ExecutiveSummaryOutput:
        """Parse executive summary from plain text.

        Args:
            text: Plain text.

        Returns:
            Structured output.
        """
        lines = text.strip().split("\n")
        overview = ""
        critical_issues: list[str] = []
        business_impact = ""
        immediate_actions: list[str] = []

        current_section = "overview"
        for line in lines:
            line = line.strip()
            if not line:
                continue

            if "critical" in line.lower() or "issue" in line.lower():
                current_section = "critical"
            elif "impact" in line.lower():
                current_section = "impact"
            elif "action" in line.lower() or "recommend" in line.lower():
                current_section = "actions"
            else:
                if current_section == "overview":
                    overview += line + " "
                elif current_section == "critical":
                    if line.startswith("-") or line.startswith("*"):
                        critical_issues.append(line.lstrip("-* ").strip())
                elif current_section == "impact":
                    business_impact += line + " "
                elif current_section == "actions":
                    if line.startswith("-") or line.startswith("*"):
                        immediate_actions.append(line.lstrip("-* ").strip())

        return ExecutiveSummaryOutput(
            overview=overview.strip() or "Unable to parse overview",
            critical_issues=critical_issues or ["Unable to verify critical issues"],
            business_impact=business_impact.strip() or "Unable to verify business impact",
            immediate_actions=immediate_actions or ["Unable to verify actions"],
        )

    @staticmethod
    def parse_audit_report(text: str) -> AuditReportOutput:
        """Parse audit report from text.

        Args:
            text: Raw text from AI.

        Returns:
            Structured output.
        """
        try:
            data = json.loads(text)
            return AuditReportOutput(**data)
        except (json.JSONDecodeError, ValueError):
            return StructuredOutputParser._parse_audit_report_text(text)

    @staticmethod
    def _parse_audit_report_text(text: str) -> AuditReportOutput:
        """Parse audit report from plain text.

        Args:
            text: Plain text.

        Returns:
            Structured output.
        """
        return AuditReportOutput(
            executive_summary=text[:500] if text else "Unable to parse",
            critical_issues=[],
            high_priority_issues=[],
            medium_priority_issues=[],
            low_priority_issues=[],
            recommendations=[],
        )

    @staticmethod
    def parse_outreach_email(text: str) -> OutreachEmailOutput:
        """Parse outreach email from text.

        Args:
            text: Raw text from AI.

        Returns:
            Structured output.
        """
        try:
            data = json.loads(text)
            return OutreachEmailOutput(**data)
        except (json.JSONDecodeError, ValueError):
            return StructuredOutputParser._parse_outreach_email_text(text)

    @staticmethod
    def _parse_outreach_email_text(text: str) -> OutreachEmailOutput:
        """Parse outreach email from plain text.

        Args:
            text: Plain text.

        Returns:
            Structured output.
        """
        lines = text.strip().split("\n")
        subject = ""
        body = ""
        personalization_notes = ""

        for i, line in enumerate(lines):
            if line.lower().startswith("subject:"):
                subject = line.split(":", 1)[1].strip()
                body = "\n".join(lines[i + 1:]).strip()
                break

        return OutreachEmailOutput(
            subject=subject or "Unable to parse subject",
            body=body or text,
            personalization_notes=personalization_notes or "Unable to verify personalization",
        )
