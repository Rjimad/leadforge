"""Tests for job scheduler."""

from __future__ import annotations

import asyncio
import pytest
from datetime import datetime, timedelta
from unittest.mock import AsyncMock, MagicMock, patch

from automation.models import ScheduledJob
from automation.scheduler import JobScheduler


class TestJobScheduler:
    """Tests for JobScheduler."""

    @pytest.fixture
    def scheduler(self) -> JobScheduler:
        """Create scheduler instance."""
        return JobScheduler()

    @pytest.fixture
    def sample_job(self) -> ScheduledJob:
        """Create sample scheduled job."""
        return ScheduledJob(
            job_id="job-001",
            name="test_job",
            workflow_name="default",
            schedule="1h",
        )

    def test_initialization(self, scheduler: JobScheduler) -> None:
        """Test scheduler initialization."""
        assert scheduler is not None
        assert scheduler._jobs == {}
        assert scheduler._running is False

    def test_register_job(self, scheduler: JobScheduler, sample_job: ScheduledJob) -> None:
        """Test registering a job."""
        scheduler.register_job(sample_job)
        assert "job-001" in scheduler._jobs
        assert scheduler._jobs["job-001"] == sample_job

    def test_unregister_job(self, scheduler: JobScheduler, sample_job: ScheduledJob) -> None:
        """Test unregistering a job."""
        scheduler.register_job(sample_job)
        result = scheduler.unregister_job("job-001")
        assert result is True
        assert "job-001" not in scheduler._jobs

    def test_unregister_job_not_found(self, scheduler: JobScheduler) -> None:
        """Test unregistering non-existent job."""
        result = scheduler.unregister_job("nonexistent")
        assert result is False

    def test_get_job(self, scheduler: JobScheduler, sample_job: ScheduledJob) -> None:
        """Test getting a job by ID."""
        scheduler.register_job(sample_job)
        job = scheduler.get_job("job-001")
        assert job == sample_job

    def test_get_job_not_found(self, scheduler: JobScheduler) -> None:
        """Test getting non-existent job."""
        assert scheduler.get_job("nonexistent") is None

    def test_list_jobs(self, scheduler: JobScheduler, sample_job: ScheduledJob) -> None:
        """Test listing all jobs."""
        scheduler.register_job(sample_job)
        jobs = scheduler.list_jobs()
        assert len(jobs) == 1
        assert jobs[0] == sample_job

    def test_enable_job(self, scheduler: JobScheduler, sample_job: ScheduledJob) -> None:
        """Test enabling a job."""
        sample_job.enabled = False
        scheduler.register_job(sample_job)
        result = scheduler.enable_job("job-001")
        assert result is True
        assert sample_job.enabled is True

    def test_disable_job(self, scheduler: JobScheduler, sample_job: ScheduledJob) -> None:
        """Test disabling a job."""
        scheduler.register_job(sample_job)
        result = scheduler.disable_job("job-001")
        assert result is True
        assert sample_job.enabled is False

    def test_calculate_next_run_interval_minutes(self, scheduler: JobScheduler) -> None:
        """Test calculating next run for minute interval."""
        job = ScheduledJob(job_id="job-001", name="test", workflow_name="default", schedule="30m")
        now = datetime(2024, 1, 1, 12, 0, 0)
        next_run = scheduler._calculate_next_run(job, now)
        assert next_run == now + timedelta(minutes=30)

    def test_calculate_next_run_interval_hours(self, scheduler: JobScheduler) -> None:
        """Test calculating next run for hour interval."""
        job = ScheduledJob(job_id="job-001", name="test", workflow_name="default", schedule="2h")
        now = datetime(2024, 1, 1, 12, 0, 0)
        next_run = scheduler._calculate_next_run(job, now)
        assert next_run == now + timedelta(hours=2)

    def test_calculate_next_run_interval_days(self, scheduler: JobScheduler) -> None:
        """Test calculating next run for day interval."""
        job = ScheduledJob(job_id="job-001", name="test", workflow_name="default", schedule="1d")
        now = datetime(2024, 1, 1, 12, 0, 0)
        next_run = scheduler._calculate_next_run(job, now)
        assert next_run == now + timedelta(days=1)

    def test_calculate_next_run_cron(self, scheduler: JobScheduler) -> None:
        """Test calculating next run for cron-like schedule."""
        job = ScheduledJob(job_id="job-001", name="test", workflow_name="default", schedule="0 9 * * *")
        now = datetime(2024, 1, 1, 12, 0, 0)
        next_run = scheduler._calculate_next_run(job, now)
        assert next_run.hour == 9
        assert next_run.minute == 0

    def test_should_run_when_next_run_passed(self, scheduler: JobScheduler, sample_job: ScheduledJob) -> None:
        """Test should_run when next_run is in the past."""
        sample_job.next_run = datetime.now() - timedelta(minutes=1)
        assert scheduler._should_run(sample_job, datetime.now())

    def test_should_run_when_next_run_future(self, scheduler: JobScheduler, sample_job: ScheduledJob) -> None:
        """Test should_run when next_run is in the future."""
        sample_job.next_run = datetime.now() + timedelta(minutes=10)
        assert not scheduler._should_run(sample_job, datetime.now())

    def test_get_job_status(self, scheduler: JobScheduler, sample_job: ScheduledJob) -> None:
        """Test getting job status."""
        scheduler.register_job(sample_job)
        status = scheduler.get_job_status("job-001")
        assert status is not None
        assert status["job_id"] == "job-001"
        assert status["name"] == "test_job"

    def test_get_job_status_not_found(self, scheduler: JobScheduler) -> None:
        """Test getting status for non-existent job."""
        assert scheduler.get_job_status("nonexistent") is None
