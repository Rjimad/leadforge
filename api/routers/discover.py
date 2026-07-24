"""Discovery router for LeadForge AI API."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, Request
from pydantic import BaseModel, Field

from api.dependencies import get_current_user, get_discovery_engine
from api.responses import JobResponse, SuccessResponse
from api.schemas import DiscoverRequest, DiscoverResponse, LeadDetail, LeadSummary
from api.versioning import VersionedAPIRoute

router = APIRouter(prefix="/discover", tags=["Discovery"], route_class=VersionedAPIRoute)


# In-memory job store (replace with database in production)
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


def _run_discovery_job(job_id: str, engine: Any, request: DiscoverRequest) -> None:
    """Run discovery job in background.

    Args:
        job_id: Job ID.
        engine: Discovery engine instance.
        request: Discovery request.
    """
    import asyncio

    job = _JOBS.get(job_id)
    if not job:
        return

    try:
        job["status"] = "running"
        job["message"] = "Running discovery..."
        job["progress"] = 10

        # Run discovery
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            leads = loop.run_until_complete(
                engine.discover(
                    provider_name=request.provider,
                    apply_filters=request.apply_filters,
                    apply_deduplication=request.apply_deduplication,
                    score_leads=request.score_leads,
                    query=request.query,
                    limit=request.limit,
                )
            )
        finally:
            loop.close()

        job["status"] = "completed"
        job["progress"] = 100
        job["message"] = f"Discovery completed: {len(leads)} leads found"
        job["result"] = [lead.to_dict() for lead in leads]
        job["completed_at"] = datetime.utcnow().isoformat()

    except Exception as e:
        job["status"] = "failed"
        job["message"] = f"Discovery failed: {str(e)}"
        job["error"] = str(e)
        job["completed_at"] = datetime.utcnow().isoformat()


@router.post("", response_model=DiscoverResponse, summary="Start discovery job")
async def discover(
    request: Request,
    background_tasks: BackgroundTasks,
    discover_request: DiscoverRequest,
    current_user: dict = Depends(get_current_user),
) -> DiscoverResponse:
    """Start a discovery job.

    Args:
        request: FastAPI request.
        background_tasks: FastAPI background tasks.
        discover_request: Discovery request parameters.
        current_user: Current authenticated user.

    Returns:
        Job response with job ID.
    """
    # Create job
    job = _create_job("discovery", discover_request.model_dump())

    # Get discovery engine
    engine = get_discovery_engine()

    # Register providers (in production, this would be done at startup)
    from discovery.providers.bing_search_provider import BingSearchProvider
    from discovery.providers.brave_search_provider import BraveSearchProvider
    from discovery.providers.shopify_directory_provider import ShopifyDirectoryProvider
    from discovery.providers.business_directory_provider import BusinessDirectoryProvider
    from discovery.providers.common_crawl_provider import CommonCrawlProvider
    from discovery.providers.csv_provider import CSVProvider
    from discovery.providers.manual_provider import ManualProvider

    for provider_class in [
        BingSearchProvider,
        BraveSearchProvider,
        ShopifyDirectoryProvider,
        BusinessDirectoryProvider,
        CommonCrawlProvider,
        CSVProvider,
        ManualProvider,
    ]:
        try:
            provider = provider_class()
            engine.register_provider(provider)
        except Exception:
            pass

    # Run job in background
    background_tasks.add_task(_run_discovery_job, job["job_id"], engine, discover_request)

    return DiscoverResponse(
        job_id=job["job_id"],
        status=job["status"],
        message=job["message"],
    )


@router.get("/jobs", response_model=list[JobResponse], summary="List discovery jobs")
async def list_jobs(
    request: Request,
    current_user: dict = Depends(get_current_user),
) -> list[JobResponse]:
    """List all discovery jobs.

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
            result_url=f"/api/v1/discover/results?job_id={job['job_id']}" if job["status"] == "completed" else None,
            created_at=job["created_at"],
            completed_at=job.get("completed_at"),
        )
        for job in _JOBS.values()
    ]


@router.get("/results", response_model=list[LeadDetail], summary="Get discovery results")
async def get_results(
    request: Request,
    job_id: str = Query(..., description="Job ID"),
    current_user: dict = Depends(get_current_user),
) -> list[LeadDetail]:
    """Get discovery results for a job.

    Args:
        request: FastAPI request.
        job_id: Job ID.
        current_user: Current authenticated user.

    Returns:
        List of lead details.

    Raises:
        HTTPException: If job not found or not completed.
    """
    job = _JOBS.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail=f"Job not found: {job_id}")

    if job["status"] != "completed":
        raise HTTPException(
            status_code=400,
            detail=f"Job not completed. Current status: {job['status']}",
        )

    results = job.get("result", [])
    return [LeadDetail(**lead) for lead in results]


@router.get("/{job_id}", response_model=JobResponse, summary="Get job status")
async def get_job(
    request: Request,
    job_id: str,
    current_user: dict = Depends(get_current_user),
) -> JobResponse:
    """Get discovery job status.

    Args:
        request: FastAPI request.
        job_id: Job ID.
        current_user: Current authenticated user.

    Returns:
        Job response.

    Raises:
        HTTPException: If job not found.
    """
    job = _JOBS.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail=f"Job not found: {job_id}")

    return JobResponse(
        job_id=job["job_id"],
        status=job["status"],
        progress=job.get("progress"),
        message=job.get("message"),
        result_url=f"/api/v1/discover/results?job_id={job['job_id']}" if job["status"] == "completed" else None,
        created_at=job["created_at"],
        completed_at=job.get("completed_at"),
    )


@router.post("/{job_id}/cancel", summary="Cancel discovery job")
async def cancel_job(
    request: Request,
    job_id: str,
    current_user: dict = Depends(get_current_user),
) -> SuccessResponse[dict]:
    """Cancel a discovery job.

    Args:
        request: FastAPI request.
        job_id: Job ID.
        current_user: Current authenticated user.

    Returns:
        Success response.

    Raises:
        HTTPException: If job not found or cannot be cancelled.
    """
    job = _JOBS.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail=f"Job not found: {job_id}")

    if job["status"] in ("completed", "failed", "cancelled"):
        raise HTTPException(
            status_code=400,
            detail=f"Job cannot be cancelled. Current status: {job['status']}",
        )

    job["status"] = "cancelled"
    job["message"] = "Job cancelled by user"
    job["completed_at"] = datetime.utcnow().isoformat()

    return SuccessResponse(data={"message": f"Job {job_id} cancelled successfully"})
