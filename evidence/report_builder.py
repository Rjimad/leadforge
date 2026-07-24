"""Evidence-first report builder for LeadForge AI.

Generates reports where every issue contains verifiable evidence.
Never outputs unsupported claims.
"""

from __future__ import annotations

from typing import Any

from evidence.models import EvidenceCollection
from evidence.validate import EvidenceValidator, ValidationResult


class EvidenceReportBuilder:
    """Builds evidence-first reports.

    Every issue in the report must contain:
    - Summary
    - Evidence
    - Business impact
    - Recommendation
    - Confidence
    - Severity

    Never outputs unsupported claims.
    """

    def __init__(self) -> None:
        """Initialize report builder."""
        self.validator = EvidenceValidator()

    def build_issue_report(
        self,
        title: str,
        description: str,
        evidence_collection: EvidenceCollection | None,
        confidence: float,
        severity: str,
        business_impact: float,
        recommendation: str,
        category: str = "",
        subcategory: str | None = None,
        affected_element: str | None = None,
        affected_url: str | None = None,
        fix_difficulty: str | None = None,
        estimated_effort: str | None = None,
    ) -> dict[str, Any] | None:
        """Build a single issue report with evidence validation.

        Args:
            title: Issue title.
            description: Issue description.
            evidence_collection: Collection of evidence.
            confidence: Confidence score (0-100).
            severity: Issue severity.
            business_impact: Business impact score (0-100).
            recommendation: Recommended fix.
            category: Issue category.
            subcategory: Issue subcategory.
            affected_element: Affected HTML element.
            affected_url: Affected URL.
            fix_difficulty: Estimated fix difficulty.
            estimated_effort: Estimated effort to fix.

        Returns:
            Issue report dictionary, or None if validation fails.
        """
        # Validate the issue
        validation_result, adjusted_confidence = self.validator.validate_and_adjust(
            title=title,
            description=description,
            evidence_collection=evidence_collection,
            confidence=confidence,
            severity=severity,
        )

        if not validation_result.is_valid:
            # Discard the issue if validation fails
            return None

        # Build the report
        report: dict[str, Any] = {
            "title": title,
            "description": description,
            "category": category,
            "subcategory": subcategory,
            "severity": severity,
            "confidence": adjusted_confidence,
            "business_impact": business_impact,
            "recommendation": recommendation,
            "affected_element": affected_element,
            "affected_url": affected_url,
            "fix_difficulty": fix_difficulty,
            "estimated_effort": estimated_effort,
            "evidence": evidence_collection.to_list() if evidence_collection else [],
            "evidence_count": len(evidence_collection.evidences) if evidence_collection else 0,
            "validation_warnings": validation_result.warnings,
            "is_valid": True,
        }

        return report

    def build_page_report(
        self,
        page_url: str,
        page_type: str,
        issues: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """Build a page-level report.

        Args:
            page_url: Page URL.
            page_type: Page type (homepage, product, etc.).
            issues: List of issue reports.

        Returns:
            Page report dictionary.
        """
        # Filter out invalid issues
        valid_issues = [issue for issue in issues if issue and issue.get("is_valid", True)]

        # Calculate summary statistics
        total_issues = len(valid_issues)
        severity_counts = {"critical": 0, "high": 0, "medium": 0, "low": 0, "info": 0}
        avg_confidence = 0.0
        avg_business_impact = 0.0

        for issue in valid_issues:
            sev = issue.get("severity", "info")
            severity_counts[sev] = severity_counts.get(sev, 0) + 1
            avg_confidence += issue.get("confidence", 0.0)
            avg_business_impact += issue.get("business_impact", 0.0)

        if total_issues > 0:
            avg_confidence /= total_issues
            avg_business_impact /= total_issues

        return {
            "page_url": page_url,
            "page_type": page_type,
            "total_issues": total_issues,
            "severity_breakdown": severity_counts,
            "average_confidence": round(avg_confidence, 1),
            "average_business_impact": round(avg_business_impact, 1),
            "issues": valid_issues,
        }

    def build_store_report(
        self,
        store_url: str,
        store_domain: str,
        page_reports: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """Build a store-level report.

        Args:
            store_url: Store URL.
            store_domain: Store domain.
            page_reports: List of page reports.

        Returns:
            Store report dictionary.
        """
        total_issues = sum(pr.get("total_issues", 0) for pr in page_reports)
        total_pages = len(page_reports)

        severity_counts = {"critical": 0, "high": 0, "medium": 0, "low": 0, "info": 0}
        for pr in page_reports:
            for sev, count in pr.get("severity_breakdown", {}).items():
                severity_counts[sev] = severity_counts.get(sev, 0) + count

        # Calculate overall scores
        all_issues = []
        for pr in page_reports:
            all_issues.extend(pr.get("issues", []))

        avg_confidence = 0.0
        avg_business_impact = 0.0
        if all_issues:
            avg_confidence = sum(i.get("confidence", 0.0) for i in all_issues) / len(all_issues)
            avg_business_impact = sum(i.get("business_impact", 0.0) for i in all_issues) / len(all_issues)

        return {
            "store_url": store_url,
            "store_domain": store_domain,
            "total_pages_analyzed": total_pages,
            "total_issues": total_issues,
            "severity_breakdown": severity_counts,
            "average_confidence": round(avg_confidence, 1),
            "average_business_impact": round(avg_business_impact, 1),
            "pages": page_reports,
        }

    def validate_and_filter_issues(
        self,
        issues: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        """Validate and filter a list of issues.

        Issues that fail validation are discarded.

        Args:
            issues: List of issue dictionaries.

        Returns:
            Filtered list of valid issues.
        """
        valid_issues = []

        for issue in issues:
            if not issue:
                continue

            # Re-validate each issue
            evidence_list = issue.get("evidence", [])
            evidence_collection = EvidenceCollection(
                evidences=[],  # Would need to reconstruct from dict
            )

            validation_result, adjusted_confidence = self.validator.validate_and_adjust(
                title=issue.get("title", ""),
                description=issue.get("description", ""),
                evidence_collection=evidence_collection,
                confidence=issue.get("confidence", 0.0),
                severity=issue.get("severity", "info"),
            )

            if validation_result.is_valid:
                issue["confidence"] = adjusted_confidence
                issue["validation_warnings"] = validation_result.warnings
                issue["is_valid"] = True
                valid_issues.append(issue)

        return valid_issues
