"""Tests for workflow engine."""

from __future__ import annotations

import asyncio
import pytest
from datetime import datetime
from unittest.mock import AsyncMock, MagicMock

from automation.models import JobStatus, LeadProcessingState, PipelineRun, PipelineStep, StepResult, TaskStatus
from automation.retry_manager import RetryManager
from automation.state_machine import LeadStateMachine
from automation.workflow import WorkflowEngine


class TestWorkflowEngine:
    """Tests for WorkflowEngine."""

    @pytest.fixture
    def workflow_engine(self) -> WorkflowEngine:
        """Create workflow engine instance."""
        return WorkflowEngine()

    @pytest.fixture
    def sample_step(self) -> PipelineStep:
        """Create sample pipeline step."""
        async def handler(run: PipelineRun) -> str:
            return "success"

        return PipelineStep(name="test_step", handler=handler)

    def test_initialization(self, workflow_engine: WorkflowEngine) -> None:
        """Test workflow engine initialization."""
        assert workflow_engine is not None
        assert workflow_engine.state_machine is not None
        assert workflow_engine.retry_manager is not None

    def test_register_workflow(self, workflow_engine: WorkflowEngine, sample_step: PipelineStep) -> None:
        """Test registering a workflow."""
        workflow_engine.register_workflow("test_workflow", [sample_step])
        assert "test_workflow" in workflow_engine.list_workflows()

    def test_get_workflow(self, workflow_engine: WorkflowEngine, sample_step: PipelineStep) -> None:
        """Test getting a registered workflow."""
        workflow_engine.register_workflow("test_workflow", [sample_step])
        steps = workflow_engine.get_workflow("test_workflow")
        assert steps is not None
        assert len(steps) == 1

    def test_get_workflow_not_found(self, workflow_engine: WorkflowEngine) -> None:
        """Test getting non-existent workflow."""
        assert workflow_engine.get_workflow("nonexistent") is None

    def test_list_workflows(self, workflow_engine: WorkflowEngine, sample_step: PipelineStep) -> None:
        """Test listing workflows."""
        workflow_engine.register_workflow("workflow1", [sample_step])
        workflow_engine.register_workflow("workflow2", [sample_step])
        workflows = workflow_engine.list_workflows()
        assert len(workflows) == 2
        assert "workflow1" in workflows
        assert "workflow2" in workflows

    @pytest.mark.asyncio
    async def test_execute_workflow(self, workflow_engine: WorkflowEngine, sample_step: PipelineStep) -> None:
        """Test executing a workflow."""
        workflow_engine.register_workflow("test", [sample_step])
        run = await workflow_engine.execute("test", lead_id="lead-001")
        assert run.status == TaskStatus.COMPLETED
        assert run.lead_id == "lead-001"
        assert len(run.step_results) == 1
        assert run.step_results[0].status == TaskStatus.COMPLETED

    @pytest.mark.asyncio
    async def test_execute_workflow_not_found(self, workflow_engine: WorkflowEngine) -> None:
        """Test executing non-existent workflow."""
        with pytest.raises(ValueError, match="not found"):
            await workflow_engine.execute("nonexistent")

    @pytest.mark.asyncio
    async def test_execute_with_resume(self, workflow_engine: WorkflowEngine) -> None:
        """Test executing workflow with resume."""
        step1 = PipelineStep(name="step1", handler=AsyncMock(return_value="step1_done"))
        step2 = PipelineStep(name="step2", handler=AsyncMock(return_value="step2_done"))

        workflow_engine.register_workflow("test", [step1, step2])
        run = await workflow_engine.execute("test", resume_from="step1")
        assert run.status == TaskStatus.COMPLETED

    @pytest.mark.asyncio
    async def test_get_active_run(self, workflow_engine: WorkflowEngine, sample_step: PipelineStep) -> None:
        """Test getting active run."""
        workflow_engine.register_workflow("test", [sample_step])
        run = await workflow_engine.execute("test")
        active_run = workflow_engine.get_active_run(run.run_id)
        assert active_run is not None
        assert active_run.run_id == run.run_id

    def test_get_active_run_not_found(self, workflow_engine: WorkflowEngine) -> None:
        """Test getting non-existent active run."""
        assert workflow_engine.get_active_run("nonexistent") is None

    @pytest.mark.asyncio
    async def test_cancel_run(self, workflow_engine: WorkflowEngine, sample_step: PipelineStep) -> None:
        """Test cancelling a run."""
        workflow_engine.register_workflow("test", [sample_step])
        run = await workflow_engine.execute("test")
        result = workflow_engine.cancel_run(run.run_id)
        assert result is True
        assert workflow_engine.get_active_run(run.run_id) is None

    def test_cancel_run_not_found(self, workflow_engine: WorkflowEngine) -> None:
        """Test cancelling non-existent run."""
        assert workflow_engine.cancel_run("nonexistent") is False

    @pytest.mark.asyncio
    async def test_get_resumable_runs(self, workflow_engine: WorkflowEngine) -> None:
        """Test getting resumable runs."""
        step = PipelineStep(name="step1", handler=AsyncMock(return_value="done"))
        workflow_engine.register_workflow("test", [step])

        # Create a failed run
        run = PipelineRun(run_id="run-001", workflow_name="test", status=TaskStatus.FAILED)
        run.step_results.append(StepResult(
            step_name="step1",
            status=TaskStatus.COMPLETED,
            started_at=datetime.now(),
        ))
        workflow_engine._active_runs["run-001"] = run

        resumable = workflow_engine.get_resumable_runs()
        assert len(resumable) == 1
        assert resumable[0].run_id == "run-001"
