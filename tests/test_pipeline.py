"""Tests for pipeline orchestrator."""

from __future__ import annotations

import asyncio
from datetime import datetime
import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from automation.models import LeadProcessingState, PipelineRun, PipelineStep, StepResult, TaskStatus
from automation.pipeline import Pipeline
from automation.state_machine import LeadStateMachine
from automation.workflow import WorkflowEngine


class TestPipeline:
    """Tests for Pipeline."""

    @pytest.fixture
    def pipeline(self) -> Pipeline:
        """Create pipeline instance."""
        return Pipeline()

    def test_initialization(self, pipeline: Pipeline) -> None:
        """Test pipeline initialization."""
        assert pipeline is not None
        assert pipeline.workflow_engine is not None
        assert pipeline.state_machine is not None

    def test_register_step_handler(self, pipeline: Pipeline) -> None:
        """Test registering a step handler."""
        async def custom_handler(run: PipelineRun) -> dict:
            return {"custom": True}

        pipeline.register_step_handler("custom_step", custom_handler)
        assert "custom_step" in pipeline._step_handlers

    @pytest.mark.asyncio
    async def test_run_single(self, pipeline: Pipeline) -> None:
        """Test running pipeline for a single lead."""
        with patch.object(pipeline.workflow_engine, "execute") as mock_execute:
            mock_run = PipelineRun(
                run_id="run-001",
                workflow_name="default",
                lead_id="lead-001",
                status=TaskStatus.COMPLETED,
            )
            mock_execute.return_value = mock_run

            run = await pipeline.run_single("lead-001")
            assert run.lead_id == "lead-001"
            assert run.status == TaskStatus.COMPLETED

    @pytest.mark.asyncio
    async def test_run_multiple(self, pipeline: Pipeline) -> None:
        """Test running pipeline for multiple leads."""
        with patch.object(pipeline.workflow_engine, "execute") as mock_execute:
            mock_run = PipelineRun(
                run_id="run-001",
                workflow_name="default",
                lead_id="lead-001",
                status=TaskStatus.COMPLETED,
            )
            mock_execute.return_value = mock_run

            runs = await pipeline.run(["lead-001", "lead-002"])
            assert len(runs) == 2

    @pytest.mark.asyncio
    async def test_resume_failed(self, pipeline: Pipeline) -> None:
        """Test resuming a failed pipeline."""
        failed_run = PipelineRun(
            run_id="run-001",
            workflow_name="default",
            lead_id="lead-001",
            status=TaskStatus.FAILED,
            metadata={"resume_from": "verify_shopify"},
        )
        failed_run.step_results.append(
            StepResult(step_name="step1", status=TaskStatus.COMPLETED, started_at=datetime.now())
        )
        pipeline.workflow_engine._active_runs["run-001"] = failed_run

        with patch.object(pipeline, "run_single") as mock_run_single:
            mock_run_single.return_value = PipelineRun(
                run_id="run-002",
                workflow_name="default",
                lead_id="lead-001",
                status=TaskStatus.COMPLETED,
            )
            result = await pipeline.resume_failed("lead-001")
            assert result is not None

    @pytest.mark.asyncio
    async def test_resume_failed_not_found(self, pipeline: Pipeline) -> None:
        """Test resuming when no failed run found."""
        result = await pipeline.resume_failed("nonexistent")
        assert result is None

    def test_get_run_status(self, pipeline: Pipeline) -> None:
        """Test getting run status."""
        run = PipelineRun(run_id="run-001", workflow_name="default")
        pipeline.workflow_engine._active_runs["run-001"] = run

        status = pipeline.get_run_status("run-001")
        assert status is not None
        assert status["run_id"] == "run-001"

    def test_get_run_status_not_found(self, pipeline: Pipeline) -> None:
        """Test getting status for non-existent run."""
        assert pipeline.get_run_status("nonexistent") is None

    def test_default_workflow_registered(self, pipeline: Pipeline) -> None:
        """Test that default workflow is registered."""
        assert "default" in pipeline.workflow_engine.list_workflows()

    def test_default_workflow_steps(self, pipeline: Pipeline) -> None:
        """Test default workflow has expected steps."""
        steps = pipeline.workflow_engine.get_workflow("default")
        assert steps is not None
        assert len(steps) == 8
        step_names = [s.name for s in steps]
        assert "discover" in step_names
        assert "audit" in step_names
        assert "qualify" in step_names
        assert "save_results" in step_names
