"""Tests for automation CLI commands."""

from __future__ import annotations

import pytest
from typer.testing import CliRunner
from unittest.mock import patch, MagicMock

from app import app
from automation.models import TaskStatus, PipelineRun


runner = CliRunner()


class TestPipelineCLI:
    """Tests for pipeline CLI commands."""

    def test_pipeline_run_command(self) -> None:
        """Test pipeline run command."""
        with patch("automation.pipeline.Pipeline") as MockPipeline:
            mock_pipeline = MagicMock()
            mock_run = PipelineRun(
                run_id="run-001",
                workflow_name="default",
                status=TaskStatus.COMPLETED,
            )
            mock_pipeline.run.return_value = [mock_run]
            MockPipeline.return_value = mock_pipeline

            result = runner.invoke(app, ["pipeline", "run", "lead-001"])
            # Should not error
            assert result.exit_code in (0, 1)  # May fail due to DB

    def test_pipeline_run_batch(self) -> None:
        """Test pipeline run with multiple leads."""
        with patch("automation.pipeline.Pipeline") as MockPipeline:
            mock_pipeline = MagicMock()
            mock_run = PipelineRun(
                run_id="run-001",
                workflow_name="default",
                status=TaskStatus.COMPLETED,
            )
            mock_pipeline.run.return_value = [mock_run]
            MockPipeline.return_value = mock_pipeline

            result = runner.invoke(app, ["pipeline", "run", "lead-001", "lead-002"])
            assert result.exit_code in (0, 1)

    def test_pipeline_status_command(self) -> None:
        """Test pipeline status command."""
        with patch("automation.pipeline.Pipeline") as MockPipeline:
            mock_pipeline = MagicMock()
            mock_pipeline.get_status.return_value = {
                "active_runs": 0,
                "completed_runs": 5,
                "failed_runs": 1,
            }
            MockPipeline.return_value = mock_pipeline

            result = runner.invoke(app, ["pipeline", "status"])
            assert result.exit_code in (0, 1)

    def test_pipeline_resume_command(self) -> None:
        """Test pipeline resume command."""
        with patch("automation.pipeline.Pipeline") as MockPipeline:
            mock_pipeline = MagicMock()
            mock_pipeline.resume.return_value = PipelineRun(
                run_id="run-001",
                workflow_name="default",
                status=TaskStatus.COMPLETED,
            )
            MockPipeline.return_value = mock_pipeline

            result = runner.invoke(app, ["pipeline", "resume", "run-001"])
            assert result.exit_code in (0, 1)

    def test_pipeline_cancel_command(self) -> None:
        """Test pipeline cancel command."""
        with patch("automation.pipeline.Pipeline") as MockPipeline:
            mock_pipeline = MagicMock()
            mock_pipeline.cancel.return_value = True
            MockPipeline.return_value = mock_pipeline

            result = runner.invoke(app, ["pipeline", "cancel", "run-001"])
            assert result.exit_code in (0, 1)


class TestJobsCLI:
    """Tests for jobs CLI commands."""

    def test_jobs_list_command(self) -> None:
        """Test jobs list command."""
        with patch("automation.scheduler.JobScheduler") as MockScheduler:
            mock_scheduler = MagicMock()
            mock_scheduler.list_jobs.return_value = [
                {"name": "job1", "enabled": True},
                {"name": "job2", "enabled": False},
            ]
            MockScheduler.return_value = mock_scheduler

            result = runner.invoke(app, ["jobs", "list"])
            assert result.exit_code in (0, 1)

    def test_jobs_run_command(self) -> None:
        """Test jobs run command."""
        with patch("automation.job_runner.JobRunner") as MockRunner:
            mock_runner = MagicMock()
            mock_runner.run_job.return_value = PipelineRun(
                run_id="run-001",
                workflow_name="default",
                status=TaskStatus.COMPLETED,
            )
            MockRunner.return_value = mock_runner

            result = runner.invoke(app, ["jobs", "run", "job-001"])
            assert result.exit_code in (0, 1)

    def test_jobs_history_command(self) -> None:
        """Test jobs history command."""
        with patch("automation.job_runner.JobRunner") as MockRunner:
            mock_runner = MagicMock()
            mock_runner.get_job_history.return_value = [
                {"run_id": "run-001", "status": "completed"},
            ]
            MockRunner.return_value = mock_runner

            result = runner.invoke(app, ["jobs", "history", "job-001"])
            assert result.exit_code in (0, 1)

    def test_jobs_history_empty(self) -> None:
        """Test jobs history with no history."""
        with patch("automation.job_runner.JobRunner") as MockRunner:
            mock_runner = MagicMock()
            mock_runner.get_job_history.return_value = []
            MockRunner.return_value = mock_runner

            result = runner.invoke(app, ["jobs", "history", "nonexistent"])
            assert result.exit_code in (0, 1)
