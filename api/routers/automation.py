"""Automation router for LeadForge AI API."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request
from pydantic import BaseModel, Field

from api.dependencies import get_current_user, get_pipeline
from api.responses import SuccessResponse
from api.schemas import PipelineRunRequest, PipelineRunResponse, PipelineStatusResponse
from api.versioning import VersionedAPIRoute

router = APIRouter(prefix="/pipeline", tags=["Automation"], route_class=VersionedAPIRoute)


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


def _run_pipeline_job(job_id: str, pipeline: Any, request: PipelineRunRequest) -> None:
    """Run pipeline job in background.

    Args:
        job_id: Job ID.
        pipeline: Pipeline instance.
        request: Pipeline run request.
    """
    import asyncio

    job = _JOBS.get(job_id)
    if not job:
        return

    try:
        job["status"] = "running"
        job["message"] = "Running pipeline..."
        job["progress"] = 10

        # Run pipeline
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            runs = loop.run_until_complete(
                pipeline.run(
                    lead_ids=request.lead_ids,
                    workflow_name=request.workflow_name,
                    resume=request.resume,
                )
            )
        finally:
            loop.close()

        job["status"] = "completed"
        job["progress"] = 100
        job["message"] = f"Pipeline completed: {len(runs)} runs"
        job["result"] = [run.to_dict() for run in runs]
        job["completed_at"] = datetime.utcnow().isoformat()

    except Exception as e:
        job["status"] = "failed"
        job["message"] = f"Pipeline failed: {str(e)}"
        job["error"] = str(e)
        job["completed_at"] = datetime.utcnow().isoformat()


@router.post("/run", response_model=PipelineRunResponse, summary="Run pipeline")
async def run_pipeline(
    request: Request,
    background_tasks: BackgroundTasks,
    pipeline_request: PipelineRunRequest,
    current_user: dict = Depends(get_current_user),
) -> PipelineRunResponse:
    """Run the automation pipeline for leads.

    Args:
        request: FastAPI request.
        background_tasks: FastAPI background tasks.
        pipeline_request: Pipeline run request parameters.
        current_user: Current authenticated user.

    Returns:
        Job response with job ID.
    """
    # Create job
    job = _create_job("pipeline_run", pipeline_request.model_dump())

    # Get pipeline
    pipeline = get_pipeline()

    # Run job in background
    background_tasks.add_task(_run_pipeline_job, job["job_id"], pipeline, pipeline_request)

    return PipelineRunResponse(
        job_id=job["job_id"],
        status=job["status"],
        message=job["message"],
    )


# In-memory pipeline state (replace with database in production)
_PIPELINE_STATE: dict[str, Any] = {
    "status": "idle",
    "current_step": None,
    "started_at": None,
    "completed_at": None,
    "step_results": [],
    "error": None,
    "duration_seconds": 0.0,
    "processed": 0,
    "failed": 0,
    "remaining": 0,
}


@router.post("/pause", summary="Pause pipeline")
async def pause_pipeline(
    request: Request,
    current_user: dict = Depends(get_current_user),
) -> SuccessResponse[dict]:
    """Pause the automation pipeline.

    Args:
        request: FastAPI request.
        current_user: Current authenticated user.

    Returns:
        Success response.
    """
    _PIPELINE_STATE["status"] = "paused"
    return SuccessResponse(data={"message": "Pipeline paused"})


@router.post("/resume", summary="Resume pipeline")
async def resume_pipeline(
    request: Request,
    current_user: dict = Depends(get_current_user),
) -> SuccessResponse[dict]:
    """Resume the automation pipeline.

    Args:
        request: FastAPI request.
        current_user: Current authenticated user.

    Returns:
        Success response.
    """
    _PIPELINE_STATE["status"] = "running"
    return SuccessResponse(data={"message": "Pipeline resumed"})


@router.get("/status", response_model=PipelineStatusResponse, summary="Get pipeline status")
async def get_pipeline_status(
    request: Request,
    current_user: dict = Depends(get_current_user),
) -> PipelineStatusResponse:
    """Get current pipeline status.

    Args:
        request: FastAPI request.
        current_user: Current authenticated user.

    Returns:
        Pipeline status.
    """
    return PipelineStatusResponse(
        run_id=_PIPELINE_STATE.get("run_id", "pipeline-status"),
        workflow_name=_PIPELINE_STATE.get("workflow_name", "default"),
        status=_PIPELINE_STATE.get("status", "idle"),
        current_step=_PIPELINE_STATE.get("current_step"),
        started_at=_PIPELINE_STATE.get("started_at"),
        completed_at=_PIPELINE_STATE.get("completed_at"),
        step_results=_PIPELINE_STATE.get("step_results", []),
        error=_PIPELINE_STATE.get("error"),
        duration_seconds=_PIPELINE_STATE.get("duration_seconds", 0.0),
    )
