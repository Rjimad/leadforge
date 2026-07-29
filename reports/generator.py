"""Report generator for LeadForge AI.

Coordinates generation of reports in multiple formats.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any

from sqlalchemy.orm import Session

from config import settings
from database.models.report import Report
from database.models.store import Store
from reports.markdown import MarkdownReportGenerator
from reports.json import JSONReportGenerator
from reports.pdf import PDFReportGenerator
from utils.logging_config import get_logger

if TYPE_CHECKING:
    from ai.gemini_client import GeminiClient
    from database.models.issue import Issue

logger = get_logger(__name__)


class ReportGenerator:
    """Generates reports in multiple formats."""

    def __init__(self, gemini_client: "GeminiClient | None" = None) -> None:
        """Initialize report generator.

        Args:
            gemini_client: Gemini client for AI-generated content.
        """
        self.gemini_client = gemini_client
        self.markdown_generator = MarkdownReportGenerator()
        self.json_generator = JSONReportGenerator()
        self.pdf_generator = PDFReportGenerator()

    async def generate_reports(
        self, db: Session, store: Store, formats: list[str] | None = None
    ) -> list[Report]:
        """Generate reports for a store in specified formats.

        Args:
            db: Database session.
            store: Store model.
            formats: List of formats to generate.

        Returns:
            List of generated reports.
        """
        from database.models.issue import Issue

        formats = formats or settings.report_format_list
        reports: list[Report] = []

        # Get store data
        store_data = self._get_store_data(store)

        # Get issues
        issues = db.query(Issue).filter(Issue.store_id == store.id).all()
        issues_data = [self._issue_to_dict(issue) for issue in issues]

        # Generate AI content if available
        ai_content = {}
        if self.gemini_client:
            try:
                ai_content["executive_summary"] = await self.gemini_client.generate_executive_summary(
                    store_data, issues_data
                )
                ai_content["audit_report"] = await self.gemini_client.generate_audit_report(
                    store_data, issues_data
                )
            except Exception as e:
                logger.warning(f"AI content generation failed: {e}")

        # Generate each format
        for fmt in formats:
            try:
                report = await self._generate_format(
                    db, store, store_data, issues_data, ai_content, fmt
                )
                if report:
                    reports.append(report)
            except Exception as e:
                logger.error(f"Failed to generate {fmt} report: {e}")

        return reports

    async def _generate_format(
        self,
        db: Session,
        store: Store,
        store_data: dict[str, Any],
        issues_data: list[dict[str, Any]],
        ai_content: dict[str, Any],
        fmt: str,
    ) -> Report | None:
        """Generate a report in a specific format.

        Args:
            db: Database session.
            store: Store model.
            store_data: Store data dictionary.
            issues_data: Issues data dictionary.
            ai_content: AI-generated content.
            fmt: Report format.

        Returns:
            Generated report model.
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{store.domain}_{timestamp}"

        if fmt == "json":
            content = self.json_generator.generate(store_data, issues_data, ai_content)
            file_path = str(settings.output_path / f"{filename}.json")

        elif fmt == "markdown":
            content = self.markdown_generator.generate(store_data, issues_data, ai_content)
            file_path = str(settings.output_path / f"{filename}.md")

        elif fmt == "pdf":
            content = self.pdf_generator.generate(store_data, issues_data, ai_content)
            file_path = str(settings.output_path / f"{filename}.pdf")

        else:
            logger.warning(f"Unsupported format: {fmt}")
            return None

        # Write file
        Path(file_path).write_text(content, encoding="utf-8")

        # Create report record
        report = Report(
            store_id=store.id,
            title=f"Audit Report - {store.domain}",
            report_type="full_audit",
            format=fmt,
            executive_summary=ai_content.get("executive_summary"),
            full_audit=ai_content.get("audit_report"),
            overall_score=store.overall_score,
            seo_score=store.seo_score,
            technical_score=store.technical_score,
            performance_score=store.performance_score,
            accessibility_score=store.accessibility_score,
            total_issues=len(issues_data),
            critical_issues=sum(1 for i in issues_data if i.get("severity") == "critical"),
            high_issues=sum(1 for i in issues_data if i.get("severity") == "high"),
            medium_issues=sum(1 for i in issues_data if i.get("severity") == "medium"),
            low_issues=sum(1 for i in issues_data if i.get("severity") == "low"),
            info_issues=sum(1 for i in issues_data if i.get("severity") == "info"),
            file_path=file_path,
            file_size_bytes=len(content.encode("utf-8")),
            is_generated=True,
            generated_at=datetime.now(),
        )
        db.add(report)
        db.commit()
        db.refresh(report)

        logger.info(f"Generated {fmt} report: {file_path}")
        return report

    def _get_store_data(self, store: Store) -> dict[str, Any]:
        """Convert store model to dictionary.

        Args:
            store: Store model.

        Returns:
            Store data dictionary.
        """
        return {
            "id": str(store.id),
            "url": store.url,
            "domain": store.domain,
            "platform": store.platform,
            "title": store.title,
            "description": store.description,
            "pages_crawled": store.pages_crawled,
            "overall_score": store.overall_score,
            "seo_score": store.seo_score,
            "technical_score": store.technical_score,
            "performance_score": store.performance_score,
            "accessibility_score": store.accessibility_score,
            "created_at": store.created_at.isoformat() if store.created_at else None,
            "last_analyzed_at": store.last_analyzed_at.isoformat() if store.last_analyzed_at else None,
        }

    def _issue_to_dict(self, issue: "Issue") -> dict[str, Any]:
        """Convert issue model to dictionary.

        Args:
            issue: Issue model.

        Returns:
            Issue data dictionary.
        """
        return {
            "id": str(issue.id),
            "category": issue.category,
            "subcategory": issue.subcategory,
            "analyzer": issue.analyzer,
            "title": issue.title,
            "description": issue.description,
            "affected_element": issue.affected_element,
            "affected_url": issue.affected_url,
            "evidence": issue.evidence,
            "severity": issue.severity.value if hasattr(issue.severity, "value") else issue.severity,
            "confidence": issue.confidence,
            "business_impact": issue.business_impact,
            "opportunity_score": issue.opportunity_score,
            "recommendation": issue.recommendation,
            "fix_difficulty": issue.fix_difficulty,
            "estimated_effort": issue.estimated_effort,
        }
