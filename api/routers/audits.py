"""Audits router for LeadForge AI API."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, Request
from sqlalchemy.orm import Session

from api.dependencies import get_analysis_orchestrator, get_current_user, get_database
from api.filters import IssueFilters, apply_sort
from api.pagination import PaginationParams, paginate
from api.responses import JobResponse, PaginatedResponse, SuccessResponse
from api.schemas import AuditRequest, AuditResponse, AuditSummary, IssueSummary
from api.versioning import VersionedAPIRoute
from shopify.validation import is_safe_public_url
from database.models.issue import Issue
from database.models.store import Store

router = APIRouter(prefix="/audit", tags=["Audit"], route_class=VersionedAPIRoute)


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


def _run_audit_job(job_id: str, orchestrator: Any, request: AuditRequest) -> None:
    """Run audit job in background.

    Args:
        job_id: Job ID.
        orchestrator: Analysis orchestrator instance.
        request: Audit request.
    """
    import asyncio

    job = _JOBS.get(job_id)
    if not job:
        return

    try:
        job["status"] = "running"
        job["message"] = "Starting audit..."
        job["progress"] = 10

        # Run analysis
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            store = loop.run_until_complete(
                orchestrator.analyze_store(None, request.store_url)
            )
        finally:
            loop.close()

        if store and store.analysis_status == "completed":
            job["status"] = "completed"
            job["progress"] = 100
            job["message"] = f"Audit completed for {store.domain}"
            job["result"] = {"store_id": str(store.id), "domain": store.domain}
        else:
            job["status"] = "failed"
            job["message"] = f"Audit failed for {request.store_url}"
            job["error"] = "Analysis did not complete successfully"

        job["completed_at"] = datetime.utcnow().isoformat()

    except Exception as e:
        job["status"] = "failed"
        job["message"] = f"Audit failed: {str(e)}"
        job["error"] = str(e)
        job["completed_at"] = datetime.utcnow().isoformat()


@router.post("", response_model=AuditResponse, summary="Start audit job")
async def audit(
    request: Request,
    background_tasks: BackgroundTasks,
    audit_request: AuditRequest,
    current_user: dict = Depends(get_current_user),
) -> AuditResponse:
    """Start an audit job.

    Args:
        request: FastAPI request.
        background_tasks: FastAPI background tasks.
        audit_request: Audit request parameters.
        current_user: Current authenticated user.

    Returns:
        Job response with job ID.
    """
    # SSRF guard: reject non-public URLs
    if not is_safe_public_url(audit_request.store_url):
        raise HTTPException(
            status_code=400,
            detail="Invalid store URL: only public HTTPS URLs are allowed",
        )

    # Create job
    job = _create_job("audit", audit_request.model_dump())

    # Get orchestrator
    orchestrator = get_analysis_orchestrator()

    # Run job in background
    background_tasks.add_task(_run_audit_job, job["job_id"], orchestrator, audit_request)

    return AuditResponse(
        job_id=job["job_id"],
        status=job["status"],
        message=job["message"],
    )


@router.get("/{audit_id}", response_model=AuditSummary, summary="Get audit summary")
async def get_audit(
    request: Request,
    audit_id: str,
    db: Session = Depends(get_database),
    current_user: dict = Depends(get_current_user),
) -> AuditSummary:
    """Get audit summary by store ID.

    Args:
        request: FastAPI request.
        audit_id: Store ID (audit ID).
        db: Database session.
        current_user: Current authenticated user.

    Returns:
        Audit summary.

    Raises:
        HTTPException: If store not found.
    """
    from uuid import UUID

    try:
        store_uuid = UUID(audit_id)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid audit ID: {audit_id}")

    store = db.query(Store).filter(Store.id == store_uuid).first()
    if not store:
        raise HTTPException(status_code=404, detail=f"Audit not found: {audit_id}")

    # Get issue counts
    issues = db.query(Issue).filter(Issue.store_id == store_uuid).all()
    total_issues = len(issues)
    critical_issues = sum(1 for i in issues if i.severity == "critical")
    high_issues = sum(1 for i in issues if i.severity == "high")
    medium_issues = sum(1 for i in issues if i.severity == "medium")
    low_issues = sum(1 for i in issues if i.severity == "low")
    info_issues = sum(1 for i in issues if i.severity == "info")

    return AuditSummary(
        store_id=str(store.id),
        total_issues=total_issues,
        critical_issues=critical_issues,
        high_issues=high_issues,
        medium_issues=medium_issues,
        low_issues=low_issues,
        info_issues=info_issues,
        overall_score=store.overall_score,
        seo_score=store.seo_score,
        technical_score=store.technical_score,
        performance_score=store.performance_score,
        accessibility_score=store.accessibility_score,
    )


@router.get("/{audit_id}/issues", response_model=PaginatedResponse[IssueSummary], summary="Get audit issues")
async def get_audit_issues(
    request: Request,
    audit_id: str,
    db: Session = Depends(get_database),
    current_user: dict = Depends(get_current_user),
    pagination: PaginationParams = Depends(),
    filters: IssueFilters = Depends(),
    sort: str | None = Query(None, description="Sort fields (prefix with - for descending)"),
) -> PaginatedResponse[IssueSummary]:
    """Get issues for an audit.

    Args:
        request: FastAPI request.
        audit_id: Store ID (audit ID).
        db: Database session.
        current_user: Current authenticated user.
        pagination: Pagination parameters.
        filters: Filter parameters.
        sort: Sort parameter.

    Returns:
        Paginated list of issue summaries.

    Raises:
        HTTPException: If store not found.
    """
    from uuid import UUID

    try:
        store_uuid = UUID(audit_id)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid audit ID: {audit_id}")

    store = db.query(Store).filter(Store.id == store_uuid).first()
    if not store:
        raise HTTPException(status_code=404, detail=f"Audit not found: {audit_id}")

    query = db.query(Issue).filter(Issue.store_id == store_uuid)

    # Apply filters
    if filters.category:
        query = query.filter(Issue.category == filters.category)
    if filters.severity:
        query = query.filter(Issue.severity == filters.severity)
    if filters.min_opportunity_score is not None:
        query = query.filter(Issue.opportunity_score >= filters.min_opportunity_score)
    if filters.max_opportunity_score is not None:
        query = query.filter(Issue.opportunity_score <= filters.max_opportunity_score)
    if filters.analyzer:
        query = query.filter(Issue.analyzer == filters.analyzer)
    if filters.is_resolved is not None:
        query = query.filter(Issue.is_resolved == filters.is_resolved)
    if filters.created_after:
        query = query.filter(Issue.created_at >= filters.created_after)
    if filters.created_before:
        query = query.filter(Issue.created_at <= filters.created_before)

    # Apply sorting
    query = apply_sort(Issue, query, sort)

    # Get all results for pagination
    all_issues = query.all()

    # Paginate
    issues, meta = paginate(all_issues, pagination.limit, pagination.cursor)

    return PaginatedResponse(
        data=[IssueSummary.model_validate(issue) for issue in issues],
        pagination=meta,
    )


@router.get("/{audit_id}/evidence", summary="Get audit evidence")
async def get_audit_evidence(
    request: Request,
    audit_id: str,
    db: Session = Depends(get_database),
    current_user: dict = Depends(get_current_user),
) -> SuccessResponse[list[dict[str, Any]]]:
    """Get evidence for an audit.

    Args:
        request: FastAPI request.
        audit_id: Store ID (audit ID).
        db: Database session.
        current_user: Current authenticated user.

    Returns:
        List of evidence items.

    Raises:
        HTTPException: If store not found.
    """
    from uuid import UUID

    try:
        store_uuid = UUID(audit_id)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid audit ID: {audit_id}")

    store = db.query(Store).filter(Store.id == store_uuid).first()
    if not store:
        raise HTTPException(status_code=404, detail=f"Audit not found: {audit_id}")

    # Get issues with evidence
    issues = db.query(Issue).filter(Issue.store_id == store_uuid, Issue.evidence.isnot(None)).all()

    evidence = []
    for issue in issues:
        if issue.evidence:
            evidence.append({
                "issue_id": str(issue.id),
                "category": issue.category,
                "title": issue.title,
                "evidence": issue.evidence,
                "affected_url": issue.affected_url,
            })

    return SuccessResponse(data=evidence)


@router.get("/{audit_id}/summary", response_model=AuditSummary, summary="Get audit summary")
async def get_audit_summary(
    request: Request,
    audit_id: str,
    db: Session = Depends(get_database),
    current_user: dict = Depends(get_current_user),
) -> AuditSummary:
    """Get audit summary (alias for get_audit).

    Args:
        request: FastAPI request.
        audit_id: Store ID (audit ID).
        db: Database session.
        current_user: Current authenticated user.

    Returns:
        Audit summary.
    """
    return await get_audit(request, audit_id, db, current_user)


@router.get("", response_model=PaginatedResponse[AuditSummary], summary="List all audits")
async def list_audits(
    request: Request,
    db: Session = Depends(get_database),
    current_user: dict = Depends(get_current_user),
    pagination: PaginationParams = Depends(),
) -> PaginatedResponse[AuditSummary]:
    """List all audits with pagination.

    Args:
        request: FastAPI request.
        db: Database session.
        current_user: Current authenticated user.
        pagination: Pagination parameters.

    Returns:
        Paginated list of audit summaries.
    """
    from database.models.store import Store

    # Get all stores that have been audited (have issues)
    stores_with_issues = (
        db.query(Store)
        .join(Issue, Issue.store_id == Store.id)
        .distinct()
        .all()
    )

    audits = []
    for store in stores_with_issues:
        issues = db.query(Issue).filter(Issue.store_id == store.id).all()
        total_issues = len(issues)
        critical_issues = sum(1 for i in issues if i.severity == "critical")
        high_issues = sum(1 for i in issues if i.severity == "high")
        medium_issues = sum(1 for i in issues if i.severity == "medium")
        low_issues = sum(1 for i in issues if i.severity == "low")
        info_issues = sum(1 for i in issues if i.severity == "info")

        audits.append(
            AuditSummary(
                store_id=str(store.id),
                total_issues=total_issues,
                critical_issues=critical_issues,
                high_issues=high_issues,
                medium_issues=medium_issues,
                low_issues=low_issues,
                info_issues=info_issues,
                overall_score=store.overall_score,
                seo_score=store.seo_score,
                technical_score=store.technical_score,
                performance_score=store.performance_score,
                accessibility_score=store.accessibility_score,
            )
        )

    # Paginate
    paginated_audits, meta = paginate(audits, pagination.limit, pagination.cursor)

    return PaginatedResponse(
        data=paginated_audits,
        pagination=meta,
    )


@router.get("/jobs", response_model=list[JobResponse], summary="List audit jobs")
async def list_audit_jobs(
    request: Request,
    current_user: dict = Depends(get_current_user),
) -> list[JobResponse]:
    """List all audit jobs.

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
            result_url=f"/api/v1/audit/{job['result']['store_id']}" if job.get("result") else None,
            created_at=job["created_at"],
            completed_at=job.get("completed_at"),
        )
        for job in _JOBS.values()
        if job["type"] == "audit"
    ]
