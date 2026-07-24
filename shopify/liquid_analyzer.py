"""Liquid template analysis for Shopify themes.

Analyzes Liquid templating code for best practices, performance,
and potential issues.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any


@dataclass
class LiquidIssue:
    """Detected Liquid template issue."""

    issue_type: str
    severity: str
    description: str
    line_number: int | None = None
    code_snippet: str = ""
    recommendation: str = ""


class LiquidAnalyzer:
    """Analyzes Liquid template code for issues."""

    # Common Liquid anti-patterns
    ANTI_PATTERNS = [
        {
            "pattern": r"{%\s*for\s+.*?\s+in\s+.*?\s*%}.*?{%\s*endfor\s*%}",
            "type": "nested_loop",
            "severity": "high",
            "description": "Nested for loops detected - can cause performance issues",
            "recommendation": "Consider using pagination or limiting collection size",
        },
        {
            "pattern": r"{{.*?\|.*?slice:.*?}}",
            "type": "slice_filter",
            "severity": "medium",
            "description": "Slice filter used - may load entire collection",
            "recommendation": "Use pagination instead of slice for large collections",
        },
        {
            "pattern": r"{%\s*if\s+.*?\s*%}.*?{%\s*if\s+.*?\s*%}",
            "type": "nested_if",
            "severity": "low",
            "description": "Nested if statements detected",
            "recommendation": "Consider using case/when statements for cleaner logic",
        },
        {
            "pattern": r"{{.*?product\..*?}}",
            "type": "product_object",
            "severity": "info",
            "description": "Direct product object access",
            "recommendation": "Ensure product object is available before accessing",
        },
        {
            "pattern": r"{%\s*assign\s+.*?\s*=\s*.*?\|\s*split:",
            "type": "split_assign",
            "severity": "low",
            "description": "Split filter in assign statement",
            "recommendation": "Consider using more efficient string parsing",
        },
        {
            "pattern": r"{{.*?\|.*?join:.*?}}",
            "type": "join_filter",
            "severity": "low",
            "description": "Join filter used on array",
            "recommendation": "Ensure array is not too large to avoid performance issues",
        },
        {
            "pattern": r"{%\s*include\s+.*?\s*%}",
            "type": "include_section",
            "severity": "info",
            "description": "Include tag used - consider render for better performance",
            "recommendation": "Use render instead of include for better performance in OS 2.0",
        },
        {
            "pattern": r"{%\s*render\s+.*?\s*%}",
            "type": "render_section",
            "severity": "info",
            "description": "Render tag used - good for OS 2.0",
            "recommendation": "Continue using render for section snippets",
        },
        {
            "pattern": r"{{.*?\|.*?default:.*?}}",
            "type": "default_filter",
            "severity": "info",
            "description": "Default filter used - good practice",
            "recommendation": "Continue using default filter for fallback values",
        },
        {
            "pattern": r"{%\s*if\s+.*?\s*==\s*.*?\s*%}",
            "type": "equality_check",
            "severity": "info",
            "description": "Equality check detected",
            "recommendation": "Consider using case/when for multiple conditions",
        },
    ]

    def analyze(self, liquid_code: str) -> list[LiquidIssue]:
        """Analyze Liquid template code.

        Args:
            liquid_code: Liquid template code to analyze.

        Returns:
            List of detected issues.
        """
        issues = []
        lines = liquid_code.split("\n")

        for line_num, line in enumerate(lines, 1):
            for anti_pattern in self.ANTI_PATTERNS:
                if re.search(anti_pattern["pattern"], line, re.IGNORECASE):
                    issues.append(
                        LiquidIssue(
                            issue_type=anti_pattern["type"],
                            severity=anti_pattern["severity"],
                            description=anti_pattern["description"],
                            line_number=line_num,
                            code_snippet=line.strip(),
                            recommendation=anti_pattern["recommendation"],
                        )
                    )

        return issues

    def analyze_file(self, file_path: str, content: str) -> list[LiquidIssue]:
        """Analyze a Liquid file.

        Args:
            file_path: Path to the Liquid file.
            content: File content.

        Returns:
            List of detected issues.
        """
        issues = self.analyze(content)

        # Add file-specific analysis
        if file_path.endswith(".liquid"):
            issues.extend(self._analyze_file_type(file_path, content))

        return issues

    def _analyze_file_type(self, file_path: str, content: str) -> list[LiquidIssue]:
        """Analyze based on file type."""
        issues = []
        file_name = file_path.lower()

        # Check for specific file patterns
        if "product" in file_name:
            if "variant" not in content.lower():
                issues.append(
                    LiquidIssue(
                        issue_type="missing_variant",
                        severity="medium",
                        description="Product template may not handle variants properly",
                        recommendation="Ensure variant selection logic is implemented",
                    )
                )

        if "collection" in file_name:
            if "paginate" not in content.lower():
                issues.append(
                    LiquidIssue(
                        issue_type="missing_pagination",
                        severity="high",
                        description="Collection template missing pagination",
                        recommendation="Add pagination for large collections",
                    )
                )

        if "cart" in file_name:
            if "note" not in content.lower() and "attributes" not in content.lower():
                issues.append(
                    LiquidIssue(
                        issue_type="missing_cart_attributes",
                        severity="low",
                        description="Cart template may not support line item properties",
                        recommendation="Consider adding support for cart attributes",
                    )
                )

        return issues

    def get_analysis_summary(self, issues: list[LiquidIssue]) -> dict[str, Any]:
        """Get summary of Liquid analysis.

        Args:
            issues: List of detected issues.

        Returns:
            Summary dictionary.
        """
        summary = {
            "total_issues": len(issues),
            "by_severity": {},
            "by_type": {},
            "high_priority": [],
        }

        for issue in issues:
            severity = issue.severity
            issue_type = issue.issue_type

            summary["by_severity"][severity] = summary["by_severity"].get(severity, 0) + 1
            summary["by_type"][issue_type] = summary["by_type"].get(issue_type, 0) + 1

            if severity in ("high", "critical"):
                summary["high_priority"].append({
                    "type": issue.issue_type,
                    "description": issue.description,
                    "line": issue.line_number,
                })

        return summary
