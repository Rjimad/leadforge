"""Job scheduler for LeadForge AI automation.

Supports scheduled jobs with cron-like expressions and intervals.
"""

from __future__ import annotations

import asyncio
import logging
from datetime import datetime, timedelta
from typing import Any, Callable, Coroutine, Optional

from automation.models import JobStatus, ScheduledJob

logger = logging.getLogger(__name__)


class JobScheduler:
    """Schedules and manages recurring jobs.

    Supports cron-like schedules and interval-based scheduling.
    """

    def __init__(self) -> None:
        """Initialize job scheduler."""
        self._jobs: dict[str, ScheduledJob] = {}
        self._running_jobs: dict[str, asyncio.Task[Any]] = {}
        self._running = False
        self._wakeup_event = asyncio.Event()

    def register_job(self, job: ScheduledJob) -> None:
        """Register a scheduled job.

        Args:
            job: Job configuration.
        """
        self._jobs[job.job_id] = job
        logger.info(f"Registered scheduled job '{job.name}' (id={job.job_id})")

    def unregister_job(self, job_id: str) -> bool:
        """Unregister a scheduled job.

        Args:
            job_id: Job identifier.

        Returns:
            True if job was removed, False if not found.
        """
        if job_id in self._jobs:
            del self._jobs[job_id]
            logger.info(f"Unregistered job {job_id}")
            return True
        return False

    def get_job(self, job_id: str) -> ScheduledJob | None:
        """Get a scheduled job by ID.

        Args:
            job_id: Job identifier.

        Returns:
            ScheduledJob if found, None otherwise.
        """
        return self._jobs.get(job_id)

    def list_jobs(self) -> list[ScheduledJob]:
        """List all registered jobs.

        Returns:
            List of scheduled jobs.
        """
        return list(self._jobs.values())

    def enable_job(self, job_id: str) -> bool:
        """Enable a scheduled job.

        Args:
            job_id: Job identifier.

        Returns:
            True if job was enabled, False if not found.
        """
        job = self._jobs.get(job_id)
        if job:
            job.enabled = True
            logger.info(f"Enabled job {job_id}")
            return True
        return False

    def disable_job(self, job_id: str) -> bool:
        """Disable a scheduled job.

        Args:
            job_id: Job identifier.

        Returns:
            True if job was disabled, False if not found.
        """
        job = self._jobs.get(job_id)
        if job:
            job.enabled = False
            logger.info(f"Disabled job {job_id}")
            return True
        return False

    async def start(self) -> None:
        """Start the scheduler."""
        if self._running:
            logger.warning("Scheduler is already running")
            return

        self._running = True
        logger.info("Job scheduler started")

        while self._running:
            now = datetime.now()

            for job in list(self._jobs.values()):
                if not job.enabled:
                    continue

                if self._should_run(job, now):
                    await self._run_job(job)

            # Wait for next check
            try:
                await asyncio.wait_for(self._wakeup_event.wait(), timeout=60.0)
            except asyncio.TimeoutError:
                pass

    async def stop(self) -> None:
        """Stop the scheduler."""
        self._running = False
        self._wakeup_event.set()

        # Cancel running jobs
        for task in self._running_jobs.values():
            task.cancel()
        self._running_jobs.clear()

        logger.info("Job scheduler stopped")

    async def run_job_now(self, job_id: str) -> bool:
        """Run a job immediately.

        Args:
            job_id: Job identifier.

        Returns:
            True if job was started, False if not found.
        """
        job = self._jobs.get(job_id)
        if not job:
            return False

        await self._run_job(job)
        return True

    def _should_run(self, job: ScheduledJob, now: datetime) -> bool:
        """Check if a job should run at the given time.

        Args:
            job: Job to check.
            now: Current time.

        Returns:
            True if job should run, False otherwise.
        """
        if job.next_run is None:
            job.next_run = self._calculate_next_run(job, now)
            return False

        if now >= job.next_run:
            return True

        return False

    def _calculate_next_run(
        self, job: ScheduledJob, after: datetime
    ) -> datetime:
        """Calculate next run time for a job.

        Args:
            job: Job configuration.
            after: Time to calculate from.

        Returns:
            Next run time.
        """
        schedule = job.schedule.lower().strip()

        # Handle interval schedules (e.g., "1h", "30m", "1d")
        if schedule.endswith("m"):
            minutes = int(schedule[:-1])
            return after + timedelta(minutes=minutes)
        elif schedule.endswith("h"):
            hours = int(schedule[:-1])
            return after + timedelta(hours=hours)
        elif schedule.endswith("d"):
            days = int(schedule[:-1])
            return after + timedelta(days=days)

        # Handle cron-like schedules (simplified)
        # Format: "minute hour day month weekday"
        parts = schedule.split()
        if len(parts) >= 2:
            try:
                minute = int(parts[0])
                hour = int(parts[1])
                next_run = after.replace(minute=minute, hour=hour, second=0, microsecond=0)
                if next_run <= after:
                    next_run += timedelta(days=1)
                return next_run
            except (ValueError, IndexError):
                pass

        # Default: daily at midnight
        return (after + timedelta(days=1)).replace(
            hour=0, minute=0, second=0, microsecond=0
        )

    async def _run_job(self, job: ScheduledJob) -> None:
        """Execute a scheduled job.

        Args:
            job: Job to execute.
        """
        job.last_run = datetime.now()
        job.run_count += 1
        job.next_run = self._calculate_next_run(job, datetime.now())

        logger.info(f"Running job '{job.name}' (run #{job.run_count})")

        # Create task for job execution
        task = asyncio.create_task(self._execute_job(job))
        self._running_jobs[job.job_id] = task

        try:
            await task
        except Exception as e:
            logger.error(f"Job '{job.name}' failed: {e}")
        finally:
            self._running_jobs.pop(job.job_id, None)

    async def _execute_job(self, job: ScheduledJob) -> None:
        """Execute job logic.

        Args:
            job: Job to execute.
        """
        # This is a placeholder - actual job execution
        # would be configured via register_job_handler
        logger.debug(f"Job '{job.name}' executed")

    def get_job_status(self, job_id: str) -> dict[str, Any] | None:
        """Get status of a scheduled job.

        Args:
            job_id: Job identifier.

        Returns:
            Status dictionary or None if not found.
        """
        job = self._jobs.get(job_id)
        if not job:
            return None

        is_running = job_id in self._running_jobs

        return {
            "job_id": job.job_id,
            "name": job.name,
            "enabled": job.enabled,
            "schedule": job.schedule,
            "last_run": job.last_run.isoformat() if job.last_run else None,
            "next_run": job.next_run.isoformat() if job.next_run else None,
            "run_count": job.run_count,
            "is_running": is_running,
        }
