"""Automation module for LeadForge AI.

Provides autonomous pipeline execution, job scheduling,
task queuing, and metrics tracking.
"""

from __future__ import annotations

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
from automation.pipeline import Pipeline
from automation.scheduler import JobScheduler
from automation.state_machine import LeadStateMachine
from automation.workflow import WorkflowEngine

__all__ = [
    "LeadProcessingState",
    "JobStatus",
    "TaskStatus",
    "PipelineStep",
    "StepResult",
    "PipelineRun",
    "QueueTask",
    "ScheduledJob",
    "RetryPolicy",
    "WorkflowEngine",
    "Pipeline",
    "JobScheduler",
    "LeadStateMachine",
]
