"""Reports router for LeadForge AI API."""

from __future__ import annotations

import uuid
from datetime import datetime
from pathlib import Path
from typing import Any

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request

from api.dependencies import get_current_user, get_database, get_report_generator
from api.responses import JobResponse, PaginatedResponse, SuccessResponse
from api.schemas import ReportDetail, ReportRequest, ReportResponse, ReportSummary
from api.versioning import VersionedAPIRoute
from sqlalchemy.orm import Session
from api.pagination import PaginationParams, paginate

router = APIRouter(prefix="/reports", tags=["Reports"], route_class=VersionedAPIRoute)


# In-memory job store
_JOBS: dict[str, dict[str, Any]] = {}


def _create_job(job_type: str, params: dict[str, Any]) -> dict[str, Any]:
    """Create a new job record.

    Args:
        job_type: Type of job.
        params: Job parameters.

    Returns:
        Job dictionary.
    """
    job_id = f"job-{uuid.uuid4().hex[:12]}"
    job = {
        "job_id": job_id,
        "type": job_type,
        "status": "queued",
        "progress": 0,
        "message": "Job queued for processing",
        "params": params,
        "result": None,
        "error": None,
        "created_at": datetime.utcnow().isoformat(),
        "completed_at": None,
    }
    _JOBS[job_id] = job
    return job


def _run_report_job(job_id: str, generator: Any, request: ReportRequest) -> None:
    """Run report generation job in background.

    Args:
        job_id: Job ID.
        generator: Report generator instance.
        request: Report request.
    """
    import asyncio

    job = _JOBS.get(job_id)
    if not job:
        return

    try:
        job["status"] = "running"
        job["message"] = "Generating reports..."
        job["progress"] = 10

        # Get store (simplified for demo)
        from database.models.store import Store
        from database.connection import SessionLocal

        db = SessionLocal()
        try:
            from uuid import UUID
            store_uuid = UUID(request.store_id)
            store = db.query(Store).filter(Store.id == store_uuid).first()
            if not store:
                raise ValueError(f"Store not found: {request.store_id}")

            # Generate reports
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                reports = loop.run_until_complete(
                    generator.generate_reports(db, store, request.formats)
                )
            finally:
                loop.close()

            job["status"] = "completed"
            job["progress"] = 100
            job["message"] = f"Generated {len(reports)} report(s)"
            job["result"] = [str(report.id) for report in reports]
            job["completed_at"] = datetime.utcnow().isoformat()

        finally:
            db.close()

    except Exception as e:
        job["status"] = "failed"
        job["message"] = f"Report generation failed: {str(e)}"
        job["error"] = str(e)
        job["completed_at"] = datetime.utcnow().isoformat()


@router.post("", response_model=ReportResponse, summary="Generate reports")
async def generate_reports(
    request: Request,
    background_tasks: BackgroundTasks,
    report_request: ReportRequest,
    current_user: dict = Depends(get_current_user),
) -> ReportResponse:
    """Generate reports for a store.

    Args:
        request: FastAPI request.
        background_tasks: FastAPI background tasks.
        report_request: Report request parameters.
        current_user: Current authenticated user.

    Returns:
        Job response with job ID.
    """
    # Create job
    job = _create_job("report_generation", report_request.model_dump())

    # Get report generator
    generator = get_report_generator()

    # Run job in background
    background_tasks.add_task(_run_report_job, job["job_id"], generator, report_request)

    return ReportResponse(
        job_id=job["job_id"],
        status=job["status"],
        message=job["message"],
    )


@router.get("/{report_id}", response_model=ReportDetail, summary="Get report details")
async def get_report(
    request: Request,
    report_id: str,
    db: Session = Depends(get_database),
    current_user: dict = Depends(get_current_user),
) -> ReportDetail:
    """Get report details by ID.

    Args:
        request: FastAPI request.
        report_id: Report ID.
        db: Database session.
        current_user: Current authenticated user.

    Returns:
        Report details.

    Raises:
        HTTPException: If report not found.
    """
    from uuid import UUID
    from database.models.report import Report

    try:
        report_uuid = UUID(report_id)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid report ID: {report_id}")

    report = db.query(Report).filter(Report.id == report_uuid).first()
    if not report:
        raise HTTPException(status_code=404, detail=f"Report not found: {report_id}")

    return ReportDetail.model_validate(report)


@router.get("/{report_id}/download", summary="Download report")
async def download_report(
    request: Request,
    report_id: str,
    db: Session = Depends(get_database),
    current_user: dict = Depends(get_current_user),
) -> SuccessResponse[dict]:
    """Get download URL for a report.

    Args:
        request: FastAPI request.
        report_id: Report ID.
        db: Database session.
        current_user: Current authenticated user.

    Returns:
        Download information.

    Raises:
        HTTPException: If report not found or not generated.
    """
    from uuid import UUID
    from database.models.report import Report

    try:
        report_uuid = UUID(report_id)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid report ID: {report_id}")

    report = db.query(Report).filter(Report.id == report_uuid).first()
    if not report:
        raise HTTPException(status_code=404, detail=f"Report not found: {report_id}")

    if not report.is_generated:
        raise HTTPException(status_code=400, detail="Report not yet generated")

    if not report.file_path or not Path(report.file_path).exists():
        raise HTTPException(status_code=404, detail="Report file not found")

    return SuccessResponse(data={
        "report_id": str(report.id),
        "format": report.format,
        "file_path": report.file_path,
        "file_size_bytes": report.file_size_bytes,
        "download_url": f"/api/v1/reports/{report_id}/download",
    })


@router.get("", response_model=PaginatedResponse[ReportSummary], summary="List all reports")
async def list_reports(
    request: Request,
    db: Session = Depends(get_database),
    current_user: dict = Depends(get_current_user),
    pagination: PaginationParams = Depends(),
) -> PaginatedResponse[ReportSummary]:
    """List all reports with pagination.

    Args:
        request: FastAPI request.
        db: Database session.
        current_user: Current authenticated user.
        pagination: Pagination parameters.

    Returns:
        Paginated list of report summaries.
    """
    from database.models.report import Report

    query = db.query(Report)
    all_reports = query.all()

    reports, meta = paginate(all_reports, pagination.limit, pagination.cursor)

    return PaginatedResponse(
        data=[ReportSummary.model_validate(report) for report in reports],
        pagination=meta,
    )


@router.get("/jobs", response_model=list[JobResponse], summary="List report jobs")
async def list_report_jobs(
    request: Request,
    current_user: dict = Depends(get_current_user),
) -> list[JobResponse]:
    """List all report generation jobs.

    Args:
        request: FastAPI request.
        current_user: Current authenticated user.

    Returns:
        List of job responses.
    """
    return [
        JobResponse(
            job_id=job["job_id"],
            status=job["status"],
            progress=job.get("progress"),
            message=job.get("message"),
            result_url=f"/api/v1/reports/{result_id}" if job.get("result") else None,
            created_at=job["created_at"],
            completed_at=job.get("completed_at"),
        )
        for job in _JOBS.values()
        if job["type"] == "report_generation"
        for result_id in (job.get("result") or [])
    ]


@router.get("/store/{store_id}", response_model=list[ReportSummary], summary="Get reports for store")
async def get_reports_by_store(
    request: Request,
    store_id: str,
    db: Session = Depends(get_database),
    current_user: dict = Depends(get_current_user),
) -> list[ReportSummary]:
    """Get all reports for a store.

    Args:
        request: FastAPI request.
        store_id: Store ID.
        db: Database session.
        current_user: Current authenticated user.

    Returns:
        List of report summaries.

    Raises:
        HTTPException: If store not found.
    """
    from uuid import UUID
    from database.models.report import Report

    try:
        store_uuid = UUID(store_id)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid store ID: {store_id}")

    reports = db.query(Report).filter(Report.store_id == store_uuid).all()
    return [ReportSummary.model_validate(report) for report in reports]
