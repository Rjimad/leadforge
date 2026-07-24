"""PDF report generator for LeadForge AI."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sqlalchemy.orm import Session

from config import settings
from database.models.store import Store
from utils.logging_config import get_logger

logger = get_logger(__name__)


class PDFReportGenerator:
    """Generates PDF reports using WeasyPrint."""

    def generate(
        self,
        store_data: dict[str, Any],
        issues_data: list[dict[str, Any]],
        ai_content: dict[str, Any],
    ) -> str:
        """Generate PDF report.

        Args:
            store_data: Store data.
            issues_data: Issues data.
            ai_content: AI-generated content.

        Returns:
            Path to generated PDF file.
        """
        # Generate HTML content
        html_content = self._generate_html(store_data, issues_data, ai_content)

        # Generate PDF using WeasyPrint
        try:
            from weasyprint import HTML

            timestamp = store_data.get("last_analyzed_at", "").replace(":", "-").replace(".", "-")
            filename = f"{store_data.get('domain', 'unknown')}_{timestamp}.pdf"
            pdf_path = settings.output_path / filename

            HTML(string=html_content).write_pdf(str(pdf_path))

            logger.info(f"Generated PDF report: {pdf_path}")
            return str(pdf_path)

        except ImportError:
            logger.warning("WeasyPrint not installed. Falling back to HTML output.")
            # Fall back to HTML file
            html_path = settings.output_path / f"{store_data.get('domain', 'unknown')}_report.html"
            Path(html_path).write_text(html_content, encoding="utf-8")
            logger.info(f"Generated HTML report (PDF fallback): {html_path}")
            return str(html_path)

        except Exception as e:
            logger.error(f"Failed to generate PDF: {e}")
            raise

    def _generate_html(
        self,
        store_data: dict[str, Any],
        issues_data: list[dict[str, Any]],
        ai_content: dict[str, Any],
    ) -> str:
        """Generate HTML content for PDF.

        Args:
            store_data: Store data.
            issues_data: Issues data.
            ai_content: AI-generated content.

        Returns:
            HTML string.
        """
        lines = []

        # HTML header
        lines.append("<!DOCTYPE html>")
        lines.append("<html>")
        lines.append("<head>")
        lines.append("<meta charset='UTF-8'>")
        lines.append("<title>Audit Report</title>")
        lines.append("<style>")
        lines.append("body { font-family: Arial, sans-serif; margin: 40px; line-height: 1.6; }")
        lines.append("h1 { color: #2c3e50; border-bottom: 2px solid #3498db; padding-bottom: 10px; }")
        lines.append("h2 { color: #34495e; border-bottom: 1px solid #eee; padding-bottom: 10px; margin-top: 30px; }")
        lines.append("h3 { color: #7f8c8d; margin-top: 20px; }")
        lines.append("table { border-collapse: collapse; width: 100%; margin: 20px 0; }")
        lines.append("th, td { border: 1px solid #ddd; padding: 12px; text-align: left; }")
        lines.append("th { background-color: #3498db; color: white; }")
        lines.append("tr:nth-child(even) { background-color: #f9f9f9; }")
        lines.append(".critical { color: #c0392b; font-weight: bold; }")
        lines.append(".high { color: #e74c3c; font-weight: bold; }")
        lines.append(".medium { color: #f39c12; font-weight: bold; }")
        lines.append(".low { color: #3498db; }")
        lines.append(".info { color: #95a5a6; }")
        lines.append(".issue { margin: 15px 0; padding: 15px; border-left: 4px solid #3498db; background-color: #f8f9fa; }")
        lines.append(".issue.critical { border-left-color: #c0392b; }")
        lines.append(".issue.high { border-left-color: #e74c3c; }")
        lines.append(".issue.medium { border-left-color: #f39c12; }")
        lines.append(".issue.low { border-left-color: #3498db; }")
        lines.append(".issue.info { border-left-color: #95a5a6; }")
        lines.append(".score-box { display: inline-block; padding: 10px 20px; margin: 5px; border-radius: 5px; background-color: #ecf0f1; }")
        lines.append(".score-value { font-size: 24px; font-weight: bold; color: #3498db; }")
        lines.append("</style>")
        lines.append("</head>")
        lines.append("<body>")

        # Header
        lines.append(f"<h1>Audit Report: {store_data.get('domain', 'Unknown')}</h1>")
        lines.append(f"<p><strong>URL:</strong> {store_data.get('url', 'Unknown')}</p>")
        lines.append(f"<p><strong>Generated:</strong> {store_data.get('last_analyzed_at', 'Unknown')}</p>")
        lines.append("")

        # Scores
        lines.append("<h2>Scores</h2>")
        lines.append("<table>")
        lines.append("<tr><th>Category</th><th>Score</th></tr>")
        lines.append(f"<tr><td>Overall</td><td class='score-value'>{store_data.get('overall_score', 'N/A')}/100</td></tr>")
        lines.append(f"<tr><td>SEO</td><td>{store_data.get('seo_score', 'N/A')}/100</td></tr>")
        lines.append(f"<tr><td>Technical</td><td>{store_data.get('technical_score', 'N/A')}/100</td></tr>")
        lines.append(f"<tr><td>Performance</td><td>{store_data.get('performance_score', 'N/A')}/100</td></tr>")
        lines.append(f"<tr><td>Accessibility</td><td>{store_data.get('accessibility_score', 'N/A')}/100</td></tr>")
        lines.append("</table>")
        lines.append("")

        # Executive Summary
        if ai_content.get("executive_summary"):
            lines.append("<h2>Executive Summary</h2>")
            lines.append(f"<div class='issue'>{ai_content['executive_summary']}</div>")
            lines.append("")

        # Issues by severity
        lines.append("<h2>Issues by Severity</h2>")
        lines.append("")

        for severity in ["critical", "high", "medium", "low", "info"]:
            severity_issues = [i for i in issues_data if i.get("severity") == severity]
            if severity_issues:
                lines.append(f"<h3 class='{severity}'>{severity.upper()} ({len(severity_issues)})</h3>")
                for issue in severity_issues:
                    lines.append("<div class='issue'>")
                    lines.append(f"<h4>{issue.get('title', 'Unknown')}</h4>")
                    lines.append(f"<p><strong>Category:</strong> {issue.get('category', 'Unknown')}</p>")
                    lines.append(f"<p><strong>Page:</strong> {issue.get('affected_url', 'Unknown')}</p>")
                    lines.append(f"<p><strong>Confidence:</strong> {issue.get('confidence', 0)}%</p>")
                    lines.append(f"<p><strong>Opportunity Score:</strong> {issue.get('opportunity_score', 0)}</p>")
                    lines.append(f"<p><strong>Description:</strong> {issue.get('description', '')}</p>")
                    if issue.get("evidence"):
                        lines.append(f"<p><strong>Evidence:</strong> {issue['evidence']}</p>")
                    lines.append(f"<p><strong>Recommendation:</strong> {issue.get('recommendation', '')}</p>")
                    lines.append("</div>")

        # Full Audit
        if ai_content.get("audit_report"):
            lines.append("<h2>Full Audit Report</h2>")
            lines.append(f"<div class='issue'>{ai_content['audit_report']}</div>")
            lines.append("")

        # Footer
        lines.append("</body>")
        lines.append("</html>")

        return "\n".join(lines)
