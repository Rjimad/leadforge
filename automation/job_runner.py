"""Job runner for LeadForge AI automation.

Executes pipeline jobs and manages their lifecycle.
"""

from __future__ import annotations

import asyncio
import logging
from datetime import datetime
from typing import Any, Callable, Coroutine, Optional

from automation.models import JobStatus, PipelineRun, ScheduledJob
from automation.pipeline import Pipeline
from automation.retry_manager import RetryManager

logger = logging.getLogger(__name__)


class JobRunner:
    """Runs pipeline jobs with lifecycle management.

    Handles job execution, monitoring, and result tracking.
    """

    def __init__(
        self,
        pipeline: Pipeline | None = None,
        retry_manager: RetryManager | None = None,
    ) -> None:
        """Initialize job runner.

        Args:
            pipeline: Pipeline instance.
            retry_manager: Retry manager instance.
        """
        self.pipeline = pipeline or Pipeline()
        self.retry_manager = retry_manager or RetryManager()
        self._active_jobs: dict[str, asyncio.Task[Any]] = {}
        self._job_results: dict[str, PipelineRun] = {}

    async def run_job(
        self,
        job_id: str,
        lead_ids: list[str],
        workflow_name: str = "default",
    ) -> PipelineRun:
        """Run a job for a list of leads.

        Args:
            job_id: Job identifier.
            lead_ids: List of lead IDs to process.
            workflow_name: Workflow to use.

        Returns:
            Aggregated PipelineRun result.
        """
        logger.info(f"Starting job {job_id} for {len(lead_ids)} leads")

        run = await self.pipeline.run(
            lead_ids=lead_ids,
            workflow_name=workflow_name,
        )

        self._job_results[job_id] = run
        return run

    async def run_manual(
        self,
        lead_ids: list[str],
        workflow_name: str = "default",
    ) -> list[PipelineRun]:
        """Run a manual job for specific leads.

        Args:
            lead_ids: List of lead IDs to process.
            workflow_name: Workflow to use.

        Returns:
            List of pipeline runs.
        """
        return await self.pipeline.run(lead_ids, workflow_name)

    async def run_recurring(
        self,
        job: ScheduledJob,
        workflow_name: str = "default",
    ) -> None:
        """Run a recurring job.

        Args:
            job: Scheduled job configuration.
            workflow_name: Workflow to use.
        """
        logger.info(f"Starting recurring job '{job.name}'")

        while job.enabled:
            try:
                await self.run_job(job.job_id, [], workflow_name)
                await asyncio.sleep(60)  # Check every minute
            except asyncio.CancelledError:
                logger.info(f"Recurring job '{job.name}' cancelled")
                break
            except Exception as e:
                logger.error(f"Recurring job '{job.name}' error: {e}")
                await asyncio.sleep(60)

    def get_job_result(self, job_id: str) -> PipelineRun | None:
        """Get result of a completed job.

        Args:
            job_id: Job identifier.

        Returns:
            PipelineRun if found, None otherwise.
        """
        return self._job_results.get(job_id)

    def cancel_job(self, job_id: str) -> bool:
        """Cancel a running job.

        Args:
            job_id: Job identifier.

        Returns:
            True if job was cancelled, False if not found.
        """
        task = self._active_jobs.get(job_id)
        if task:
            task.cancel()
            del self._active_jobs[job_id]
            logger.info(f"Cancelled job {job_id}")
            return True
        return False

    def get_active_jobs(self) -> list[str]:
        """Get list of active job IDs.

        Returns:
            List of active job identifiers.
        """
        return list(self._active_jobs.keys())

    def get_job_history(self, job_id: str) -> list[dict[str, Any]]:
        """Get execution history for a job.

        Args:
            job_id: Job identifier.

        Returns:
            List of execution records.
        """
        result = self._job_results.get(job_id)
        if result:
            return [result.to_dict()]
        return []
