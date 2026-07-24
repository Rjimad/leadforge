"""JSON report generator for LeadForge AI."""

from __future__ import annotations

import json
from typing import Any


class JSONReportGenerator:
    """Generates JSON reports."""

    def generate(
        self,
        store_data: dict[str, Any],
        issues_data: list[dict[str, Any]],
        ai_content: dict[str, Any],
    ) -> str:
        """Generate JSON report.

        Args:
            store_data: Store data.
            issues_data: Issues data.
            ai_content: AI-generated content.

        Returns:
            JSON report string.
        """
        report = {
            "store": store_data,
            "summary": {
                "total_issues": len(issues_data),
                "critical_issues": sum(1 for i in issues_data if i.get("severity") == "critical"),
                "high_issues": sum(1 for i in issues_data if i.get("severity") == "high"),
                "medium_issues": sum(1 for i in issues_data if i.get("severity") == "medium"),
                "low_issues": sum(1 for i in issues_data if i.get("severity") == "low"),
                "info_issues": sum(1 for i in issues_data if i.get("severity") == "info"),
            },
            "issues": issues_data,
            "ai_content": ai_content,
        }

        return json.dumps(report, indent=2, ensure_ascii=False)
