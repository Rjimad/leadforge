"""Google Sheets exporter for LeadForge AI."""

from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from config import settings
from database.models.store import Store
from utils.logging_config import get_logger

logger = get_logger(__name__)


class GoogleSheetsExporter:
    """Exports data to Google Sheets."""

    def __init__(self) -> None:
        """Initialize Google Sheets exporter."""
        self.credentials_file = settings.google_sheets_credentials_file
        self.spreadsheet_id = settings.google_sheets_spreadsheet_id

    def export_store_issues(self, db: Session, store: Store) -> str:
        """Export store issues to Google Sheets.

        Args:
            db: Database session.
            store: Store model.

        Returns:
            URL of the Google Sheet.
        """
        try:
            import gspread
            from google.oauth2.service_account import Credentials
        except ImportError:
            logger.error("gspread and google-auth are required for Google Sheets export")
            raise

        from database.models.issue import Issue

        issues = db.query(Issue).filter(Issue.store_id == store.id).all()

        # Authenticate
        scopes = [
            "https://spreadsheets.google.com/feeds",
            "https://www.googleapis.com/auth/drive",
        ]
        creds = Credentials.from_service_account_file(self.credentials_file, scopes=scopes)
        client = gspread.authorize(creds)

        # Open or create spreadsheet
        if self.spreadsheet_id:
            spreadsheet = client.open_by_key(self.spreadsheet_id)
        else:
            spreadsheet = client.create(f"LeadForge AI - {store.domain}")

        # Get or create worksheet
        worksheet_name = "Issues"
        try:
            worksheet = spreadsheet.worksheet(worksheet_name)
            worksheet.clear()
        except gspread.WorksheetNotFound:
            worksheet = spreadsheet.add_worksheet(title=worksheet_name, rows=len(issues) + 1, cols=15)

        # Write header
        header = [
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
        ]
        worksheet.append_row(header)

        # Write data
        rows = []
        for issue in issues:
            rows.append([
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

        if rows:
            worksheet.append_rows(rows)

        logger.info(f"Exported {len(issues)} issues to Google Sheets: {spreadsheet.url}")
        return spreadsheet.url
