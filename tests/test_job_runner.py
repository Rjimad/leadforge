"""Tests for job runner."""

from __future__ import annotations

import asyncio
import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from automation.models import PipelineRun, TaskStatus
from automation.job_runner import JobRunner
from automation.pipeline import Pipeline


class TestJobRunner:
    """Tests for JobRunner."""

    @pytest.fixture
    def job_runner(self) -> JobRunner:
        """Create job runner instance."""
        return JobRunner()

    @pytest.fixture
    def mock_pipeline(self) -> MagicMock:
        """Create mock pipeline."""
        pipeline = MagicMock(spec=Pipeline)
        mock_run = PipelineRun(
            run_id="run-001",
            workflow_name="default",
            status=TaskStatus.COMPLETED,
        )
        pipeline.run.return_value = [mock_run]
        return pipeline

    def test_initialization(self, job_runner: JobRunner) -> None:
        """Test job runner initialization."""
        assert job_runner is not None
        assert job_runner.pipeline is not None
        assert job_runner.retry_manager is not None

    @pytest.mark.asyncio
    async def test_run_job(self, job_runner: JobRunner, mock_pipeline: MagicMock) -> None:
        """Test running a job."""
        job_runner.pipeline = mock_pipeline
        runs = await job_runner.run_job("job-001", ["lead-001", "lead-002"])
        assert runs is not None
        assert len(runs) == 1
        assert runs[0].run_id == "run-001"

    @pytest.mark.asyncio
    async def test_run_manual(self, job_runner: JobRunner, mock_pipeline: MagicMock) -> None:
        """Test running a manual job."""
        job_runner.pipeline = mock_pipeline
        runs = await job_runner.run_manual(["lead-001"])
        assert len(runs) == 1

    def test_get_job_result(self, job_runner: JobRunner) -> None:
        """Test getting job result."""
        run = PipelineRun(run_id="run-001", workflow_name="default")
        job_runner._job_results["job-001"] = run
        result = job_runner.get_job_result("job-001")
        assert result == run

    def test_get_job_result_not_found(self, job_runner: JobRunner) -> None:
        """Test getting result for non-existent job."""
        assert job_runner.get_job_result("nonexistent") is None

    @pytest.mark.asyncio
    async def test_cancel_job(self, job_runner: JobRunner) -> None:
        """Test cancelling a job."""
        task = asyncio.create_task(asyncio.sleep(1))
        job_runner._active_jobs["job-001"] = task
        result = job_runner.cancel_job("job-001")
        assert result is True
        assert "job-001" not in job_runner._active_jobs

    def test_cancel_job_not_found(self, job_runner: JobRunner) -> None:
        """Test cancelling non-existent job."""
        result = job_runner.cancel_job("nonexistent")
        assert result is False

    def test_get_active_jobs(self, job_runner: JobRunner) -> None:
        """Test getting active jobs."""
        job_runner._active_jobs["job-001"] = MagicMock()
        active = job_runner.get_active_jobs()
        assert "job-001" in active

    def test_get_job_history(self, job_runner: JobRunner) -> None:
        """Test getting job history."""
        run = PipelineRun(run_id="run-001", workflow_name="default")
        job_runner._job_results["job-001"] = run
        history = job_runner.get_job_history("job-001")
        assert len(history) == 1
        assert history[0]["run_id"] == "run-001"

    def test_get_job_history_not_found(self, job_runner: JobRunner) -> None:
        """Test getting history for non-existent job."""
        history = job_runner.get_job_history("nonexistent")
        assert history == []
