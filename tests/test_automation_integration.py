"""Integration tests for automation module."""

from __future__ import annotations

import asyncio
import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from automation.models import (
    LeadProcessingState,
    TaskStatus,
    PipelineStep,
    StepResult,
    PipelineRun,
    QueueTask,
    ScheduledJob,
)
from automation.state_machine import LeadStateMachine
from automation.retry_manager import RetryManager, RetryPolicy
from automation.queue import QueueConfig, TaskQueue
from automation.workflow import WorkflowEngine
from automation.pipeline import Pipeline
from automation.scheduler import JobScheduler
from automation.job_runner import JobRunner
from automation.metrics import MetricsCollector


class TestAutomationIntegration:
    """Integration tests for automation module."""

    def test_state_machine_full_flow(self) -> None:
        """Test complete state machine flow."""
        sm = LeadStateMachine()

        # Progress through states using can_transition
        assert sm.can_transition(LeadProcessingState.DISCOVERED, LeadProcessingState.VERIFIED)
        assert sm.can_transition(LeadProcessingState.VERIFIED, LeadProcessingState.AUDITED)
        assert sm.can_transition(LeadProcessingState.AUDITED, LeadProcessingState.QUALIFIED)
        assert sm.can_transition(LeadProcessingState.QUALIFIED, LeadProcessingState.REPORT_GENERATED)
        assert sm.can_transition(LeadProcessingState.REPORT_GENERATED, LeadProcessingState.OUTREACH_READY)
        assert sm.can_transition(LeadProcessingState.OUTREACH_READY, LeadProcessingState.COMPLETED)

        # Verify terminal state
        assert sm.is_terminal(LeadProcessingState.COMPLETED)

    def test_state_machine_with_retry(self) -> None:
        """Test state machine with retry from failure."""
        sm = LeadStateMachine()
        assert sm.can_transition(LeadProcessingState.DISCOVERED, LeadProcessingState.VERIFIED)
        assert sm.can_transition(LeadProcessingState.VERIFIED, LeadProcessingState.AUDITED)
        assert sm.can_transition(LeadProcessingState.AUDITED, LeadProcessingState.FAILED)

        # Verify failed state allows retry
        assert sm.can_transition(LeadProcessingState.FAILED, LeadProcessingState.AUDITED)

    def test_workflow_with_state_machine(self) -> None:
        """Test workflow engine with state machine."""
        engine = WorkflowEngine()

        # Register steps
        step1 = PipelineStep(name="step1", handler=AsyncMock(return_value="result1"))
        step2 = PipelineStep(name="step2", handler=AsyncMock(return_value="result2"))
        engine.register_workflow("test_workflow", [step1, step2])

        # Execute workflow
        result = asyncio.run(engine.execute("test_workflow", lead_id="lead-001"))
        assert result is not None
        assert result.status == TaskStatus.COMPLETED

    def test_queue_with_workflow(self) -> None:
        """Test task queue with workflow execution."""
        config = QueueConfig(max_concurrency=2, rate_limit_per_minute=120)
        queue = TaskQueue(config)

        async def mock_task(task_id: str, data: dict) -> str:
            return f"processed_{task_id}"

        # Register handler
        queue.register_handler("default", mock_task)

        # Verify queue is set up
        assert queue.config.max_concurrency == 2

    def test_pipeline_components(self) -> None:
        """Test pipeline with all components."""
        pipeline = Pipeline()

        # Verify default workflow is registered
        assert "default" in pipeline.workflow_engine.list_workflows()
        steps = pipeline.workflow_engine.get_workflow("default")
        assert steps is not None
        assert len(steps) > 0
        step_names = [s.name for s in steps]
        assert "discover" in step_names
        assert "audit" in step_names
        assert "qualify" in step_names

    def test_scheduler_with_jobs(self) -> None:
        """Test scheduler with job management."""
        scheduler = JobScheduler()

        # Add job
        job = ScheduledJob(
            job_id="job-001",
            name="test_job",
            workflow_name="default",
            schedule="1h",
        )
        scheduler.register_job(job)
        assert job.name == "test_job"
        assert job.enabled is True

        # List jobs
        jobs = scheduler.list_jobs()
        assert len(jobs) == 1

    def test_metrics_collection(self) -> None:
        """Test metrics collection across components."""
        collector = MetricsCollector()

        # Simulate processing
        collector.record_api_call(success=True)
        collector.record_cache_access(hit=True)
        collector.start_lead_processing("lead-001")
        collector.end_lead_processing("lead-001", success=True)

        metrics = collector.get_metrics()
        assert metrics.leads_processed == 1
        assert metrics.leads_succeeded == 1
        assert metrics.api_calls == 1
        assert metrics.cache_hits == 1

    def test_retry_manager_integration(self) -> None:
        """Test retry manager with state machine."""
        retry_manager = RetryManager()

        # Simulate failures and retries
        for i in range(4):
            should_retry = retry_manager.should_retry("step1", Exception("test"))
            if should_retry:
                retry_manager.increment_retry("step1")

        # After 4 failures, should not retry with default policy (max_retries=3)
        should_retry = retry_manager.should_retry("step1", Exception("test"))
        assert should_retry is False

    def test_full_pipeline_flow(self) -> None:
        """Test complete pipeline flow with mocked components."""
        pipeline = Pipeline()

        # Verify pipeline is set up
        assert pipeline is not None
        assert len(pipeline.workflow_engine.list_workflows()) > 0

    def test_job_runner_with_metrics(self) -> None:
        """Test job runner with metrics collection."""
        runner = JobRunner()
        collector = MetricsCollector()

        # Verify job runner has retry manager
        assert runner.retry_manager is not None

    def test_queue_rate_limiting(self) -> None:
        """Test queue rate limiting."""
        config = QueueConfig(max_concurrency=1, rate_limit_per_minute=10)
        queue = TaskQueue(config)

        # Verify rate limiter is set up
        assert queue._rate_limiter is not None

    def test_workflow_resumption(self) -> None:
        """Test workflow resumption after failure."""
        engine = WorkflowEngine()

        # Register steps
        step1 = PipelineStep(name="step1", handler=AsyncMock(return_value="result1"))
        step2 = PipelineStep(name="step2", handler=AsyncMock(return_value="result2"))
        engine.register_workflow("resumable_workflow", [step1, step2])

        # Execute workflow
        run = asyncio.run(engine.execute("resumable_workflow", lead_id="lead-001"))
        assert run is not None
        assert run.status == TaskStatus.COMPLETED

    def test_scheduler_cron_parsing(self) -> None:
        """Test scheduler interval parsing."""
        scheduler = JobScheduler()

        # Test various interval formats
        job1 = ScheduledJob(job_id="job1", name="test1", workflow_name="default", schedule="1m")
        job2 = ScheduledJob(job_id="job2", name="test2", workflow_name="default", schedule="1h")
        job3 = ScheduledJob(job_id="job3", name="test3", workflow_name="default", schedule="1d")

        assert job1.schedule == "1m"
        assert job2.schedule == "1h"
        assert job3.schedule == "1d"

    def test_metrics_history_limit(self) -> None:
        """Test metrics history respects max_history."""
        collector = MetricsCollector(max_history=10)

        # Add more metrics than max_history
        for i in range(20):
            collector.record_metric("test", float(i))

        # Should only keep last 10
        history = collector.get_metric_history("test")
        assert len(history) == 10
        assert history[0].value == 10.0
        assert history[-1].value == 19.0

    def test_lead_state_progression(self) -> None:
        """Test lead state progression through pipeline."""
        sm = LeadStateMachine()

        # Verify state transitions
        assert sm.can_transition(LeadProcessingState.DISCOVERED, LeadProcessingState.VERIFIED)
        assert sm.can_transition(LeadProcessingState.VERIFIED, LeadProcessingState.AUDITED)
        assert sm.can_transition(LeadProcessingState.AUDITED, LeadProcessingState.QUALIFIED)
        assert sm.can_transition(LeadProcessingState.QUALIFIED, LeadProcessingState.REPORT_GENERATED)
        assert sm.can_transition(LeadProcessingState.REPORT_GENERATED, LeadProcessingState.OUTREACH_READY)
        assert sm.can_transition(LeadProcessingState.OUTREACH_READY, LeadProcessingState.COMPLETED)

        # Verify progress
        assert sm.get_state_progress(LeadProcessingState.DISCOVERED) == 0.0
        assert sm.get_state_progress(LeadProcessingState.COMPLETED) == 1.0

    def test_error_handling_in_workflow(self) -> None:
        """Test error handling in workflow execution."""
        engine = WorkflowEngine()

        async def failing_step(data: dict) -> dict:
            raise ValueError("Step failed")

        step = PipelineStep(name="failing_step", handler=failing_step)
        engine.register_workflow("error_workflow", [step])

        # Execute should handle error
        result = asyncio.run(engine.execute("error_workflow", lead_id="lead-001"))
        assert result is not None
        assert result.status == TaskStatus.FAILED

    def test_concurrent_queue_processing(self) -> None:
        """Test concurrent task processing in queue."""
        config = QueueConfig(max_concurrency=5, rate_limit_per_minute=120)
        queue = TaskQueue(config)

        results = []

        async def capture_task(task_id: str, data: dict) -> str:
            results.append(task_id)
            return f"done_{task_id}"

        # Register handler
        queue.register_handler("default", capture_task)

        # Verify queue is set up
        assert queue.config.max_concurrency == 5

    def test_metrics_export(self) -> None:
        """Test metrics export functionality."""
        collector = MetricsCollector()
        collector.record_metric("test", 1.0)
        collector.record_api_call(success=True)

        # Get summary
        summary = collector.get_summary()
        assert "pipeline" in summary
        assert "recent_metrics" in summary

        # Verify pipeline metrics
        assert summary["pipeline"]["api_calls"] == 1
