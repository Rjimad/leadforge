"""CSV exporter for LeadForge AI."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

from sqlalchemy.orm import Session

from config import settings
from database.models.store import Store
from utils.logging_config import get_logger

logger = get_logger(__name__)


class CSVExporter:
    """Exports data to CSV format."""

    def export_store_issues(self, db: Session, store: Store, output_path: Path | None = None) -> Path:
        """Export store issues to CSV.

        Args:
            db: Database session.
            store: Store model.
            output_path: Output file path.

        Returns:
            Path to exported file.
        """
        from database.models.issue import Issue

        issues = db.query(Issue).filter(Issue.store_id == store.id).all()

        if not output_path:
            output_path = settings.output_path / f"{store.domain}_issues.csv"

        with open(output_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)

            # Header
            writer.writerow([
                "ID",
                "Category",
                "Subcategory",
                "Title",
                "Description",
                "Severity",
                "Confidence",
                "Business Impact",
                "Opportunity Score",
                "Affected URL",
                "Evidence",
                "Recommendation",
                "Fix Difficulty",
                "Estimated Effort",
            ])

            # Data
            for issue in issues:
                writer.writerow([
                    str(issue.id),
                    issue.category,
                    issue.subcategory or "",
                    issue.title,
                    issue.description[:200] if issue.description else "",
                    issue.severity,
                    f"{issue.confidence:.1f}",
                    f"{issue.business_impact:.1f}",
                    f"{issue.opportunity_score:.1f}",
                    issue.affected_url or "",
                    issue.evidence[:200] if issue.evidence else "",
                    issue.recommendation[:200] if issue.recommendation else "",
                    issue.fix_difficulty or "",
                    issue.estimated_effort or "",
                ])

        logger.info(f"Exported {len(issues)} issues to {output_path}")
        return output_path

    def export_stores(self, db: Session, output_path: Path | None = None) -> Path:
        """Export all stores to CSV.

        Args:
            db: Database session.
            output_path: Output file path.

        Returns:
            Path to exported file.
        """
        stores = db.query(Store).all()

        if not output_path:
            output_path = settings.output_path / "stores.csv"

        with open(output_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)

            # Header
            writer.writerow([
                "ID",
                "URL",
                "Domain",
                "Platform",
                "Crawl Status",
                "Analysis Status",
                "Pages Crawled",
                "Overall Score",
                "SEO Score",
                "Technical Score",
                "Performance Score",
                "Accessibility Score",
                "Created At",
                "Last Analyzed At",
            ])

            # Data
            for store in stores:
                writer.writerow([
                    str(store.id),
                    store.url,
                    store.domain,
                    store.platform,
                    store.crawl_status,
                    store.analysis_status,
                    store.pages_crawled,
                    f"{store.overall_score:.1f}" if store.overall_score else "",
                    f"{store.seo_score:.1f}" if store.seo_score else "",
                    f"{store.technical_score:.1f}" if store.technical_score else "",
                    f"{store.performance_score:.1f}" if store.performance_score else "",
                    f"{store.accessibility_score:.1f}" if store.accessibility_score else "",
                    store.created_at.isoformat() if store.created_at else "",
                    store.last_analyzed_at.isoformat() if store.last_analyzed_at else "",
                ])

        logger.info(f"Exported {len(stores)} stores to {output_path}")
        return output_path
