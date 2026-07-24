"""Workflow engine for LeadForge AI automation.

Defines and executes configurable workflows with resumable steps.
"""

from __future__ import annotations

import asyncio
import logging
from datetime import datetime
from typing import Any, Callable, Coroutine, Optional

from automation.models import LeadProcessingState, PipelineRun, PipelineStep, StepResult, TaskStatus
from automation.retry_manager import RetryManager
from automation.state_machine import LeadStateMachine

logger = logging.getLogger(__name__)


class WorkflowEngine:
    """Engine for defining and executing workflows.

    Supports resumable workflows with state tracking and retry logic.
    """

    def __init__(
        self,
        state_machine: LeadStateMachine | None = None,
        retry_manager: RetryManager | None = None,
    ) -> None:
        """Initialize workflow engine.

        Args:
            state_machine: State machine for lead processing.
            retry_manager: Retry manager for failed steps.
        """
        self.state_machine = state_machine or LeadStateMachine()
        self.retry_manager = retry_manager or RetryManager()
        self._workflows: dict[str, list[PipelineStep]] = {}
        self._active_runs: dict[str, PipelineRun] = {}

    def register_workflow(self, name: str, steps: list[PipelineStep]) -> None:
        """Register a workflow definition.

        Args:
            name: Workflow name.
            steps: List of pipeline steps.
        """
        self._workflows[name] = steps
        logger.info(f"Registered workflow '{name}' with {len(steps)} steps")

    def get_workflow(self, name: str) -> list[PipelineStep] | None:
        """Get a registered workflow.

        Args:
            name: Workflow name.

        Returns:
            List of steps or None if not found.
        """
        return self._workflows.get(name)

    def list_workflows(self) -> list[str]:
        """List all registered workflow names.

        Returns:
            List of workflow names.
        """
        return list(self._workflows.keys())

    async def execute(
        self,
        workflow_name: str,
        lead_id: str | None = None,
        resume_from: str | None = None,
        context: dict[str, Any] | None = None,
    ) -> PipelineRun:
        """Execute a workflow.

        Args:
            workflow_name: Name of workflow to execute.
            lead_id: Optional lead identifier.
            resume_from: Step name to resume from.
            context: Optional execution context.

        Returns:
            PipelineRun with execution results.
        """
        steps = self._workflows.get(workflow_name)
        if not steps:
            raise ValueError(f"Workflow '{workflow_name}' not found")

        run_id = f"run-{datetime.now().strftime('%Y%m%d%H%M%S')}-{id(self)}"
        run = PipelineRun(
            run_id=run_id,
            workflow_name=workflow_name,
            lead_id=lead_id,
            status=TaskStatus.RUNNING,
            started_at=datetime.now(),
            metadata=context or {},
        )
        self._active_runs[run_id] = run

        logger.info(f"Starting workflow '{workflow_name}' (run_id={run_id})")

        try:
            # Determine starting step
            start_index = 0
            if resume_from:
                for i, step in enumerate(steps):
                    if step.name == resume_from:
                        start_index = i
                        break

            # Execute steps
            for i in range(start_index, len(steps)):
                step = steps[i]
                run.current_step = step.name

                result = await self._execute_step(run, step)
                run.step_results.append(result)

                if result.status == TaskStatus.FAILED and step.required:
                    run.status = TaskStatus.FAILED
                    run.error = result.error
                    run.completed_at = datetime.now()
                    logger.error(
                        f"Workflow '{workflow_name}' failed at step '{step.name}': {result.error}"
                    )
                    return run

            run.status = TaskStatus.COMPLETED
            run.completed_at = datetime.now()
            logger.info(f"Workflow '{workflow_name}' completed successfully")

        except Exception as e:
            run.status = TaskStatus.FAILED
            run.error = str(e)
            run.completed_at = datetime.now()
            logger.error(f"Workflow '{workflow_name}' failed: {e}")

        return run

    async def _execute_step(
        self, run: PipelineRun, step: PipelineStep
    ) -> StepResult:
        """Execute a single workflow step.

        Args:
            run: Current pipeline run.
            step: Step to execute.

        Returns:
            StepResult with execution outcome.
        """
        result = StepResult(
            step_name=step.name,
            status=TaskStatus.RUNNING,
            started_at=datetime.now(),
        )

        try:
            logger.debug(f"Executing step '{step.name}'")

            # Execute with retry logic
            output = await self.retry_manager.execute_with_retry(
                task_id=f"{run.run_id}-{step.name}",
                func=step.handler,
                run=run,
                policy=step.retry_policy,
            )

            result.status = TaskStatus.COMPLETED
            result.output = output
            result.completed_at = datetime.now()

            logger.debug(f"Step '{step.name}' completed")

        except Exception as e:
            result.status = TaskStatus.FAILED
            result.error = str(e)
            result.completed_at = datetime.now()
            logger.error(f"Step '{step.name}' failed: {e}")

        return result

    def get_active_run(self, run_id: str) -> PipelineRun | None:
        """Get an active pipeline run.

        Args:
            run_id: Run identifier.

        Returns:
            PipelineRun if found, None otherwise.
        """
        return self._active_runs.get(run_id)

    def cancel_run(self, run_id: str) -> bool:
        """Cancel an active pipeline run.

        Args:
            run_id: Run identifier.

        Returns:
            True if run was cancelled, False if not found.
        """
        run = self._active_runs.get(run_id)
        if run:
            run.status = TaskStatus.CANCELLED
            run.completed_at = datetime.now()
            del self._active_runs[run_id]
            logger.info(f"Cancelled pipeline run {run_id}")
            return True
        return False

    def get_resumable_runs(self) -> list[PipelineRun]:
        """Get all runs that can be resumed.

        Returns:
            List of resumable pipeline runs.
        """
        resumable = []
        for run in self._active_runs.values():
            if run.status == TaskStatus.FAILED:
                # Find the last successful step
                last_success = None
                for result in reversed(run.step_results):
                    if result.status == TaskStatus.COMPLETED:
                        last_success = result.step_name
                        break
                if last_success:
                    run.metadata["resume_from"] = last_success
                    resumable.append(run)
        return resumable
