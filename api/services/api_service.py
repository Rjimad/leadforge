"""API service layer for LeadForge AI.

This module provides service functions that orchestrate existing business logic
for API endpoints. The API layer must NEVER contain business logic - it should
only call these service functions.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from discovery.engine import DiscoveryEngine
from qualification.qualification_engine import QualificationEngine
from reports.generator import ReportGenerator
from automation.pipeline import Pipeline


class APIService:
    """Service layer for API endpoints.

    Orchestrates existing LeadForge services without adding business logic.
    """

    def __init__(
        self,
        discovery_engine: DiscoveryEngine | None = None,
        qualification_engine: QualificationEngine | None = None,
        report_generator: ReportGenerator | None = None,
        pipeline: Pipeline | None = None,
    ) -> None:
        """Initialize API service.

        Args:
            discovery_engine: Discovery engine instance.
            qualification_engine: Qualification engine instance.
            report_generator: Report generator instance.
            pipeline: Pipeline instance.
        """
        self.discovery_engine = discovery_engine or DiscoveryEngine()
        self.qualification_engine = qualification_engine or QualificationEngine()
        self.report_generator = report_generator or ReportGenerator()
        self.pipeline = pipeline or Pipeline()

    # ============================================================================
    # Discovery Services
    # ============================================================================

    async def discover_leads(
        self,
        provider_name: str,
        query: str | None = None,
        limit: int = 50,
        apply_filters: bool = True,
        apply_deduplication: bool = True,
        score_leads: bool = True,
        **kwargs: Any,
    ) -> list[dict[str, Any]]:
        """Discover leads using a provider.

        Args:
            provider_name: Name of the discovery provider.
            query: Search query.
            limit: Maximum results.
            apply_filters: Whether to apply filters.
            apply_deduplication: Whether to deduplicate leads.
            score_leads: Whether to score leads.
            **kwargs: Additional provider arguments.

        Returns:
            List of discovered leads as dictionaries.
        """
        leads = await self.discovery_engine.discover(
            provider_name=provider_name,
            apply_filters=apply_filters,
            apply_deduplication=apply_deduplication,
            score_leads=score_leads,
            query=query,
            limit=limit,
            **kwargs,
        )
        return [lead.to_dict() for lead in leads]

    # ============================================================================
    # Analysis Services
    # ============================================================================

    async def analyze_store(self, store_url: str) -> dict[str, Any]:
        """Analyze a store.

        Args:
            store_url: Store URL to analyze.

        Returns:
            Analysis results as dictionary.
        """
        from core.orchestrator import AnalysisOrchestrator
        from database.connection import SessionLocal

        orchestrator = AnalysisOrchestrator()
        db = SessionLocal()

        try:
            store = await orchestrator.analyze_store(db, store_url)
            if not store:
                return {"error": "Analysis failed"}

            return {
                "id": str(store.id),
                "url": store.url,
                "domain": store.domain,
                "crawl_status": store.crawl_status,
                "analysis_status": store.analysis_status,
                "overall_score": store.overall_score,
                "seo_score": store.seo_score,
                "technical_score": store.technical_score,
                "performance_score": store.performance_score,
                "accessibility_score": store.accessibility_score,
                "pages_crawled": store.pages_crawled,
            }
        finally:
            db.close()

    # ============================================================================
    # Qualification Services
    # ============================================================================

    async def qualify_lead(
        self,
        lead_id: str,
        domain: str,
        store_name: str,
        store_data: dict[str, Any],
        issues: list[dict[str, Any]],
        pages: list[dict[str, Any]] | None = None,
        theme_data: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Qualify a lead.

        Args:
            lead_id: Lead identifier.
            domain: Store domain.
            store_name: Store name.
            store_data: Store metadata and scores.
            issues: List of audit issues.
            pages: Optional list of crawled pages.
            theme_data: Optional theme detection data.

        Returns:
            Qualified lead as dictionary.
        """
        qualified_lead = self.qualification_engine.qualify_lead(
            lead_id=lead_id,
            domain=domain,
            store_name=store_name,
            store_data=store_data,
            issues=issues,
            pages=pages,
            theme_data=theme_data,
        )
        return qualified_lead.to_dict()

    # ============================================================================
    # Report Services
    # ============================================================================

    async def generate_reports(
        self,
        store_id: str,
        formats: list[str] | None = None,
    ) -> list[dict[str, Any]]:
        """Generate reports for a store.

        Args:
            store_id: Store ID.
            formats: List of formats to generate.

        Returns:
            List of generated reports as dictionaries.
        """
        from uuid import UUID
        from database.connection import SessionLocal
        from database.models.store import Store

        db = SessionLocal()
        try:
            store_uuid = UUID(store_id)
            store = db.query(Store).filter(Store.id == store_uuid).first()
            if not store:
                raise ValueError(f"Store not found: {store_id}")

            reports = await self.report_generator.generate_reports(db, store, formats)
            return [
                {
                    "id": str(report.id),
                    "store_id": str(report.store_id),
                    "title": report.title,
                    "format": report.format,
                    "file_path": report.file_path,
                    "is_generated": report.is_generated,
                }
                for report in reports
            ]
        finally:
            db.close()

    # ============================================================================
    # Outreach Services
    # ============================================================================

    async def generate_outreach(
        self,
        lead_id: str,
        outreach_type: str = "email",
        recipient_name: str | None = None,
    ) -> dict[str, Any]:
        """Generate outreach content for a lead.

        Args:
            lead_id: Lead ID.
            outreach_type: Type of outreach (email, linkedin).
            recipient_name: Recipient name.

        Returns:
            Generated outreach content as dictionary.
        """
        from ai.gemini_client import GeminiClient

        gemini_client = GeminiClient()

        # Get store data (simplified for demo)
        store_data = {
            "url": f"https://store-{lead_id}.myshopify.com",
            "domain": f"store-{lead_id}.myshopify.com",
            "overall_score": 75.0,
        }

        # Get issues (simplified for demo)
        issues = [
            {
                "title": "Missing meta description",
                "description": "Page lacks meta description",
                "severity": "medium",
                "opportunity_score": 45.0,
            },
        ]

        if outreach_type == "email":
            content = await gemini_client.generate_outreach_email(
                store_data=store_data,
                issues=issues,
                recipient_name=recipient_name,
            )
        elif outreach_type == "linkedin":
            content = await gemini_client.generate_linkedin_message(
                store_data=store_data,
                issues=issues,
                recipient_name=recipient_name,
            )
        else:
            raise ValueError(f"Unsupported outreach type: {outreach_type}")

        # Extract subject from content
        lines = content.strip().split("\n")
        subject = lines[0].replace("Subject:", "").strip() if lines else f"Opportunity for {store_data['domain']}"
        body = "\n".join(lines[1:]).strip() if len(lines) > 1 else content

        return {
            "lead_id": lead_id,
            "type": outreach_type,
            "subject": subject,
            "body": body,
            "generated_at": datetime.utcnow().isoformat(),
        }

    # ============================================================================
    # Pipeline Services
    # ============================================================================

    async def run_pipeline(
        self,
        lead_ids: list[str],
        workflow_name: str = "default",
        resume: bool = False,
    ) -> dict[str, Any]:
        """Run the automation pipeline.

        Args:
            lead_ids: List of lead IDs to process.
            workflow_name: Name of workflow to use.
            resume: Whether to resume from last checkpoint.

        Returns:
            Pipeline run results as dictionary.
        """
        runs = await self.pipeline.run(
            lead_ids=lead_ids,
            workflow_name=workflow_name,
            resume=resume,
        )
        return {
            "runs": [run.to_dict() for run in runs],
            "total": len(runs),
        }

    def get_pipeline_status(self) -> dict[str, Any]:
        """Get pipeline status.

        Returns:
            Pipeline status as dictionary.
        """
        return self.pipeline.get_run_status("pipeline-status") or {
            "status": "idle",
            "message": "No active pipeline runs",
        }
