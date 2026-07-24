#!/usr/bin/env python3
"""LeadForge AI - AI-powered Shopify Lead Generation System.

This is the main CLI entry point for the application.
"""

from __future__ import annotations

import asyncio
import os
from datetime import datetime
from pathlib import Path
from typing import Optional

from automation.models import TaskStatus

import typer
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

from config import settings
from core.orchestrator import AnalysisOrchestrator
from database.connection import get_db, init_db
from exporters.csv import CSVExporter
from exporters.json import JSONExporter
from exporters.sheets import GoogleSheetsExporter
from reports.generator import ReportGenerator
from utils.logging_config import setup_logging
from utils.validators import URLValidator

app = typer.Typer(
    name="leadforge",
    help="LeadForge AI - AI-powered Shopify Lead Generation System",
    add_completion=False,
)
console = Console()


def version_callback(value: bool) -> None:
    """Show version and exit."""
    if value:
        console.print(f"[bold blue]LeadForge AI[/bold blue] v{settings.app_version}")
        raise typer.Exit()


def _check_api_keys() -> bool:
    """Check if required API keys are set.

    Returns:
        True if all required keys are set, False otherwise.
    """
    missing_keys = []

    if not settings.firecrawl_api_key or settings.firecrawl_api_key == "your_firecrawl_api_key_here":
        missing_keys.append("FIRECRAWL_API_KEY")

    if not settings.gemini_api_key or settings.gemini_api_key == "your_gemini_api_key_here":
        missing_keys.append("GEMINI_API_KEY")

    if missing_keys:
        console.print("[red]Error: Missing required API keys:[/red]")
        for key in missing_keys:
            console.print(f"  - {key}")
        console.print("\n[yellow]Please set these in your .env file or environment variables.[/yellow]")
        return False

    return True


@app.callback()
def main(
    version: Optional[bool] = typer.Option(
        None,
        "--version",
        "-v",
        callback=version_callback,
        is_eager=True,
        help="Show version and exit.",
    ),
) -> None:
    """LeadForge AI - AI-powered Shopify Lead Generation System."""
    pass


@app.command()
def analyze(
    store_url: str = typer.Argument(..., help="Shopify store URL to analyze"),
    output_formats: Optional[str] = typer.Option(
        None,
        "--formats",
        "-f",
        help="Comma-separated output formats (json,markdown,pdf,csv)",
    ),
    skip_ai: bool = typer.Option(
        False,
        "--skip-ai",
        help="Skip AI-generated content (faster)",
    ),
) -> None:
    """Analyze a single Shopify store.

    Example:
        python app.py analyze https://example-store.myshopify.com
    """
    setup_logging()

    # Validate URL
    if not URLValidator.is_valid_url(store_url):
        console.print(f"[red]Error: Invalid URL: {store_url}[/red]")
        raise typer.Exit(1)

    if not URLValidator.is_shopify_url(store_url):
        console.print(f"[yellow]Warning: URL does not appear to be a Shopify store: {store_url}[/yellow]")
        response = typer.confirm("Continue anyway?")
        if not response:
            raise typer.Exit(0)

    # Check API keys
    if not skip_ai and not _check_api_keys():
        console.print("[yellow]Continuing without AI features...[/yellow]")
        skip_ai = True

    formats = None
    if output_formats:
        formats = [f.strip().lower() for f in output_formats.split(",")]

    console.print(Panel.fit(f"[bold blue]Analyzing: {store_url}[/bold blue]"))

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task("Initializing...", total=None)

        async def run_analysis() -> None:
            orchestrator = AnalysisOrchestrator()
            gemini_client = None
            if not skip_ai:
                try:
                    from ai.gemini_client import GeminiClient
                    gemini_client = GeminiClient()
                except Exception as e:
                    console.print(f"[yellow]Warning: Could not initialize Gemini client: {e}[/yellow]")
                    console.print("[yellow]Proceeding without AI-generated content[/yellow]")

            with next(get_db()) as db:
                progress.update(task, description="Crawling and analyzing store...")
                store = await orchestrator.analyze_store(db, store_url)

                if store.analysis_status == "completed":
                    progress.update(task, description="Generating reports...")

                    generator = ReportGenerator(gemini_client=gemini_client)
                    reports = await generator.generate_reports(db, store, formats)

                    # Export data
                    exporter = CSVExporter()
                    csv_path = exporter.export_store_issues(db, store)

                    json_exporter = JSONExporter()
                    json_path = json_exporter.export_store_data(db, store)

                    progress.update(task, description="Complete!", completed=True)

                    # Display results
                    _display_results(store, reports, csv_path, json_path)
                else:
                    progress.update(task, description="Failed!", completed=True)
                    console.print(f"[red]Analysis failed: {store.crawl_status}[/red]")

        asyncio.run(run_analysis())


@app.command()
def batch(
    input_file: Path = typer.Argument(..., help="File containing store URLs (one per line)"),
    output_formats: Optional[str] = typer.Option(
        None,
        "--formats",
        "-f",
        help="Comma-separated output formats",
    ),
    skip_ai: bool = typer.Option(
        False,
        "--skip-ai",
        help="Skip AI-generated content",
    ),
) -> None:
    """Analyze multiple stores from a file.

    Example:
        python app.py batch stores.txt
    """
    setup_logging()

    if not input_file.exists():
        console.print(f"[red]Error: File not found: {input_file}[/red]")
        raise typer.Exit(1)

    urls = input_file.read_text(encoding="utf-8").strip().split("\n")
    urls = [url.strip() for url in urls if url.strip()]

    if not urls:
        console.print("[red]Error: No URLs found in file[/red]")
        raise typer.Exit(1)

    # Validate URLs
    valid_urls = []
    for url in urls:
        if URLValidator.is_valid_url(url):
            valid_urls.append(url)
        else:
            console.print(f"[yellow]Warning: Skipping invalid URL: {url}[/yellow]")

    if not valid_urls:
        console.print("[red]Error: No valid URLs found in file[/red]")
        raise typer.Exit(1)

    # Check API keys
    if not skip_ai and not _check_api_keys():
        console.print("[yellow]Continuing without AI features...[/yellow]")
        skip_ai = True

    console.print(Panel.fit(f"[bold blue]Batch analyzing {len(valid_urls)} stores[/bold blue]"))

    formats = None
    if output_formats:
        formats = [f.strip().lower() for f in output_formats.split(",")]

    async def run_batch() -> None:
        orchestrator = AnalysisOrchestrator()
        gemini_client = None
        if not skip_ai:
            try:
                from ai.gemini_client import GeminiClient
                gemini_client = GeminiClient()
            except Exception as e:
                console.print(f"[yellow]Warning: Could not initialize Gemini client: {e}[/yellow]")

        with next(get_db()) as db:
            for i, url in enumerate(valid_urls, 1):
                with Progress(
                    SpinnerColumn(),
                    TextColumn(f"[progress.description]Processing {i}/{len(valid_urls)}: {url}"),
                    console=console,
                ) as progress:
                    task = progress.add_task("Analyzing...", total=None)
                    store = await orchestrator.analyze_store(db, url)

                    if store.analysis_status == "completed":
                        generator = ReportGenerator(gemini_client=gemini_client)
                        await generator.generate_reports(db, store, formats)
                        console.print(f"[green]✓ Completed: {store.domain}[/green]")
                    else:
                        console.print(f"[red]✗ Failed: {url}[/red]")

        console.print(f"\n[bold green]Batch analysis complete![/bold green]")
        console.print(f"Processed {len(valid_urls)} stores")

    asyncio.run(run_batch())


@app.command()
def report(
    store_id: str = typer.Argument(..., help="Store ID to generate report for"),
    format: Optional[str] = typer.Option(
        None,
        "--format",
        "-f",
        help="Report format (json,markdown,pdf)",
    ),
) -> None:
    """Generate report for an existing analysis.

    Example:
        python app.py report <store-id>
    """
    setup_logging()

    from uuid import UUID

    try:
        store_uuid = UUID(store_id)
    except ValueError:
        console.print(f"[red]Error: Invalid store ID: {store_id}[/red]")
        raise typer.Exit(1)

    with next(get_db()) as db:
        from database.models.store import Store

        store = db.query(Store).filter(Store.id == store_uuid).first()

        if not store:
            console.print(f"[red]Error: Store not found: {store_id}[/red]")
            raise typer.Exit(1)

        formats = [format] if format else None
        generator = ReportGenerator()
        reports = asyncio.run(generator.generate_reports(db, store, formats))

        if reports:
            console.print(f"[green]Generated {len(reports)} report(s)[/green]")
            for report in reports:
                console.print(f"  - {report.format}: {report.file_path}")
        else:
            console.print("[yellow]No reports generated[/yellow]")


@app.command()
def export(
    store_id: str = typer.Argument(..., help="Store ID to export"),
    format: str = typer.Option(
        "csv",
        "--format",
        "-f",
        help="Export format (csv,json,sheets)",
    ),
) -> None:
    """Export analysis results.

    Example:
        python app.py export <store-id> --format csv
    """
    setup_logging()

    from uuid import UUID

    try:
        store_uuid = UUID(store_id)
    except ValueError:
        console.print(f"[red]Error: Invalid store ID: {store_id}[/red]")
        raise typer.Exit(1)

    with next(get_db()) as db:
        from database.models.store import Store

        store = db.query(Store).filter(Store.id == store_uuid).first()

        if not store:
            console.print(f"[red]Error: Store not found: {store_id}[/red]")
            raise typer.Exit(1)

        if format == "csv":
            exporter = CSVExporter()
            path = exporter.export_store_issues(db, store)
            console.print(f"[green]Exported to: {path}[/green]")

        elif format == "json":
            exporter = JSONExporter()
            path = exporter.export_store_data(db, store)
            console.print(f"[green]Exported to: {path}[/green]")

        elif format == "sheets":
            exporter = GoogleSheetsExporter()
            try:
                url = exporter.export_store_issues(db, store)
                console.print(f"[green]Exported to: {url}[/green]")
            except Exception as e:
                console.print(f"[red]Error exporting to Google Sheets: {e}[/red]")

        else:
            console.print(f"[red]Error: Unsupported format: {format}[/red]")
            raise typer.Exit(1)


@app.command()
def outreach(
    store_id: str = typer.Argument(..., help="Store ID to generate outreach for"),
    type: str = typer.Option(
        "email",
        "--type",
        "-t",
        help="Outreach type (email, linkedin)",
    ),
    recipient_name: Optional[str] = typer.Option(
        None,
        "--name",
        "-n",
        help="Recipient name",
    ),
) -> None:
    """Generate outreach content for a store.

    Example:
        python app.py outreach <store-id> --type email --name "John"
    """
    setup_logging()

    if not _check_api_keys():
        raise typer.Exit(1)

    from uuid import UUID

    try:
        store_uuid = UUID(store_id)
    except ValueError:
        console.print(f"[red]Error: Invalid store ID: {store_id}[/red]")
        raise typer.Exit(1)

    with next(get_db()) as db:
        from database.models.store import Store
        from database.models.issue import Issue
        from ai.gemini_client import GeminiClient

        store = db.query(Store).filter(Store.id == store_uuid).first()

        if not store:
            console.print(f"[red]Error: Store not found: {store_id}[/red]")
            raise typer.Exit(1)

        issues = db.query(Issue).filter(Issue.store_id == store.id).all()
        if not issues:
            console.print("[yellow]No issues found for this store. Run analysis first.[/yellow]")
            raise typer.Exit(1)

        store_data = {
            "url": store.url,
            "domain": store.domain,
            "overall_score": store.overall_score,
        }
        issues_data = [
            {
                "title": issue.title,
                "description": issue.description,
                "severity": issue.severity,
                "opportunity_score": issue.opportunity_score,
            }
            for issue in issues
        ]

        gemini_client = GeminiClient()

        with console.status("[bold blue]Generating outreach content...", spinner="dots"):
            if type == "email":
                content = asyncio.run(
                    gemini_client.generate_outreach_email(store_data, issues_data, recipient_name)
                )
                console.print("\n[bold green]Generated Email:[/bold green]\n")
                console.print(content)

                # Save to database
                from database.models.email import Email
                import re

                subject_match = re.search(r"Subject:\s*(.+)", content)
                subject = subject_match.group(1).strip() if subject_match else f"Opportunity for {store.domain}"
                body = re.sub(r"Subject:.*?\n\n?", "", content, flags=re.DOTALL).strip()

                email = Email(
                    store_id=store.id,
                    subject=subject,
                    email_type="cold_outreach",
                    recipient_name=recipient_name,
                    body=body,
                )
                db.add(email)
                db.commit()
                console.print(f"\n[green]Email saved to database (ID: {email.id})[/green]")

            elif type == "linkedin":
                content = asyncio.run(
                    gemini_client.generate_linkedin_message(store_data, issues_data, recipient_name)
                )
                console.print("\n[bold green]Generated LinkedIn Message:[/bold green]\n")
                console.print(content)

                # Save to database
                from database.models.email import Email

                email = Email(
                    store_id=store.id,
                    subject="LinkedIn Message",
                    email_type="linkedin",
                    recipient_name=recipient_name,
                    body=content,
                )
                db.add(email)
                db.commit()
                console.print(f"\n[green]Message saved to database (ID: {email.id})[/green]")

            else:
                console.print(f"[red]Error: Unsupported outreach type: {type}[/red]")
                raise typer.Exit(1)


# ============================================================================
# Qualification Commands
# ============================================================================


qualify_app = typer.Typer(
    name="qualify",
    help="Lead qualification and scoring commands.",
    no_args_is_help=True,
)
app.add_typer(qualify_app, name="qualify")


@qualify_app.command("lead")
def qualify_lead(
    store_id: str = typer.Argument(..., help="Store ID to qualify"),
    skip_ai: bool = typer.Option(
        False,
        "--skip-ai",
        help="Skip AI-generated content",
    ),
) -> None:
    """Qualify a single audited store.

    Example:
        python app.py qualify lead <store-id>
    """
    setup_logging()

    from uuid import UUID

    try:
        store_uuid = UUID(store_id)
    except ValueError:
        console.print(f"[red]Error: Invalid store ID: {store_id}[/red]")
        raise typer.Exit(1)

    with next(get_db()) as db:
        from database.models.store import Store
        from database.models.issue import Issue
        from database.models.page import Page
        from qualification.qualification_engine import QualificationEngine

        store = db.query(Store).filter(Store.id == store_uuid).first()

        if not store:
            console.print(f"[red]Error: Store not found: {store_id}[/red]")
            raise typer.Exit(1)

        if store.analysis_status != "completed":
            console.print(f"[yellow]Store has not been fully analyzed. Status: {store.analysis_status}[/yellow]")
            response = typer.confirm("Continue anyway?")
            if not response:
                raise typer.Exit(0)

        # Get issues
        issues = db.query(Issue).filter(Issue.store_id == store.id).all()
        if not issues:
            console.print("[yellow]No issues found for this store. Run analysis first.[/yellow]")
            raise typer.Exit(1)

        # Get pages
        pages = db.query(Page).filter(Page.store_id == store.id).all()
        pages_data = [
            {
                "url": p.url,
                "page_type": p.page_type,
                "html": p.html,
                "text_content": p.text_content,
            }
            for p in pages
        ]

        # Prepare store data
        store_data = {
            "domain": store.domain,
            "url": store.url,
            "overall_score": store.overall_score,
            "seo_score": store.seo_score,
            "technical_score": store.technical_score,
            "performance_score": store.performance_score,
            "accessibility_score": store.accessibility_score,
            "pages_crawled": store.pages_crawled,
            "contact_page": None,  # Will be populated from lead if exists
        }

        # Get lead data if exists
        from database.models.lead import Lead
        lead = db.query(Lead).filter(Lead.domain == store.domain).first()
        if lead:
            store_data["contact_page"] = lead.contact_page

        # Prepare issues data
        issues_data = [
            {
                "id": str(issue.id),
                "category": issue.category,
                "subcategory": issue.subcategory,
                "title": issue.title,
                "description": issue.description,
                "severity": issue.severity,
                "confidence": issue.confidence,
                "business_impact": issue.business_impact,
                "opportunity_score": issue.opportunity_score,
                "recommendation": issue.recommendation,
                "fix_difficulty": issue.fix_difficulty,
                "affected_url": issue.affected_url,
            }
            for issue in issues
        ]

        # Run qualification
        engine = QualificationEngine()

        with console.status("[bold blue]Qualifying lead...", spinner="dots"):
            qualified_lead = engine.qualify_lead(
                lead_id=str(store.id),
                domain=store.domain,
                store_name=store.shopify_shop_name or store.domain,
                store_data=store_data,
                issues=issues_data,
                pages=pages_data,
            )

        # Update or create lead
        if lead:
            lead.qualification_score = qualified_lead.qualification_score.overall_score
            lead.qualification_components = [c.to_dict() for c in qualified_lead.qualification_score.components]
            lead.pain_score = qualified_lead.pain_score.level.value
            lead.pain_reasoning = qualified_lead.pain_score.reasoning
            lead.priority_rank = qualified_lead.priority.rank.value
            lead.buying_signals = [s.to_dict() for s in qualified_lead.buying_signals]
            lead.contact_readiness = qualified_lead.contact_readiness.readiness_score
            lead.outreach_context = qualified_lead.outreach_context.to_dict()
            lead.audit_summary = qualified_lead.audit_summary
            lead.qualified_at = datetime.now()
            lead.status = "qualified"
            lead.audited = True
        else:
            from urllib.parse import urlparse
            parsed = urlparse(store.url)
            domain = parsed.netloc or parsed.path

            lead = Lead(
                domain=domain,
                url=store.url,
                store_name=store.shopify_shop_name or store.domain,
                shopify_detected=True,
                shopify_confidence=1.0,
                status="qualified",
                audited=True,
                qualification_score=qualified_lead.qualification_score.overall_score,
                qualification_components=[c.to_dict() for c in qualified_lead.qualification_score.components],
                pain_score=qualified_lead.pain_score.level.value,
                pain_reasoning=qualified_lead.pain_score.reasoning,
                priority_rank=qualified_lead.priority.rank.value,
                buying_signals=[s.to_dict() for s in qualified_lead.buying_signals],
                contact_readiness=qualified_lead.contact_readiness.readiness_score,
                outreach_context=qualified_lead.outreach_context.to_dict(),
                audit_summary=qualified_lead.audit_summary,
                qualified_at=datetime.now(),
            )
            db.add(lead)

        db.commit()

        # Display results
        _display_qualification_results(qualified_lead)


@qualify_app.command("batch")
def qualify_batch(
    min_qualification_score: float = typer.Option(
        0.0,
        "--min-score",
        help="Minimum qualification score (0-100)",
    ),
    min_pain: str = typer.Option(
        "low",
        "--min-pain",
        help="Minimum pain level (low, medium, high, critical)",
    ),
    limit: int = typer.Option(
        50,
        "--limit",
        help="Maximum number of leads to qualify",
    ),
) -> None:
    """Qualify multiple audited stores in batch.

    Example:
        python app.py qualify batch --min-score 50 --min-pain medium
    """
    setup_logging()

    with next(get_db()) as db:
        from database.models.store import Store
        from database.models.issue import Issue
        from database.models.page import Page
        from database.models.lead import Lead
        from qualification.qualification_engine import QualificationEngine

        # Get audited stores
        stores = db.query(Store).filter(Store.analysis_status == "completed").limit(limit).all()

        if not stores:
            console.print("[yellow]No audited stores found. Run analysis first.[/yellow]")
            raise typer.Exit(0)

        console.print(f"[bold blue]Qualifying {len(stores)} stores[/bold blue]\n")

        engine = QualificationEngine()
        qualified_count = 0
        rejected_count = 0

        for i, store in enumerate(stores, 1):
            with console.status(f"[bold blue]Qualifying {i}/{len(stores)}: {store.domain}", spinner="dots"):
                # Get issues
                issues = db.query(Issue).filter(Issue.store_id == store.id).all()
                if not issues:
                    rejected_count += 1
                    continue

                # Get pages
                pages = db.query(Page).filter(Page.store_id == store.id).all()
                pages_data = [
                    {
                        "url": p.url,
                        "page_type": p.page_type,
                        "html": p.html,
                        "text_content": p.text_content,
                    }
                    for p in pages
                ]

                # Prepare store data
                store_data = {
                    "domain": store.domain,
                    "url": store.url,
                    "overall_score": store.overall_score,
                    "seo_score": store.seo_score,
                    "technical_score": store.technical_score,
                    "performance_score": store.performance_score,
                    "accessibility_score": store.accessibility_score,
                    "pages_crawled": store.pages_crawled,
                    "contact_page": None,
                }

                lead = db.query(Lead).filter(Lead.domain == store.domain).first()
                if lead:
                    store_data["contact_page"] = lead.contact_page

                issues_data = [
                    {
                        "id": str(issue.id),
                        "category": issue.category,
                        "subcategory": issue.subcategory,
                        "title": issue.title,
                        "description": issue.description,
                        "severity": issue.severity,
                        "confidence": issue.confidence,
                        "business_impact": issue.business_impact,
                        "opportunity_score": issue.opportunity_score,
                        "recommendation": issue.recommendation,
                        "fix_difficulty": issue.fix_difficulty,
                        "affected_url": issue.affected_url,
                    }
                    for issue in issues
                ]

                try:
                    qualified_lead = engine.qualify_lead(
                        lead_id=str(store.id),
                        domain=store.domain,
                        store_name=store.shopify_shop_name or store.domain,
                        store_data=store_data,
                        issues=issues_data,
                        pages=pages_data,
                    )

                    # Check thresholds
                    if qualified_lead.qualification_score.overall_score < min_qualification_score:
                        rejected_count += 1
                        continue

                    pain_levels = {"low": 1, "medium": 2, "high": 3, "critical": 4}
                    min_pain_level = pain_levels.get(min_pain, 1)
                    current_pain_level = pain_levels.get(qualified_lead.pain_score.level.value, 1)

                    if current_pain_level < min_pain_level:
                        rejected_count += 1
                        continue

                    # Update or create lead
                    if lead:
                        lead.qualification_score = qualified_lead.qualification_score.overall_score
                        lead.qualification_components = [c.to_dict() for c in qualified_lead.qualification_score.components]
                        lead.pain_score = qualified_lead.pain_score.level.value
                        lead.pain_reasoning = qualified_lead.pain_score.reasoning
                        lead.priority_rank = qualified_lead.priority.rank.value
                        lead.buying_signals = [s.to_dict() for s in qualified_lead.buying_signals]
                        lead.contact_readiness = qualified_lead.contact_readiness.readiness_score
                        lead.outreach_context = qualified_lead.outreach_context.to_dict()
                        lead.audit_summary = qualified_lead.audit_summary
                        lead.qualified_at = datetime.now()
                        lead.status = "qualified"
                        lead.audited = True
                    else:
                        from urllib.parse import urlparse
                        parsed = urlparse(store.url)
                        domain = parsed.netloc or parsed.path

                        lead = Lead(
                            domain=domain,
                            url=store.url,
                            store_name=store.shopify_shop_name or store.domain,
                            shopify_detected=True,
                            shopify_confidence=1.0,
                            status="qualified",
                            audited=True,
                            qualification_score=qualified_lead.qualification_score.overall_score,
                            qualification_components=[c.to_dict() for c in qualified_lead.qualification_score.components],
                            pain_score=qualified_lead.pain_score.level.value,
                            pain_reasoning=qualified_lead.pain_score.reasoning,
                            priority_rank=qualified_lead.priority.rank.value,
                            buying_signals=[s.to_dict() for s in qualified_lead.buying_signals],
                            contact_readiness=qualified_lead.contact_readiness.readiness_score,
                            outreach_context=qualified_lead.outreach_context.to_dict(),
                            audit_summary=qualified_lead.audit_summary,
                            qualified_at=datetime.now(),
                        )
                        db.add(lead)

                    db.commit()
                    qualified_count += 1

                except Exception as e:
                    console.print(f"[red]Error qualifying {store.domain}: {e}[/red]")
                    rejected_count += 1

        console.print(f"\n[bold green]Batch qualification complete![/bold green]")
        console.print(f"  Qualified: {qualified_count}")
        console.print(f"  Rejected: {rejected_count}")


@qualify_app.command("stats")
def qualify_stats() -> None:
    """Show qualification statistics.

    Example:
        python app.py qualify stats
    """
    setup_logging()

    with next(get_db()) as db:
        from database.models.lead import Lead
        from sqlalchemy import func

        total_leads = db.query(Lead).count()
        qualified_leads = db.query(Lead).filter(Lead.qualification_score.isnot(None)).count()

        if total_leads == 0:
            console.print("[yellow]No leads found.[/yellow]")
            return

        # Qualification score stats
        qual_scores = [lead.qualification_score for lead in db.query(Lead).all() if lead.qualification_score is not None]
        avg_qual_score = sum(qual_scores) / len(qual_scores) if qual_scores else 0
        high_qual = sum(1 for s in qual_scores if s >= 70)
        medium_qual = sum(1 for s in qual_scores if 40 <= s < 70)
        low_qual = sum(1 for s in qual_scores if s < 40)

        # Pain level stats
        pain_counts = {}
        for lead in db.query(Lead).filter(Lead.pain_score.isnot(None)).all():
            pain = lead.pain_score
            pain_counts[pain] = pain_counts.get(pain, 0) + 1

        # Priority rank stats
        rank_counts = {}
        for lead in db.query(Lead).filter(Lead.priority_rank.isnot(None)).all():
            rank = lead.priority_rank
            rank_counts[rank] = rank_counts.get(rank, 0) + 1

        # Contact readiness stats
        readiness_scores = [lead.contact_readiness for lead in db.query(Lead).all() if lead.contact_readiness is not None]
        avg_readiness = sum(readiness_scores) / len(readiness_scores) if readiness_scores else 0

        # Display stats
        console.print("\n[bold green]Qualification Statistics[/bold green]\n")

        # Overview
        table = Table(title="Overview")
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="green")
        table.add_row("Total Leads", str(total_leads))
        table.add_row("Qualified Leads", str(qualified_leads))
        table.add_row("Average Qualification Score", f"{avg_qual_score:.1f}/100")
        table.add_row("Average Contact Readiness", f"{avg_readiness:.1f}%")
        console.print(table)

        # Qualification breakdown
        console.print("\n[bold]Qualification Score Distribution:[/bold]")
        console.print(f"  High (70+): {high_qual}")
        console.print(f"  Medium (40-69): {medium_qual}")
        console.print(f"  Low (<40): {low_qual}")

        # Pain breakdown
        if pain_counts:
            console.print("\n[bold]Pain Level Distribution:[/bold]")
            for pain, count in sorted(pain_counts.items()):
                console.print(f"  {pain}: {count}")

        # Priority breakdown
        if rank_counts:
            console.print("\n[bold]Priority Rank Distribution:[/bold]")
            for rank, count in sorted(rank_counts.items()):
                console.print(f"  {rank}: {count}")


def _display_qualification_results(qualified_lead: QualifiedLead) -> None:
    """Display qualification results in the console.

    Args:
        qualified_lead: Qualified lead to display.
    """
    from rich.panel import Panel

    # Overview
    console.print("\n[bold green]Qualification Complete![/bold green]\n")

    overview = Table(title="Qualification Overview")
    overview.add_column("Metric", style="cyan")
    overview.add_column("Value", style="green")
    overview.add_row("Domain", qualified_lead.domain)
    overview.add_row("Store", qualified_lead.store_name)
    overview.add_row("Qualification Score", f"{qualified_lead.qualification_score.overall_score:.1f}/100")
    overview.add_row("Pain Level", qualified_lead.pain_score.level.value.upper())
    overview.add_row("Priority Rank", qualified_lead.priority.rank.value)
    overview.add_row("Buying Signals", str(len(qualified_lead.buying_signals)))
    overview.add_row("Contact Readiness", f"{qualified_lead.contact_readiness.readiness_score:.1f}%")
    console.print(overview)

    # Components
    console.print("\n[bold]Score Components:[/bold]")
    for component in qualified_lead.qualification_score.components:
        console.print(f"  {component.name}: {component.score:.1f}/{component.max_score} ({component.percentage:.0f}%)")
        console.print(f"    {component.explanation}")

    # Buying signals
    if qualified_lead.buying_signals:
        console.print("\n[bold]Buying Signals:[/bold]")
        for signal in qualified_lead.buying_signals:
            console.print(f"  - {signal.signal_type}: {signal.description}")
            console.print(f"    Confidence: {signal.confidence:.0%}, Impact: {signal.business_impact:.0%}")

    # Pain reasoning
    console.print(f"\n[bold]Pain Assessment:[/bold] {qualified_lead.pain_score.level.value.upper()}")
    console.print(f"  {qualified_lead.pain_score.reasoning}")

    # Priority
    console.print(f"\n[bold]Priority:[/bold] Rank {qualified_lead.priority.rank.value}")
    console.print(f"  Why contact: {qualified_lead.priority.why_worth_contacting}")
    console.print(f"  First talking point: {qualified_lead.priority.first_talking_point}")
    console.print(f"  Recommended section: {qualified_lead.priority.recommended_audit_section}")

    # Outreach context
    console.print("\n[bold]Outreach Context:[/bold]")
    console.print(f"  Opening: {qualified_lead.outreach_context.best_opening_sentence}")
    console.print(f"  Value prop: {qualified_lead.outreach_context.best_value_proposition}")
    console.print(f"  Follow-up: {qualified_lead.outreach_context.recommended_follow_up_angle}")

    if qualified_lead.outreach_context.suggested_subject_lines:
        console.print("\n[bold]Suggested Subject Lines:[/bold]")
        for subject in qualified_lead.outreach_context.suggested_subject_lines:
            console.print(f"  - {subject}")


email_app = typer.Typer(
    name="email",
    help="Email management commands.",
    no_args_is_help=True,
)
app.add_typer(email_app, name="email")


@email_app.command("send")
def email_send(
    email_id: str = typer.Argument(..., help="Email ID to send"),
    to_address: Optional[str] = typer.Option(
        None,
        "--to",
        "-t",
        help="Recipient email address",
    ),
) -> None:
    """Send a generated email via SMTP.

    Example:
        python app.py email send <email-id> --to recipient@example.com
    """
    setup_logging()

    from uuid import UUID

    try:
        email_uuid = UUID(email_id)
    except ValueError:
        console.print(f"[red]Error: Invalid email ID: {email_id}[/red]")
        raise typer.Exit(1)

    # Check SMTP configuration
    if not settings.smtp_user or not settings.smtp_password:
        console.print("[red]Error: SMTP not configured.[/red]")
        console.print("[yellow]Please set SMTP_USER and SMTP_PASSWORD in your .env file.[/yellow]")
        raise typer.Exit(1)

    with next(get_db()) as db:
        from database.models.email import Email

        email = db.query(Email).filter(Email.id == email_uuid).first()

        if not email:
            console.print(f"[red]Error: Email not found: {email_id}[/red]")
            raise typer.Exit(1)

        if email.is_sent:
            console.print(f"[yellow]Email already sent at: {email.sent_at}[/yellow]")
            response = typer.confirm("Send again?")
            if not response:
                raise typer.Exit(0)

        recipient = to_address or email.recipient_email
        if not recipient:
            console.print("[red]Error: No recipient email address provided.[/red]")
            console.print("[yellow]Use --to to specify recipient email.[/yellow]")
            raise typer.Exit(1)

        try:
            import smtplib
            from email.mime.text import MIMEText
            from email.mime.multipart import MIMEMultipart

            msg = MIMEMultipart()
            msg["From"] = settings.smtp_from
            msg["To"] = recipient
            msg["Subject"] = email.subject

            body = email.body
            msg.attach(MIMEText(body, "plain"))

            with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as server:
                server.starttls()
                server.login(settings.smtp_user, settings.smtp_password)
                server.send_message(msg)

            email.is_sent = True
            email.sent_at = datetime.now()
            email.recipient_email = recipient
            db.commit()

            console.print(f"[green]Email sent successfully to {recipient}[/green]")

        except Exception as e:
            console.print(f"[red]Error sending email: {e}[/red]")
            email.send_error = str(e)
            db.commit()
            raise typer.Exit(1)


@app.command()
def stores(
    action: str = typer.Argument(..., help="Action: list, show, delete"),
    store_id: Optional[str] = typer.Option(
        None,
        "--id",
        "-i",
        help="Store ID (required for show and delete)",
    ),
) -> None:
    """Manage stores.

    Example:
        python app.py stores list
        python app.py stores show <store-id>
        python app.py stores delete <store-id>
    """
    setup_logging()

    with next(get_db()) as db:
        from database.models.store import Store
        from database.models.issue import Issue

        if action == "list":
            stores = db.query(Store).order_by(Store.created_at.desc()).all()

            if not stores:
                console.print("[yellow]No stores found.[/yellow]")
                return

            table = Table(title="Stores")
            table.add_column("ID", style="cyan")
            table.add_column("Domain", style="green")
            table.add_column("Status", style="yellow")
            table.add_column("Pages", style="blue")
            table.add_column("Score", style="magenta")
            table.add_column("Last Analyzed", style="white")

            for store in stores:
                table.add_row(
                    str(store.id)[:8],
                    store.domain,
                    store.analysis_status,
                    str(store.pages_crawled),
                    f"{store.overall_score:.1f}" if store.overall_score else "N/A",
                    store.last_analyzed_at.strftime("%Y-%m-%d %H:%M") if store.last_analyzed_at else "Never",
                )

            console.print(table)
            console.print(f"\n[blue]Total stores: {len(stores)}[/blue]")

        elif action == "show":
            if not store_id:
                console.print("[red]Error: --id is required for show action[/red]")
                raise typer.Exit(1)

            from uuid import UUID

            try:
                store_uuid = UUID(store_id)
            except ValueError:
                console.print(f"[red]Error: Invalid store ID: {store_id}[/red]")
                raise typer.Exit(1)

            store = db.query(Store).filter(Store.id == store_uuid).first()

            if not store:
                console.print(f"[red]Error: Store not found: {store_id}[/red]")
                raise typer.Exit(1)

            # Store info
            table = Table(title=f"Store: {store.domain}")
            table.add_column("Property", style="cyan")
            table.add_column("Value", style="green")

            table.add_row("ID", str(store.id))
            table.add_row("URL", store.url)
            table.add_row("Domain", store.domain)
            table.add_row("Platform", store.platform)
            table.add_row("Crawl Status", store.crawl_status)
            table.add_row("Analysis Status", store.analysis_status)
            table.add_row("Pages Crawled", str(store.pages_crawled))
            table.add_row("Overall Score", f"{store.overall_score:.1f}/100" if store.overall_score else "N/A")
            table.add_row("SEO Score", f"{store.seo_score:.1f}/100" if store.seo_score else "N/A")
            table.add_row("Technical Score", f"{store.technical_score:.1f}/100" if store.technical_score else "N/A")
            table.add_row("Performance Score", f"{store.performance_score:.1f}/100" if store.performance_score else "N/A")
            table.add_row("Accessibility Score", f"{store.accessibility_score:.1f}/100" if store.accessibility_score else "N/A")
            table.add_row("Created At", store.created_at.strftime("%Y-%m-%d %H:%M:%S"))
            table.add_row("Last Crawled", store.last_crawled_at.strftime("%Y-%m-%d %H:%M:%S") if store.last_crawled_at else "Never")
            table.add_row("Last Analyzed", store.last_analyzed_at.strftime("%Y-%m-%d %H:%M:%S") if store.last_analyzed_at else "Never")

            console.print(table)

            # Issues summary
            issues = db.query(Issue).filter(Issue.store_id == store.id).all()
            if issues:
                console.print(f"\n[bold]Issues ({len(issues)} total):[/bold]")
                for severity in ["critical", "high", "medium", "low", "info"]:
                    count = sum(1 for i in issues if i.severity == severity)
                    if count > 0:
                        console.print(f"  {severity.upper()}: {count}")

        elif action == "delete":
            if not store_id:
                console.print("[red]Error: --id is required for delete action[/red]")
                raise typer.Exit(1)

            from uuid import UUID

            try:
                store_uuid = UUID(store_id)
            except ValueError:
                console.print(f"[red]Error: Invalid store ID: {store_id}[/red]")
                raise typer.Exit(1)

            store = db.query(Store).filter(Store.id == store_uuid).first()

            if not store:
                console.print(f"[red]Error: Store not found: {store_id}[/red]")
                raise typer.Exit(1)

            response = typer.confirm(f"Are you sure you want to delete store '{store.domain}' and all associated data?")
            if not response:
                console.print("[yellow]Cancelled.[/yellow]")
                return

            # Delete associated data
            db.query(Issue).filter(Issue.store_id == store.id).delete()
            db.query(Page).filter(Page.store_id == store.id).delete()
            db.query(Report).filter(Report.store_id == store.id).delete()
            db.query(Email).filter(Email.store_id == store.id).delete()
            db.delete(store)
            db.commit()

            console.print(f"[green]Store '{store.domain}' deleted successfully.[/green]")

        else:
            console.print(f"[red]Error: Unknown action: {action}[/red]")
            console.print("[yellow]Valid actions: list, show, delete[/yellow]")
            raise typer.Exit(1)


@app.command()
def init() -> None:
    """Initialize the database."""
    setup_logging()

    console.print("[bold blue]Initializing database...[/bold blue]")

    try:
        init_db()
        console.print("[green]Database initialized successfully![/green]")
    except Exception as e:
        console.print(f"[red]Error initializing database: {e}[/red]")
        raise typer.Exit(1)


def _display_results(store, reports, csv_path, json_path) -> None:
    """Display analysis results.

    Args:
        store: Store model.
        reports: List of generated reports.
        csv_path: Path to CSV export.
        json_path: Path to JSON export.
    """
    console.print("\n[bold green]Analysis Complete![/bold green]\n")

    # Store info
    table = Table(title="Store Analysis Results")
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="green")

    table.add_row("Store", store.domain)
    table.add_row("URL", store.url)
    table.add_row("Pages Crawled", str(store.pages_crawled))
    table.add_row("Overall Score", f"{store.overall_score:.1f}/100" if store.overall_score else "N/A")
    table.add_row("SEO Score", f"{store.seo_score:.1f}/100" if store.seo_score else "N/A")
    table.add_row("Technical Score", f"{store.technical_score:.1f}/100" if store.technical_score else "N/A")
    table.add_row("Performance Score", f"{store.performance_score:.1f}/100" if store.performance_score else "N/A")
    table.add_row("Accessibility Score", f"{store.accessibility_score:.1f}/100" if store.accessibility_score else "N/A")

    console.print(table)

    # Reports
    if reports:
        console.print("\n[bold]Generated Reports:[/bold]")
        for report in reports:
            console.print(f"  - {report.format.upper()}: {report.file_path}")

    # Exports
    console.print("\n[bold]Exports:[/bold]")
    console.print(f"  - CSV: {csv_path}")
    console.print(f"  - JSON: {json_path}")


# ============================================================================
# Discovery Commands
# ============================================================================


@app.command()
def discover(
    provider: str = typer.Argument(..., help="Provider: csv, manual, search, directory, bing_search, brave_search, common_crawl, business_directory, shopify_directory"),
    input_file: Optional[str] = typer.Option(
        None,
        "--input",
        "-i",
        help="Input file path (for CSV provider)",
    ),
    urls: Optional[str] = typer.Option(
        None,
        "--urls",
        "-u",
        help="Comma-separated URLs (for manual provider)",
    ),
    query: Optional[str] = typer.Option(
        None,
        "--query",
        "-q",
        help="Search query (for search providers)",
    ),
    country: Optional[str] = typer.Option(
        None,
        "--country",
        "-c",
        help="Filter by country code (e.g., US, GB, CA)",
    ),
    language: Optional[str] = typer.Option(
        None,
        "--language",
        "-l",
        help="Filter by language code (e.g., en, fr, de)",
    ),
    niche: Optional[str] = typer.Option(
        None,
        "--niche",
        "-n",
        help="Filter by niche (e.g., fashion, electronics)",
    ),
    keywords: Optional[str] = typer.Option(
        None,
        "--keywords",
        "-k",
        help="Additional keywords for search",
    ),
    max_results: int = typer.Option(
        50,
        "--max-results",
        "-m",
        help="Maximum number of results to fetch",
    ),
    min_confidence: float = typer.Option(
        0.5,
        "--min-confidence",
        help="Minimum Shopify confidence score (0.0-1.0)",
    ),
    min_priority: float = typer.Option(
        0.0,
        "--min-priority",
        help="Minimum priority score (0.0-100.0)",
    ),
    save: bool = typer.Option(
        False,
        "--save",
        help="Save qualified leads to database",
    ),
) -> None:
    """Discover potential Shopify leads using various providers.

    Example:
        python app.py discover csv --input stores.csv --country US --niche fashion
        python app.py discover manual --urls "https://example.com,https://test.com"
        python app.py discover search --query "shopify stores" --min-confidence 0.7
        python app.py discover bing_search --query "pet store uk" --niche pet
        python app.py discover brave_search --query "fashion shop australia"
    """
    setup_logging()

    from discovery.engine import DiscoveryEngine
    from discovery.filters import FilterConfig
    from discovery.providers import (
        CSVProvider, ManualProvider, SearchProvider, DirectoryProvider,
        BingSearchProvider, BraveSearchProvider, CommonCrawlProvider,
        BusinessDirectoryProvider, ShopifyDirectoryProvider,
    )
    from database.models.lead import Lead, LeadStatus
    from database.connection import get_db

    # Initialize discovery engine
    engine = DiscoveryEngine()

    # Register provider
    provider_instance = _create_provider(
        provider, input_file, urls, query, country, language, niche, keywords, max_results
    )

    if provider_instance is None:
        console.print(f"[red]Error: Unknown provider: {provider}[/red]")
        console.print("[yellow]Valid providers: csv, manual, search, directory, bing_search, brave_search, common_crawl, business_directory, shopify_directory[/yellow]")
        raise typer.Exit(1)

    engine.register_provider(provider_instance)

    # Configure filters
    filter_config = FilterConfig(
        country=country,
        language=language,
        niche=niche,
        min_shopify_confidence=min_confidence,
        min_priority_score=min_priority,
    )

    console.print(f"[bold blue]Discovering leads with provider: {provider}[/bold blue]")
    console.print(f"[dim]Filters: country={country}, language={language}, niche={niche}, "
                  f"min_confidence={min_confidence}, min_priority={min_priority}[/dim]\n")

    # Run discovery
    try:
        results = engine.discover(provider_instance, filter_config)
    except Exception as e:
        console.print(f"[red]Error during discovery: {e}[/red]")
        raise typer.Exit(1)

    # Display results
    qualified = [r for r in results if r.priority_score and r.priority_score.score >= min_priority]
    rejected = [r for r in results if r.priority_score and r.priority_score.score < min_priority]

    console.print(f"\n[bold green]Discovery Complete![/bold green]")
    console.print(f"  Total discovered: {len(results)}")
    console.print(f"  Qualified: {len(qualified)}")
    console.print(f"  Rejected: {len(rejected)}")

    if qualified:
        # Display qualified leads
        table = Table(title="Qualified Leads")
        table.add_column("Domain", style="green")
        table.add_column("Shopify", style="cyan")
        table.add_column("Priority", style="magenta")
        table.add_column("Country", style="yellow")
        table.add_column("Niche", style="blue")

        for lead in sorted(qualified, key=lambda x: x.priority_score.score if x.priority_score else 0, reverse=True):
            table.add_row(
                lead.website,
                f"{lead.shopify_confidence:.0%}",
                f"{lead.priority_score.score:.1f}" if lead.priority_score else "N/A",
                lead.country or "N/A",
                lead.niche or "N/A",
            )

        console.print(table)

        # Save to database if requested
        if save:
            with next(get_db()) as db:
                saved_count = 0
                for lead in qualified:
                    # Check if lead already exists
                    from urllib.parse import urlparse
                    domain = urlparse(lead.website).netloc or lead.website
                    existing = db.query(Lead).filter(Lead.domain == domain).first()
                    if existing:
                        # Update existing lead
                        existing.shopify_confidence = lead.shopify_confidence
                        existing.priority_score = lead.priority_score.score if lead.priority_score else 0
                        existing.country = lead.country
                        existing.language = lead.language
                        existing.niche = lead.niche
                        existing.status = LeadStatus.QUALIFIED
                        existing.updated_at = datetime.now()
                    else:
                        # Create new lead
                        db_lead = Lead(
                            domain=domain,
                            url=lead.website,
                            shopify_confidence=lead.shopify_confidence,
                            priority_score=lead.priority_score.score if lead.priority_score else 0,
                            country=lead.country,
                            language=lead.language,
                            niche=lead.niche,
                            status=LeadStatus.NEW,
                        )
                        db.add(db_lead)
                    saved_count += 1

                db.commit()
                console.print(f"\n[green]Saved {saved_count} leads to database[/green]")

    if rejected:
        console.print(f"\n[dim]Rejected leads (below priority threshold):[/dim]")
        for lead in rejected:
            score = lead.priority_score.score if lead.priority_score else 0
            console.print(f"  [dim]{lead.website} - Score: {score:.1f}[/dim]")


def _create_provider(
    provider: str,
    input_file: Optional[str],
    urls: Optional[str],
    query: Optional[str],
    country: Optional[str],
    language: Optional[str],
    niche: Optional[str],
    keywords: Optional[str],
    max_results: int,
) -> Any:
    """Create a provider instance based on provider name.

    Args:
        provider: Provider name.
        input_file: Input file path (for CSV).
        urls: Comma-separated URLs (for manual).
        query: Search query.
        country: Country code.
        language: Language code.
        niche: Niche keyword.
        keywords: Additional keywords.
        max_results: Maximum results.

    Returns:
        Provider instance or None if unknown.
    """
    if provider == "csv":
        if not input_file:
            return None
        return CSVProvider()
    elif provider == "manual":
        if not urls:
            return None
        url_list = [u.strip() for u in urls.split(",") if u.strip()]
        return ManualProvider(url_list)
    elif provider == "search":
        if not query:
            return None
        return SearchProvider()
    elif provider == "directory":
        return DirectoryProvider()
    elif provider == "bing_search":
        return BingSearchProvider()
    elif provider == "brave_search":
        return BraveSearchProvider()
    elif provider == "common_crawl":
        return CommonCrawlProvider()
    elif provider == "business_directory":
        return BusinessDirectoryProvider()
    elif provider == "shopify_directory":
        return ShopifyDirectoryProvider()
    return None


@app.command()
def leads(
    action: str = typer.Argument(..., help="Action: list, show, delete, export"),
    lead_id: Optional[str] = typer.Option(
        None,
        "--id",
        "-i",
        help="Lead ID (required for show and delete)",
    ),
    status: Optional[str] = typer.Option(
        None,
        "--status",
        "-s",
        help="Filter by status (new, qualified, audited, contacted, converted, rejected)",
    ),
    min_priority: Optional[float] = typer.Option(
        None,
        "--min-priority",
        help="Filter by minimum priority score",
    ),
    export_path: Optional[str] = typer.Option(
        None,
        "--export",
        "-e",
        help="Export path (for export action)",
    ),
) -> None:
    """Manage discovered leads.

    Example:
        python app.py leads list
        python app.py leads list --status qualified --min-priority 50
        python app.py leads show <lead-id>
        python app.py leads delete <lead-id>
        python app.py leads export --export leads.csv
    """
    setup_logging()

    from database.models.lead import Lead, LeadStatus
    from database.connection import get_db

    with next(get_db()) as db:
        if action == "list":
            query = db.query(Lead)

            if status:
                try:
                    status_enum = LeadStatus(status.lower())
                    query = query.filter(Lead.status == status_enum)
                except ValueError:
                    console.print(f"[red]Error: Invalid status: {status}[/red]")
                    console.print("[yellow]Valid statuses: new, qualified, audited, contacted, converted, rejected[/yellow]")
                    raise typer.Exit(1)

            if min_priority is not None:
                query = query.filter(Lead.priority_score >= min_priority)

            leads = query.order_by(Lead.priority_score.desc()).all()

            if not leads:
                console.print("[yellow]No leads found.[/yellow]")
                return

            table = Table(title="Discovered Leads")
            table.add_column("ID", style="cyan")
            table.add_column("Domain", style="green")
            table.add_column("Status", style="yellow")
            table.add_column("Shopify", style="blue")
            table.add_column("Priority", style="magenta")
            table.add_column("Country", style="white")
            table.add_column("Niche", style="white")
            table.add_column("Created", style="dim")

            for lead in leads:
                table.add_row(
                    str(lead.id)[:8],
                    lead.domain,
                    lead.status.value,
                    f"{lead.shopify_confidence:.0%}",
                    f"{lead.priority_score:.1f}",
                    lead.country or "N/A",
                    lead.niche or "N/A",
                    lead.created_at.strftime("%Y-%m-%d"),
                )

            console.print(table)
            console.print(f"\n[blue]Total leads: {len(leads)}[/blue]")

        elif action == "show":
            if not lead_id:
                console.print("[red]Error: --id is required for show action[/red]")
                raise typer.Exit(1)

            from uuid import UUID

            try:
                lead_uuid = UUID(lead_id)
            except ValueError:
                console.print(f"[red]Error: Invalid lead ID: {lead_id}[/red]")
                raise typer.Exit(1)

            lead = db.query(Lead).filter(Lead.id == lead_uuid).first()

            if not lead:
                console.print(f"[red]Error: Lead not found: {lead_id}[/red]")
                raise typer.Exit(1)

            table = Table(title=f"Lead: {lead.domain}")
            table.add_column("Property", style="cyan")
            table.add_column("Value", style="green")

            table.add_row("ID", str(lead.id))
            table.add_row("Domain", lead.domain)
            table.add_row("URL", lead.url)
            table.add_row("Status", lead.status.value)
            table.add_row("Shopify Confidence", f"{lead.shopify_confidence:.0%}")
            table.add_row("Priority Score", f"{lead.priority_score:.1f}/100")
            table.add_row("Country", lead.country or "N/A")
            table.add_row("Language", lead.language or "N/A")
            table.add_row("Niche", lead.niche or "N/A")
            table.add_row("Contact Email", lead.contact_email or "N/A")
            table.add_row("Created At", lead.created_at.strftime("%Y-%m-%d %H:%M:%S"))
            table.add_row("Updated At", lead.updated_at.strftime("%Y-%m-%d %H:%M:%S"))

            console.print(table)

        elif action == "delete":
            if not lead_id:
                console.print("[red]Error: --id is required for delete action[/red]")
                raise typer.Exit(1)

            from uuid import UUID

            try:
                lead_uuid = UUID(lead_id)
            except ValueError:
                console.print(f"[red]Error: Invalid lead ID: {lead_id}[/red]")
                raise typer.Exit(1)

            lead = db.query(Lead).filter(Lead.id == lead_uuid).first()

            if not lead:
                console.print(f"[red]Error: Lead not found: {lead_id}[/red]")
                raise typer.Exit(1)

            response = typer.confirm(f"Are you sure you want to delete lead '{lead.domain}'?")
            if not response:
                console.print("[yellow]Cancelled.[/yellow]")
                return

            db.delete(lead)
            db.commit()

            console.print(f"[green]Lead '{lead.domain}' deleted successfully.[/green]")

        elif action == "export":
            import csv
            import os

            query = db.query(Lead)

            if status:
                try:
                    status_enum = LeadStatus(status.lower())
                    query = query.filter(Lead.status == status_enum)
                except ValueError:
                    console.print(f"[red]Error: Invalid status: {status}[/red]")
                    raise typer.Exit(1)

            if min_priority is not None:
                query = query.filter(Lead.priority_score >= min_priority)

            leads = query.order_by(Lead.priority_score.desc()).all()

            if not leads:
                console.print("[yellow]No leads to export.[/yellow]")
                return

            export_path = export_path or "leads_export.csv"

            with open(export_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow([
                    "ID", "Domain", "URL", "Status", "Shopify Confidence",
                    "Priority Score", "Country", "Language", "Niche",
                    "Contact Email", "Created At", "Updated At"
                ])
                for lead in leads:
                    writer.writerow([
                        str(lead.id),
                        lead.domain,
                        lead.url,
                        lead.status.value,
                        f"{lead.shopify_confidence:.2f}",
                        f"{lead.priority_score:.2f}",
                        lead.country or "",
                        lead.language or "",
                        lead.niche or "",
                        lead.contact_email or "",
                        lead.created_at.isoformat(),
                        lead.updated_at.isoformat(),
                    ])

            console.print(f"[green]Exported {len(leads)} leads to {export_path}[/green]")

        else:
            console.print(f"[red]Error: Unknown action: {action}[/red]")
            console.print("[yellow]Valid actions: list, show, delete, export[/yellow]")
            raise typer.Exit(1)


# ============================================================================
# New Discovery Commands
# ============================================================================


@app.command(name="discover-search")
def discover_search(
    query: str = typer.Argument(..., help="Search query (e.g., 'pet store uk')"),
    provider: str = typer.Option(
        "bing_search",
        "--provider",
        "-p",
        help="Search provider: bing_search, brave_search, common_crawl",
    ),
    country: Optional[str] = typer.Option(
        None,
        "--country",
        "-c",
        help="Filter by country code (e.g., US, GB, CA)",
    ),
    language: Optional[str] = typer.Option(
        None,
        "--language",
        "-l",
        help="Filter by language code (e.g., en, fr, de)",
    ),
    niche: Optional[str] = typer.Option(
        None,
        "--niche",
        "-n",
        help="Filter by niche (e.g., fashion, electronics)",
    ),
    keywords: Optional[str] = typer.Option(
        None,
        "--keywords",
        "-k",
        help="Additional keywords",
    ),
    max_results: int = typer.Option(
        50,
        "--max-results",
        "-m",
        help="Maximum number of results",
    ),
    min_confidence: float = typer.Option(
        0.5,
        "--min-confidence",
        help="Minimum Shopify confidence score (0.0-1.0)",
    ),
    min_priority: float = typer.Option(
        0.0,
        "--min-priority",
        help="Minimum priority score (0.0-100.0)",
    ),
    save: bool = typer.Option(
        False,
        "--save",
        help="Save qualified leads to database",
    ),
) -> None:
    """Discover Shopify stores using search engines.

    Example:
        python app.py discover-search "pet store uk" --niche pet --country GB
        python app.py discover-search "fashion shop australia" --provider brave_search
    """
    setup_logging()
    _run_discovery(
        provider=provider,
        query=query,
        country=country,
        language=language,
        niche=niche,
        keywords=keywords,
        max_results=max_results,
        min_confidence=min_confidence,
        min_priority=min_priority,
        save=save,
    )


@app.command(name="discover-niche")
def discover_niche(
    niche: str = typer.Argument(..., help="Niche to search for (e.g., fashion, electronics)"),
    provider: str = typer.Option(
        "bing_search",
        "--provider",
        "-p",
        help="Search provider: bing_search, brave_search, common_crawl",
    ),
    country: Optional[str] = typer.Option(
        None,
        "--country",
        "-c",
        help="Filter by country code",
    ),
    language: Optional[str] = typer.Option(
        None,
        "--language",
        "-l",
        help="Filter by language code",
    ),
    keywords: Optional[str] = typer.Option(
        None,
        "--keywords",
        "-k",
        help="Additional keywords",
    ),
    max_results: int = typer.Option(
        50,
        "--max-results",
        "-m",
        help="Maximum number of results",
    ),
    min_confidence: float = typer.Option(
        0.5,
        "--min-confidence",
        help="Minimum Shopify confidence score (0.0-1.0)",
    ),
    min_priority: float = typer.Option(
        0.0,
        "--min-priority",
        help="Minimum priority score (0.0-100.0)",
    ),
    save: bool = typer.Option(
        False,
        "--save",
        help="Save qualified leads to database",
    ),
) -> None:
    """Discover Shopify stores by niche.

    Example:
        python app.py discover-niche fashion --country US
        python app.py discover-niche pet --country GB --language en
    """
    setup_logging()
    _run_discovery(
        provider=provider,
        query=niche,
        country=country,
        language=language,
        niche=niche,
        keywords=keywords,
        max_results=max_results,
        min_confidence=min_confidence,
        min_priority=min_priority,
        save=save,
    )


@app.command(name="discover-country")
def discover_country(
    country: str = typer.Argument(..., help="Country code (e.g., US, GB, CA, AU)"),
    provider: str = typer.Option(
        "bing_search",
        "--provider",
        "-p",
        help="Search provider: bing_search, brave_search, common_crawl",
    ),
    niche: Optional[str] = typer.Option(
        None,
        "--niche",
        "-n",
        help="Filter by niche",
    ),
    language: Optional[str] = typer.Option(
        None,
        "--language",
        "-l",
        help="Filter by language code",
    ),
    keywords: Optional[str] = typer.Option(
        None,
        "--keywords",
        "-k",
        help="Additional keywords",
    ),
    max_results: int = typer.Option(
        50,
        "--max-results",
        "-m",
        help="Maximum number of results",
    ),
    min_confidence: float = typer.Option(
        0.5,
        "--min-confidence",
        help="Minimum Shopify confidence score (0.0-1.0)",
    ),
    min_priority: float = typer.Option(
        0.0,
        "--min-priority",
        help="Minimum priority score (0.0-100.0)",
    ),
    save: bool = typer.Option(
        False,
        "--save",
        help="Save qualified leads to database",
    ),
) -> None:
    """Discover Shopify stores by country.

    Example:
        python app.py discover-country US --niche fashion
        python app.py discover-country GB --language en
    """
    setup_logging()
    _run_discovery(
        provider=provider,
        query="shopify store",
        country=country,
        language=language,
        niche=niche,
        keywords=keywords,
        max_results=max_results,
        min_confidence=min_confidence,
        min_priority=min_priority,
        save=save,
    )


@app.command(name="discover-keyword")
def discover_keyword(
    keyword: str = typer.Argument(..., help="Keyword to search for"),
    provider: str = typer.Option(
        "bing_search",
        "--provider",
        "-p",
        help="Search provider: bing_search, brave_search, common_crawl",
    ),
    country: Optional[str] = typer.Option(
        None,
        "--country",
        "-c",
        help="Filter by country code",
    ),
    language: Optional[str] = typer.Option(
        None,
        "--language",
        "-l",
        help="Filter by language code",
    ),
    niche: Optional[str] = typer.Option(
        None,
        "--niche",
        "-n",
        help="Filter by niche",
    ),
    max_results: int = typer.Option(
        50,
        "--max-results",
        "-m",
        help="Maximum number of results",
    ),
    min_confidence: float = typer.Option(
        0.5,
        "--min-confidence",
        help="Minimum Shopify confidence score (0.0-1.0)",
    ),
    min_priority: float = typer.Option(
        0.0,
        "--min-priority",
        help="Minimum priority score (0.0-100.0)",
    ),
    save: bool = typer.Option(
        False,
        "--save",
        help="Save qualified leads to database",
    ),
) -> None:
    """Discover Shopify stores by keyword.

    Example:
        python app.py discover-keyword "coffee shop" --country CA
        python app.py discover-keyword "jewelry" --niche jewelry
    """
    setup_logging()
    _run_discovery(
        provider=provider,
        query=keyword,
        country=country,
        language=language,
        niche=niche,
        keywords=None,
        max_results=max_results,
        min_confidence=min_confidence,
        min_priority=min_priority,
        save=save,
    )


@app.command(name="discover-auto")
def discover_auto(
    query: str = typer.Argument(..., help="Search query (e.g., 'pet store uk')"),
    country: Optional[str] = typer.Option(
        None,
        "--country",
        "-c",
        help="Filter by country code",
    ),
    language: Optional[str] = typer.Option(
        None,
        "--language",
        "-l",
        help="Filter by language code",
    ),
    niche: Optional[str] = typer.Option(
        None,
        "--niche",
        "-n",
        help="Filter by niche",
    ),
    keywords: Optional[str] = typer.Option(
        None,
        "--keywords",
        "-k",
        help="Additional keywords",
    ),
    max_results: int = typer.Option(
        100,
        "--max-results",
        "-m",
        help="Maximum number of results",
    ),
    min_confidence: float = typer.Option(
        0.5,
        "--min-confidence",
        help="Minimum Shopify confidence score (0.0-1.0)",
    ),
    min_priority: float = typer.Option(
        0.0,
        "--min-priority",
        help="Minimum priority score (0.0-100.0)",
    ),
    save: bool = typer.Option(
        False,
        "--save",
        help="Save qualified leads to database",
    ),
) -> None:
    """Automatically discover Shopify stores using all available providers.

    This command runs discovery across all configured providers and
    combines the results.

    Example:
        python app.py discover-auto "pet store uk" --country GB
        python app.py discover-auto "fashion shop" --niche fashion --save
    """
    setup_logging()
    _run_auto_discovery(
        query=query,
        country=country,
        language=language,
        niche=niche,
        keywords=keywords,
        max_results=max_results,
        min_confidence=min_confidence,
        min_priority=min_priority,
        save=save,
    )


def _run_discovery(
    provider: str,
    query: str,
    country: Optional[str],
    language: Optional[str],
    niche: Optional[str],
    keywords: Optional[str],
    max_results: int,
    min_confidence: float,
    min_priority: float,
    save: bool,
) -> None:
    """Run discovery with a single provider.

    Args:
        provider: Provider name.
        query: Search query.
        country: Country code.
        language: Language code.
        niche: Niche keyword.
        keywords: Additional keywords.
        max_results: Maximum results.
        min_confidence: Minimum Shopify confidence.
        min_priority: Minimum priority score.
        save: Whether to save to database.
    """
    from discovery.engine import DiscoveryEngine
    from discovery.filters import FilterConfig

    # Initialize discovery engine
    engine = DiscoveryEngine()

    # Create provider instance
    provider_instance = _create_provider(
        provider=provider,
        input_file=None,
        urls=None,
        query=query,
        country=country,
        language=language,
        niche=niche,
        keywords=keywords,
        max_results=max_results,
    )

    if provider_instance is None:
        console.print(f"[red]Error: Unknown provider: {provider}[/red]")
        raise typer.Exit(1)

    engine.register_provider(provider_instance)

    # Configure filters
    filter_config = FilterConfig(
        country=country,
        language=language,
        niche=niche,
        min_shopify_confidence=min_confidence,
        min_priority_score=min_priority,
    )

    console.print(f"[bold blue]Discovering leads with provider: {provider}[/bold blue]")
    console.print(f"[dim]Query: {query}[/dim]")
    console.print(f"[dim]Filters: country={country}, language={language}, niche={niche}, "
                  f"min_confidence={min_confidence}, min_priority={min_priority}[/dim]\n")

    # Run discovery
    try:
        results = engine.discover(provider_instance, filter_config)
    except Exception as e:
        console.print(f"[red]Error during discovery: {e}[/red]")
        raise typer.Exit(1)

    # Display results
    qualified = [r for r in results if r.priority_score and r.priority_score.score >= min_priority]
    rejected = [r for r in results if r.priority_score and r.priority_score.score < min_priority]

    console.print(f"\n[bold green]Discovery Complete![/bold green]")
    console.print(f"  Total discovered: {len(results)}")
    console.print(f"  Qualified: {len(qualified)}")
    console.print(f"  Rejected: {len(rejected)}")

    if qualified:
        # Display qualified leads
        table = Table(title="Qualified Leads")
        table.add_column("Domain", style="green")
        table.add_column("Shopify", style="cyan")
        table.add_column("Priority", style="magenta")
        table.add_column("Country", style="yellow")
        table.add_column("Niche", style="blue")

        for lead in sorted(qualified, key=lambda x: x.priority_score.score if x.priority_score else 0, reverse=True):
            table.add_row(
                lead.website,
                f"{lead.shopify_confidence:.0%}",
                f"{lead.priority_score.score:.1f}" if lead.priority_score else "N/A",
                lead.country or "N/A",
                lead.niche or "N/A",
            )

        console.print(table)

        # Save to database if requested
        if save:
            with next(get_db()) as db:
                saved_count = 0
                for lead in qualified:
                    # Check if lead already exists
                    from urllib.parse import urlparse
                    domain = urlparse(lead.website).netloc or lead.website
                    existing = db.query(Lead).filter(Lead.domain == domain).first()
                    if existing:
                        # Update existing lead
                        existing.shopify_confidence = lead.shopify_confidence
                        existing.priority_score = lead.priority_score.score if lead.priority_score else 0
                        existing.country = lead.country
                        existing.language = lead.language
                        existing.niche = lead.niche
                        existing.status = LeadStatus.QUALIFIED
                        existing.updated_at = datetime.now()
                    else:
                        # Create new lead
                        db_lead = Lead(
                            domain=domain,
                            url=lead.website,
                            shopify_confidence=lead.shopify_confidence,
                            priority_score=lead.priority_score.score if lead.priority_score else 0,
                            country=lead.country,
                            language=lead.language,
                            niche=lead.niche,
                            status=LeadStatus.NEW,
                        )
                        db.add(db_lead)
                    saved_count += 1

                db.commit()
                console.print(f"\n[green]Saved {saved_count} leads to database[/green]")

    if rejected:
        console.print(f"\n[dim]Rejected leads (below priority threshold):[/dim]")
        for lead in rejected:
            score = lead.priority_score.score if lead.priority_score else 0
            console.print(f"  [dim]{lead.website} - Score: {score:.1f}[/dim]")


def _run_auto_discovery(
    query: str,
    country: Optional[str],
    language: Optional[str],
    niche: Optional[str],
    keywords: Optional[str],
    max_results: int,
    min_confidence: float,
    min_priority: float,
    save: bool,
) -> None:
    """Run discovery using all available providers.

    Args:
        query: Search query.
        country: Country code.
        language: Language code.
        niche: Niche keyword.
        keywords: Additional keywords.
        max_results: Maximum results.
        min_confidence: Minimum Shopify confidence.
        min_priority: Minimum priority score.
        save: Whether to save to database.
    """
    from discovery.engine import DiscoveryEngine
    from discovery.filters import FilterConfig
    from discovery.providers import (
        BingSearchProvider, BraveSearchProvider, CommonCrawlProvider,
        BusinessDirectoryProvider, ShopifyDirectoryProvider,
    )

    # Initialize discovery engine
    engine = DiscoveryEngine()

    # Register all search providers
    search_providers = [
        ("bing_search", BingSearchProvider()),
        ("brave_search", BraveSearchProvider()),
        ("common_crawl", CommonCrawlProvider()),
        ("business_directory", BusinessDirectoryProvider()),
        ("shopify_directory", ShopifyDirectoryProvider()),
    ]

    registered_count = 0
    for name, provider in search_providers:
        try:
            engine.register_provider(provider)
            registered_count += 1
        except Exception as e:
            console.print(f"[yellow]Warning: Could not register provider {name}: {e}[/yellow]")

    console.print(f"[bold blue]Auto Discovery: Running with {registered_count} providers[/bold blue]")
    console.print(f"[dim]Query: {query}[/dim]\n")

    # Configure filters
    filter_config = FilterConfig(
        country=country,
        language=language,
        niche=niche,
        min_shopify_confidence=min_confidence,
        min_priority_score=min_priority,
    )

    # Run discovery with all providers
    try:
        results = engine.discover_all(
            apply_filters=True,
            apply_deduplication=True,
            score_leads=True,
            query=query,
            country=country,
            language=language,
            niche=niche,
            keywords=keywords,
            max_results=max_results,
        )
    except Exception as e:
        console.print(f"[red]Error during auto discovery: {e}[/red]")
        raise typer.Exit(1)

    # Display results
    qualified = [r for r in results if r.priority_score and r.priority_score.score >= min_priority]
    rejected = [r for r in results if r.priority_score and r.priority_score.score < min_priority]

    console.print(f"\n[bold green]Auto Discovery Complete![/bold green]")
    console.print(f"  Total discovered: {len(results)}")
    console.print(f"  Qualified: {len(qualified)}")
    console.print(f"  Rejected: {len(rejected)}")

    if qualified:
        # Display qualified leads
        table = Table(title="Qualified Leads")
        table.add_column("Domain", style="green")
        table.add_column("Shopify", style="cyan")
        table.add_column("Priority", style="magenta")
        table.add_column("Country", style="yellow")
        table.add_column("Niche", style="blue")
        table.add_column("Source", style="dim")

        for lead in sorted(qualified, key=lambda x: x.priority_score.score if x.priority_score else 0, reverse=True):
            table.add_row(
                lead.website,
                f"{lead.shopify_confidence:.0%}",
                f"{lead.priority_score.score:.1f}" if lead.priority_score else "N/A",
                lead.country or "N/A",
                lead.niche or "N/A",
                lead.discovery_source,
            )

        console.print(table)

        # Save to database if requested
        if save:
            with next(get_db()) as db:
                saved_count = 0
                for lead in qualified:
                    # Check if lead already exists
                    from urllib.parse import urlparse
                    domain = urlparse(lead.website).netloc or lead.website
                    existing = db.query(Lead).filter(Lead.domain == domain).first()
                    if existing:
                        # Update existing lead
                        existing.shopify_confidence = lead.shopify_confidence
                        existing.priority_score = lead.priority_score.score if lead.priority_score else 0
                        existing.country = lead.country
                        existing.language = lead.language
                        existing.niche = lead.niche
                        existing.status = LeadStatus.QUALIFIED
                        existing.updated_at = datetime.now()
                    else:
                        # Create new lead
                        db_lead = Lead(
                            domain=domain,
                            url=lead.website,
                            shopify_confidence=lead.shopify_confidence,
                            priority_score=lead.priority_score.score if lead.priority_score else 0,
                            country=lead.country,
                            language=lead.language,
                            niche=lead.niche,
                            status=LeadStatus.NEW,
                        )
                        db.add(db_lead)
                    saved_count += 1

                db.commit()
                console.print(f"\n[green]Saved {saved_count} leads to database[/green]")

    if rejected:
        console.print(f"\n[dim]Rejected leads (below priority threshold):[/dim]")
        for lead in rejected:
            score = lead.priority_score.score if lead.priority_score else 0
            console.print(f"  [dim]{lead.website} - Score: {score:.1f}[/dim]")


def _create_provider(
    provider: str,
    input_file: Optional[str],
    urls: Optional[str],
    query: Optional[str],
    country: Optional[str],
    language: Optional[str],
    niche: Optional[str],
    keywords: Optional[str],
    max_results: int,
) -> Any:
    """Create a provider instance based on provider name.

    Args:
        provider: Provider name.
        input_file: Input file path (for CSV).
        urls: Comma-separated URLs (for manual).
        query: Search query.
        country: Country code.
        language: Language code.
        niche: Niche keyword.
        keywords: Additional keywords.
        max_results: Maximum results.

    Returns:
        Provider instance or None if unknown.
    """
    if provider == "csv":
        if not input_file:
            return None
        from discovery.providers import CSVProvider
        return CSVProvider()
    elif provider == "manual":
        if not urls:
            return None
        from discovery.providers import ManualProvider
        url_list = [u.strip() for u in urls.split(",") if u.strip()]
        return ManualProvider(url_list)
    elif provider == "search":
        if not query:
            return None
        from discovery.providers import SearchProvider
        return SearchProvider()
    elif provider == "directory":
        from discovery.providers import DirectoryProvider
        return DirectoryProvider()
    elif provider == "bing_search":
        from discovery.providers import BingSearchProvider
        return BingSearchProvider()
    elif provider == "brave_search":
        from discovery.providers import BraveSearchProvider
        return BraveSearchProvider()
    elif provider == "common_crawl":
        from discovery.providers import CommonCrawlProvider
        return CommonCrawlProvider()
    elif provider == "business_directory":
        from discovery.providers import BusinessDirectoryProvider
        return BusinessDirectoryProvider()
    elif provider == "shopify_directory":
        from discovery.providers import ShopifyDirectoryProvider
        return ShopifyDirectoryProvider()
    return None


@app.command()
def discovery_stats() -> None:
    """Show discovery statistics.

    Example:
        python app.py discovery-stats
    """
    setup_logging()

    from database.models.lead import Lead, LeadStatus
    from database.connection import get_db

    with next(get_db()) as db:
        total_leads = db.query(Lead).count()

        if total_leads == 0:
            console.print("[yellow]No leads discovered yet.[/yellow]")
            console.print("[dim]Use 'python app.py discover' to start discovering leads.[/dim]")
            return

        # Status breakdown
        status_counts = {}
        for status in LeadStatus:
            count = db.query(Lead).filter(Lead.status == status).count()
            if count > 0:
                status_counts[status.value] = count

        # Priority score stats
        scores = [lead.priority_score for lead in db.query(Lead).all()]
        avg_score = sum(scores) / len(scores) if scores else 0
        high_priority = sum(1 for s in scores if s >= 70)
        medium_priority = sum(1 for s in scores if 40 <= s < 70)
        low_priority = sum(1 for s in scores if s < 40)

        # Shopify confidence stats
        confidences = [lead.shopify_confidence for lead in db.query(Lead).all()]
        avg_confidence = sum(confidences) / len(confidences) if confidences else 0
        high_confidence = sum(1 for c in confidences if c >= 0.8)
        medium_confidence = sum(1 for c in confidences if 0.5 <= c < 0.8)
        low_confidence = sum(1 for c in confidences if c < 0.5)

        # Niche breakdown
        niche_counts = {}
        for lead in db.query(Lead).all():
            if lead.niche:
                niche_counts[lead.niche] = niche_counts.get(lead.niche, 0) + 1

        # Country breakdown
        country_counts = {}
        for lead in db.query(Lead).all():
            if lead.country:
                country_counts[lead.country] = country_counts.get(lead.country, 0) + 1

        # Display stats
        console.print("\n[bold green]Discovery Statistics[/bold green]\n")

        # Overview
        table = Table(title="Overview")
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="green")
        table.add_row("Total Leads", str(total_leads))
        table.add_row("Average Priority Score", f"{avg_score:.1f}/100")
        table.add_row("Average Shopify Confidence", f"{avg_confidence:.0%}")
        console.print(table)

        # Priority breakdown
        console.print("\n[bold]Priority Score Distribution:[/bold]")
        console.print(f"  High (70+): {high_priority}")
        console.print(f"  Medium (40-69): {medium_priority}")
        console.print(f"  Low (<40): {low_priority}")

        # Confidence breakdown
        console.print("\n[bold]Shopify Confidence Distribution:[/bold]")
        console.print(f"  High (80%+): {high_confidence}")
        console.print(f"  Medium (50-79%): {medium_confidence}")
        console.print(f"  Low (<50%): {low_confidence}")

        # Status breakdown
        if status_counts:
            console.print("\n[bold]Status Breakdown:[/bold]")
            for status, count in sorted(status_counts.items()):
                console.print(f"  {status}: {count}")

        # Niche breakdown
        if niche_counts:
            console.print("\n[bold]Top Niches:[/bold]")
            for niche, count in sorted(niche_counts.items(), key=lambda x: x[1], reverse=True)[:10]:
                console.print(f"  {niche}: {count}")

        # Country breakdown
        if country_counts:
            console.print("\n[bold]Top Countries:[/bold]")
            for country, count in sorted(country_counts.items(), key=lambda x: x[1], reverse=True)[:10]:
                console.print(f"  {country}: {count}")


# ============================================================================
# Automation Commands
# ============================================================================


pipeline_app = typer.Typer(
    name="pipeline",
    help="Automated pipeline commands.",
    no_args_is_help=True,
)
app.add_typer(pipeline_app, name="pipeline")


@pipeline_app.command("run")
def pipeline_run(
    lead_ids: list[str] = typer.Argument(..., help="Lead IDs to process"),
    workflow: str = typer.Option(
        "default",
        "--workflow",
        "-w",
        help="Workflow name to use",
    ),
    resume: bool = typer.Option(
        False,
        "--resume",
        help="Resume from last checkpoint",
    ),
) -> None:
    """Run the automation pipeline for specified leads.

    Example:
        python app.py pipeline run <lead-id-1> <lead-id-2>
        python app.py pipeline run <lead-id> --workflow default --resume
    """
    setup_logging()

    from automation.pipeline import Pipeline

    pipeline = Pipeline()

    with console.status("[bold blue]Running pipeline...", spinner="dots"):
        runs = asyncio.run(pipeline.run(lead_ids, workflow, resume))

    console.print(f"\n[bold green]Pipeline complete![/bold green]")
    console.print(f"  Processed: {len(runs)} leads")

    for run in runs:
        status_color = "green" if run.status == TaskStatus.COMPLETED else "red"
        console.print(f"  [{status_color}]{run.lead_id}: {run.status.value}[/{status_color}]")


@pipeline_app.command("resume")
def pipeline_resume(
    lead_id: str = typer.Argument(..., help="Lead ID to resume"),
) -> None:
    """Resume a failed pipeline run for a lead.

    Example:
        python app.py pipeline resume <lead-id>
    """
    setup_logging()

    from automation.pipeline import Pipeline

    pipeline = Pipeline()

    with console.status("[bold blue]Resuming pipeline...", spinner="dots"):
        run = asyncio.run(pipeline.resume_failed(lead_id))

    if run:
        status_color = "green" if run.status == TaskStatus.COMPLETED else "red"
        console.print(f"\n[bold green]Pipeline resumed![/bold green]")
        console.print(f"  Lead: {lead_id}")
        console.print(f"  Status: [{status_color}]{run.status.value}[/{status_color}]")
    else:
        console.print(f"[yellow]No failed pipeline run found for lead {lead_id}[/yellow]")


@pipeline_app.command("status")
def pipeline_status(
    run_id: Optional[str] = typer.Option(
        None,
        "--run-id",
        "-r",
        help="Specific run ID to check",
    ),
) -> None:
    """Show pipeline status.

    Example:
        python app.py pipeline status
        python app.py pipeline status --run-id <run-id>
    """
    setup_logging()

    from automation.pipeline import Pipeline

    pipeline = Pipeline()

    if run_id:
        status = pipeline.get_run_status(run_id)
        if status:
            console.print(f"\n[bold]Run ID:[/bold] {run_id}")
            console.print(f"  Status: {status['status']}")
            console.print(f"  Current Step: {status['current_step'] or 'N/A'}")
            console.print(f"  Started: {status['started_at'] or 'N/A'}")
            console.print(f"  Completed: {status['completed_at'] or 'N/A'}")
            console.print(f"  Error: {status['error'] or 'None'}")
        else:
            console.print(f"[yellow]Run {run_id} not found[/yellow]")
    else:
        console.print("[yellow]Use --run-id to check a specific run[/yellow]")


@pipeline_app.command("cancel")
def pipeline_cancel(
    run_id: str = typer.Argument(..., help="Run ID to cancel"),
) -> None:
    """Cancel a running pipeline.

    Example:
        python app.py pipeline cancel <run-id>
    """
    setup_logging()

    from automation.pipeline import Pipeline

    pipeline = Pipeline()

    if pipeline.workflow_engine.cancel_run(run_id):
        console.print(f"[green]Cancelled pipeline run {run_id}[/green]")
    else:
        console.print(f"[yellow]Run {run_id} not found or not running[/yellow]")


# ============================================================================
# Job Commands
# ============================================================================


jobs_app = typer.Typer(
    name="jobs",
    help="Job management commands.",
    no_args_is_help=True,
)
app.add_typer(jobs_app, name="jobs")


@jobs_app.command("list")
def jobs_list() -> None:
    """List all scheduled jobs.

    Example:
        python app.py jobs list
    """
    setup_logging()

    from automation.scheduler import JobScheduler

    scheduler = JobScheduler()
    jobs = scheduler.list_jobs()

    if not jobs:
        console.print("[yellow]No scheduled jobs found.[/yellow]")
        return

    table = Table(title="Scheduled Jobs")
    table.add_column("Job ID", style="cyan")
    table.add_column("Name", style="green")
    table.add_column("Workflow", style="blue")
    table.add_column("Schedule", style="yellow")
    table.add_column("Enabled", style="magenta")
    table.add_column("Last Run", style="white")
    table.add_column("Next Run", style="white")

    for job in jobs:
        table.add_row(
            job.job_id[:8],
            job.name,
            job.workflow_name,
            job.schedule,
            "Yes" if job.enabled else "No",
            job.last_run.strftime("%Y-%m-%d %H:%M") if job.last_run else "Never",
            job.next_run.strftime("%Y-%m-%d %H:%M") if job.next_run else "N/A",
        )

    console.print(table)


@jobs_app.command("run")
def jobs_run(
    job_id: str = typer.Argument(..., help="Job ID to run"),
    lead_ids: Optional[str] = typer.Option(
        None,
        "--lead-ids",
        "-l",
        help="Comma-separated lead IDs (optional)",
    ),
) -> None:
    """Run a scheduled job immediately.

    Example:
        python app.py jobs run <job-id>
        python app.py jobs run <job-id> --lead-ids <id1>,<id2>
    """
    setup_logging()

    from automation.scheduler import JobScheduler

    scheduler = JobScheduler()

    if asyncio.run(scheduler.run_job_now(job_id)):
        console.print(f"[green]Job {job_id} started[/green]")
    else:
        console.print(f"[red]Job {job_id} not found[/red]")
        raise typer.Exit(1)


@jobs_app.command("history")
def jobs_history(
    job_id: str = typer.Argument(..., help="Job ID to show history for"),
) -> None:
    """Show execution history for a job.

    Example:
        python app.py jobs history <job-id>
    """
    setup_logging()

    from automation.job_runner import JobRunner

    runner = JobRunner()
    history = runner.get_job_history(job_id)

    if not history:
        console.print(f"[yellow]No history found for job {job_id}[/yellow]")
        return

    console.print(f"\n[bold]Job History: {job_id}[/bold]\n")
    for entry in history:
        console.print(f"  Status: {entry['status']}")
        console.print(f"  Started: {entry['started_at']}")
        console.print(f"  Completed: {entry['completed_at']}")
        console.print(f"  Duration: {entry['duration_seconds']:.1f}s")
        if entry.get("error"):
            console.print(f"  Error: {entry['error']}")
        console.print()


if __name__ == "__main__":
    app()
