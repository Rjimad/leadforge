"""JSON exporter for LeadForge AI."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from sqlalchemy.orm import Session

from config import settings
from database.models.store import Store
from utils.logging_config import get_logger

logger = get_logger(__name__)


class JSONExporter:
    """Exports data to JSON format."""

    def export_store_data(self, db: Session, store: Store, output_path: Path | None = None) -> Path:
        """Export complete store data to JSON.

        Args:
            db: Database session.
            store: Store model.
            output_path: Output file path.

        Returns:
            Path to exported file.
        """
        from database.models.issue import Issue
        from database.models.page import Page

        # Get related data
        pages = db.query(Page).filter(Page.store_id == store.id).all()
        issues = db.query(Issue).filter(Issue.store_id == store.id).all()

        # Build export data
        export_data = {
            "store": {
                "id": str(store.id),
                "url": store.url,
                "domain": store.domain,
                "platform": store.platform,
                "title": store.title,
                "description": store.description,
                "crawl_status": store.crawl_status,
                "analysis_status": store.analysis_status,
                "pages_crawled": store.pages_crawled,
                "overall_score": store.overall_score,
                "seo_score": store.seo_score,
                "technical_score": store.technical_score,
                "performance_score": store.performance_score,
                "accessibility_score": store.accessibility_score,
                "created_at": store.created_at.isoformat() if store.created_at else None,
                "last_analyzed_at": store.last_analyzed_at.isoformat() if store.last_analyzed_at else None,
            },
            "pages": [
                {
                    "id": str(page.id),
                    "url": page.url,
                    "title": page.title,
                    "page_type": page.page_type,
                    "status_code": page.status_code,
                    "word_count": page.word_count,
                    "issues_count": page.issues_count,
                }
                for page in pages
            ],
            "issues": [
                {
                    "id": str(issue.id),
                    "category": issue.category,
                    "subcategory": issue.subcategory,
                    "title": issue.title,
                    "description": issue.description,
                    "severity": issue.severity.value if hasattr(issue.severity, "value") else issue.severity,
                    "confidence": issue.confidence,
                    "business_impact": issue.business_impact,
                    "opportunity_score": issue.opportunity_score,
                    "affected_url": issue.affected_url,
                    "evidence": issue.evidence,
                    "recommendation": issue.recommendation,
                }
                for issue in issues
            ],
            "summary": {
                "total_pages": len(pages),
                "total_issues": len(issues),
                "critical_issues": sum(1 for i in issues if i.severity == "critical"),
                "high_issues": sum(1 for i in issues if i.severity == "high"),
                "medium_issues": sum(1 for i in issues if i.severity == "medium"),
                "low_issues": sum(1 for i in issues if i.severity == "low"),
                "info_issues": sum(1 for i in issues if i.severity == "info"),
            },
        }

        if not output_path:
            output_path = settings.output_path / f"{store.domain}_data.json"

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)

        logger.info(f"Exported store data to {output_path}")
        return output_path
