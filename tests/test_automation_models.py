"""Tests for automation models."""

from __future__ import annotations

import pytest
from datetime import datetime, timedelta

from automation.models import (
    JobStatus,
    LeadProcessingState,
    PipelineRun,
    PipelineStep,
    QueueTask,
    RetryPolicy,
    ScheduledJob,
    StepResult,
    TaskStatus,
)


class TestLeadProcessingState:
    """Tests for LeadProcessingState enum."""

    def test_state_values(self) -> None:
        """Test state enum values."""
        assert LeadProcessingState.DISCOVERED == "discovered"
        assert LeadProcessingState.VERIFIED == "verified"
        assert LeadProcessingState.AUDITED == "audited"
        assert LeadProcessingState.QUALIFIED == "qualified"
        assert LeadProcessingState.REPORT_GENERATED == "report_generated"
        assert LeadProcessingState.OUTREACH_READY == "outreach_ready"
        assert LeadProcessingState.COMPLETED == "completed"
        assert LeadProcessingState.FAILED == "failed"

    def test_state_from_string(self) -> None:
        """Test creating state from string."""
        assert LeadProcessingState("discovered") == LeadProcessingState.DISCOVERED
        assert LeadProcessingState("completed") == LeadProcessingState.COMPLETED


class TestJobStatus:
    """Tests for JobStatus enum."""

    def test_status_values(self) -> None:
        """Test status enum values."""
        assert JobStatus.PENDING == "pending"
        assert JobStatus.RUNNING == "running"
        assert JobStatus.PAUSED == "paused"
        assert JobStatus.COMPLETED == "completed"
        assert JobStatus.FAILED == "failed"
        assert JobStatus.CANCELLED == "cancelled"


class TestTaskStatus:
    """Tests for TaskStatus enum."""

    def test_status_values(self) -> None:
        """Test status enum values."""
        assert TaskStatus.PENDING == "pending"
        assert TaskStatus.QUEUED == "queued"
        assert TaskStatus.RUNNING == "running"
        assert TaskStatus.COMPLETED == "completed"
        assert TaskStatus.FAILED == "failed"
        assert TaskStatus.RETRYING == "retrying"
        assert TaskStatus.CANCELLED == "cancelled"


class TestRetryPolicy:
    """Tests for RetryPolicy dataclass."""

    def test_default_policy(self) -> None:
        """Test default retry policy."""
        policy = RetryPolicy()
        assert policy.max_retries == 3
        assert policy.retry_delay_seconds == 5.0
        assert policy.backoff_multiplier == 2.0

    def test_custom_policy(self) -> None:
        """Test custom retry policy."""
        policy = RetryPolicy(max_retries=5, retry_delay_seconds=10.0, backoff_multiplier=3.0)
        assert policy.max_retries == 5
        assert policy.retry_delay_seconds == 10.0
        assert policy.backoff_multiplier == 3.0

    def test_get_delay(self) -> None:
        """Test delay calculation."""
        policy = RetryPolicy(retry_delay_seconds=1.0, backoff_multiplier=2.0)
        assert policy.get_delay(0) == 1.0
        assert policy.get_delay(1) == 2.0
        assert policy.get_delay(2) == 4.0


class TestPipelineStep:
    """Tests for PipelineStep dataclass."""

    def test_create_step(self) -> None:
        """Test creating a pipeline step."""
        step = PipelineStep(
            name="test_step",
            handler=lambda: None,
            timeout_seconds=60.0,
        )
        assert step.name == "test_step"
        assert step.timeout_seconds == 60.0
        assert step.required is True

    def test_step_defaults(self) -> None:
        """Test step default values."""
        step = PipelineStep(name="test", handler=lambda: None)
        assert step.retry_policy == RetryPolicy()
        assert step.timeout_seconds == 300.0
        assert step.required is True
        assert step.metadata == {}


class TestStepResult:
    """Tests for StepResult dataclass."""

    def test_create_result(self) -> None:
        """Test creating a step result."""
        now = datetime.now()
        result = StepResult(
            step_name="test_step",
            status=TaskStatus.COMPLETED,
            started_at=now,
            completed_at=now + timedelta(seconds=5),
        )
        assert result.step_name == "test_step"
        assert result.status == TaskStatus.COMPLETED
        assert result.duration_seconds == 5.0

    def test_result_duration_not_started(self) -> None:
        """Test duration when not started."""
        result = StepResult(
            step_name="test",
            status=TaskStatus.PENDING,
            started_at=datetime.now(),
        )
        assert result.duration_seconds == 0.0

    def test_result_to_dict(self) -> None:
        """Test converting result to dict."""
        now = datetime.now()
        result = StepResult(
            step_name="test_step",
            status=TaskStatus.COMPLETED,
            started_at=now,
            completed_at=now,
            output="test_output",
        )
        d = result.to_dict()
        assert d["step_name"] == "test_step"
        assert d["status"] == "completed"
        assert d["output"] == "test_output"


class TestPipelineRun:
    """Tests for PipelineRun dataclass."""

    def test_create_run(self) -> None:
        """Test creating a pipeline run."""
        run = PipelineRun(
            run_id="run-001",
            workflow_name="default",
            lead_id="lead-001",
        )
        assert run.run_id == "run-001"
        assert run.workflow_name == "default"
        assert run.lead_id == "lead-001"
        assert run.status == JobStatus.PENDING

    def test_run_duration(self) -> None:
        """Test run duration calculation."""
        run = PipelineRun(
            run_id="run-001",
            workflow_name="default",
            started_at=datetime.now(),
            completed_at=datetime.now() + timedelta(seconds=10),
        )
        assert 9.0 <= run.duration_seconds <= 11.0

    def test_get_step_result(self) -> None:
        """Test getting step result."""
        run = PipelineRun(run_id="run-001", workflow_name="default")
        run.step_results.append(StepResult(
            step_name="step1",
            status=TaskStatus.COMPLETED,
            started_at=datetime.now(),
        ))
        result = run.get_step_result("step1")
        assert result is not None
        assert result.step_name == "step1"

    def test_get_step_result_not_found(self) -> None:
        """Test getting non-existent step result."""
        run = PipelineRun(run_id="run-001", workflow_name="default")
        assert run.get_step_result("nonexistent") is None

    def test_run_to_dict(self) -> None:
        """Test converting run to dict."""
        run = PipelineRun(
            run_id="run-001",
            workflow_name="default",
            status=JobStatus.COMPLETED,
        )
        d = run.to_dict()
        assert d["run_id"] == "run-001"
        assert d["workflow_name"] == "default"
        assert d["status"] == "completed"


class TestQueueTask:
    """Tests for QueueTask dataclass."""

    def test_create_task(self) -> None:
        """Test creating a queue task."""
        run = PipelineRun(run_id="run-001", workflow_name="default")
        task = QueueTask(task_id="task-001", pipeline_run=run)
        assert task.task_id == "task-001"
        assert task.priority == 0
        assert task.status == TaskStatus.PENDING

    def test_task_to_dict(self) -> None:
        """Test converting task to dict."""
        run = PipelineRun(run_id="run-001", workflow_name="default")
        task = QueueTask(task_id="task-001", pipeline_run=run, priority=5)
        d = task.to_dict()
        assert d["task_id"] == "task-001"
        assert d["priority"] == 5
        assert d["status"] == "pending"


class TestScheduledJob:
    """Tests for ScheduledJob dataclass."""

    def test_create_job(self) -> None:
        """Test creating a scheduled job."""
        job = ScheduledJob(
            job_id="job-001",
            name="daily_discovery",
            workflow_name="default",
            schedule="1d",
        )
        assert job.job_id == "job-001"
        assert job.name == "daily_discovery"
        assert job.schedule == "1d"
        assert job.enabled is True

    def test_job_defaults(self) -> None:
        """Test job default values."""
        job = ScheduledJob(
            job_id="job-001",
            name="test",
            workflow_name="default",
            schedule="1h",
        )
        assert job.enabled is True
        assert job.last_run is None
        assert job.next_run is None
        assert job.run_count == 0

    def test_job_to_dict(self) -> None:
        """Test converting job to dict."""
        job = ScheduledJob(
            job_id="job-001",
            name="test",
            workflow_name="default",
            schedule="1d",
        )
        d = job.to_dict()
        assert d["job_id"] == "job-001"
        assert d["schedule"] == "1d"
        assert d["enabled"] is True
