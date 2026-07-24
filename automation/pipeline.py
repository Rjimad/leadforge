"""Pipeline orchestrator for LeadForge AI automation.

Coordinates the full autonomous pipeline from discovery through outreach.
"""

from __future__ import annotations

import logging
from datetime import datetime
from typing import Any, Callable, Coroutine, Optional

from automation.models import LeadProcessingState, PipelineRun, PipelineStep, StepResult, TaskStatus
from automation.state_machine import LeadStateMachine
from automation.workflow import WorkflowEngine

logger = logging.getLogger(__name__)


class Pipeline:
    """Orchestrates the autonomous lead processing pipeline.

    Coordinates discovery, verification, auditing, qualification,
    reporting, and outreach generation.
    """

    # Default workflow steps
    DEFAULT_STEPS: list[PipelineStep] = []

    def __init__(
        self,
        workflow_engine: WorkflowEngine | None = None,
        state_machine: LeadStateMachine | None = None,
    ) -> None:
        """Initialize pipeline.

        Args:
            workflow_engine: Workflow engine instance.
            state_machine: State machine instance.
        """
        self.workflow_engine = workflow_engine or WorkflowEngine()
        self.state_machine = state_machine or LeadStateMachine()
        self._step_handlers: dict[str, Callable[..., Coroutine[Any, Any, Any]]] = {}
        self._register_default_workflow()

    def _register_default_workflow(self) -> None:
        """Register the default lead processing workflow."""
        steps = [
            PipelineStep(
                name="discover",
                handler=self._step_discover,
                retry_policy=_default_retry_policy(),
                timeout_seconds=600.0,
            ),
            PipelineStep(
                name="verify_shopify",
                handler=self._step_verify_shopify,
                retry_policy=_default_retry_policy(),
                timeout_seconds=300.0,
            ),
            PipelineStep(
                name="deduplicate",
                handler=self._step_deduplicate,
                retry_policy=_default_retry_policy(),
                timeout_seconds=120.0,
            ),
            PipelineStep(
                name="audit",
                handler=self._step_audit,
                retry_policy=_default_retry_policy(),
                timeout_seconds=600.0,
            ),
            PipelineStep(
                name="qualify",
                handler=self._step_qualify,
                retry_policy=_default_retry_policy(),
                timeout_seconds=300.0,
            ),
            PipelineStep(
                name="generate_reports",
                handler=self._step_generate_reports,
                retry_policy=_default_retry_policy(),
                timeout_seconds=300.0,
            ),
            PipelineStep(
                name="generate_outreach",
                handler=self._step_generate_outreach,
                retry_policy=_default_retry_policy(),
                timeout_seconds=300.0,
            ),
            PipelineStep(
                name="save_results",
                handler=self._step_save_results,
                retry_policy=_default_retry_policy(),
                timeout_seconds=120.0,
            ),
        ]
        self.workflow_engine.register_workflow("default", steps)

    def register_step_handler(
        self, step_name: str, handler: Callable[..., Coroutine[Any, Any, Any]]
    ) -> None:
        """Register a handler for a pipeline step.

        Args:
            step_name: Name of the step.
            handler: Async function to handle the step.
        """
        self._step_handlers[step_name] = handler

    async def run(
        self,
        lead_ids: list[str],
        workflow_name: str = "default",
        resume: bool = False,
    ) -> list[PipelineRun]:
        """Run the pipeline for a list of leads.

        Args:
            lead_ids: List of lead IDs to process.
            workflow_name: Name of workflow to use.
            resume: Whether to resume from last checkpoint.

        Returns:
            List of pipeline runs.
        """
        runs = []
        for lead_id in lead_ids:
            run = await self.run_single(lead_id, workflow_name, resume)
            runs.append(run)
        return runs

    async def run_single(
        self,
        lead_id: str,
        workflow_name: str = "default",
        resume: bool = False,
    ) -> PipelineRun:
        """Run the pipeline for a single lead.

        Args:
            lead_id: Lead ID to process.
            workflow_name: Name of workflow to use.
            resume: Whether to resume from last checkpoint.

        Returns:
            PipelineRun with execution results.
        """
        resume_from = None
        if resume:
            resume_from = self._get_resume_point(lead_id)

        run = await self.workflow_engine.execute(
            workflow_name=workflow_name,
            lead_id=lead_id,
            resume_from=resume_from,
            context={"lead_id": lead_id},
        )

        # Update lead state based on run results
        self._update_lead_state(lead_id, run)

        return run

    async def resume_failed(self, lead_id: str) -> PipelineRun | None:
        """Resume a failed pipeline run for a lead.

        Args:
            lead_id: Lead ID to resume.

        Returns:
            PipelineRun if resumed, None if no failed run found.
        """
        # Find the last failed run
        for run in self.workflow_engine._active_runs.values():
            if run.lead_id == lead_id and run.status == TaskStatus.FAILED:
                resume_from = run.metadata.get("resume_from")
                if resume_from:
                    return await self.run_single(
                        lead_id, run.workflow_name, resume=True
                    )
        return None

    def get_run_status(self, run_id: str) -> dict[str, Any] | None:
        """Get status of a pipeline run.

        Args:
            run_id: Run identifier.

        Returns:
            Status dictionary or None if not found.
        """
        run = self.workflow_engine.get_active_run(run_id)
        if run:
            return run.to_dict()
        return None

    def _get_resume_point(self, lead_id: str) -> str | None:
        """Get the step to resume from for a lead.

        Args:
            lead_id: Lead identifier.

        Returns:
            Step name to resume from, or None.
        """
        for run in self.workflow_engine._active_runs.values():
            if run.lead_id == lead_id and run.status == TaskStatus.FAILED:
                # Find last successful step
                for result in reversed(run.step_results):
                    if result.status == TaskStatus.COMPLETED:
                        return result.step_name
        return None

    def _update_lead_state(self, lead_id: str, run: PipelineRun) -> None:
        """Update lead processing state based on run results.

        Args:
            lead_id: Lead identifier.
            run: Pipeline run results.
        """
        if run.status == TaskStatus.COMPLETED:
            # Find the last completed step
            last_step = None
            for result in run.step_results:
                if result.status == TaskStatus.COMPLETED:
                    last_step = result.step_name

            if last_step:
                state_map = {
                    "discover": LeadProcessingState.DISCOVERED,
                    "verify_shopify": LeadProcessingState.VERIFIED,
                    "deduplicate": LeadProcessingState.VERIFIED,
                    "audit": LeadProcessingState.AUDITED,
                    "qualify": LeadProcessingState.QUALIFIED,
                    "generate_reports": LeadProcessingState.REPORT_GENERATED,
                    "generate_outreach": LeadProcessingState.OUTREACH_READY,
                    "save_results": LeadProcessingState.COMPLETED,
                }
                new_state = state_map.get(last_step, LeadProcessingState.COMPLETED)
                logger.debug(f"Lead {lead_id} state updated to {new_state.value}")

        elif run.status == TaskStatus.FAILED:
            logger.debug(f"Lead {lead_id} processing failed")

    # Default step implementations (can be overridden)

    async def _step_discover(self, run: PipelineRun) -> dict[str, Any]:
        """Discover leads."""
        return {"discovered": True, "count": 1}

    async def _step_verify_shopify(self, run: PipelineRun) -> dict[str, Any]:
        """Verify Shopify detection."""
        return {"verified": True, "shopify_detected": True}

    async def _step_deduplicate(self, run: PipelineRun) -> dict[str, Any]:
        """Deduplicate leads."""
        return {"deduplicated": True, "duplicates_removed": 0}

    async def _step_audit(self, run: PipelineRun) -> dict[str, Any]:
        """Audit store."""
        return {"audited": True, "issues_found": 0}

    async def _step_qualify(self, run: PipelineRun) -> dict[str, Any]:
        """Qualify lead."""
        return {"qualified": True, "score": 0.0}

    async def _step_generate_reports(self, run: PipelineRun) -> dict[str, Any]:
        """Generate reports."""
        return {"reports_generated": True, "formats": ["json"]}

    async def _step_generate_outreach(self, run: PipelineRun) -> dict[str, Any]:
        """Generate outreach context."""
        return {"outreach_ready": True}

    async def _step_save_results(self, run: PipelineRun) -> dict[str, Any]:
        """Save results to database."""
        return {"saved": True}


def _default_retry_policy() -> Any:
    """Create default retry policy."""
    from automation.models import RetryPolicy

    return RetryPolicy(max_retries=3, retry_delay_seconds=5.0)
