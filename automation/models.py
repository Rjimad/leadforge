"""Data models for the automation module."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Optional


class LeadProcessingState(str, Enum):
    """Lead processing states for the automation pipeline."""

    DISCOVERED = "discovered"
    VERIFIED = "verified"
    AUDITED = "audited"
    QUALIFIED = "qualified"
    REPORT_GENERATED = "report_generated"
    OUTREACH_READY = "outreach_ready"
    COMPLETED = "completed"
    FAILED = "failed"


class JobStatus(str, Enum):
    """Job execution status."""

    PENDING = "pending"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class TaskStatus(str, Enum):
    """Task execution status."""

    PENDING = "pending"
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    RETRYING = "retrying"
    CANCELLED = "cancelled"


@dataclass
class RetryPolicy:
    """Retry policy for failed tasks."""

    max_retries: int = 3
    retry_delay_seconds: float = 5.0
    backoff_multiplier: float = 2.0
    retry_on_exceptions: tuple[type[Exception], ...] = (Exception,)

    def get_delay(self, attempt: int) -> float:
        """Calculate delay for a given retry attempt.

        Args:
            attempt: Current retry attempt (0-based).

        Returns:
            Delay in seconds.
        """
        return self.retry_delay_seconds * (self.backoff_multiplier ** attempt)


@dataclass
class PipelineStep:
    """Definition of a pipeline step."""

    name: str
    handler: Callable[..., Any]
    retry_policy: RetryPolicy = field(default_factory=RetryPolicy)
    timeout_seconds: float = 300.0
    required: bool = True
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class StepResult:
    """Result of executing a pipeline step."""

    step_name: str
    status: TaskStatus
    started_at: datetime
    completed_at: Optional[datetime] = None
    output: Any = None
    error: Optional[str] = None
    retries_used: int = 0
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def duration_seconds(self) -> float:
        """Calculate step duration in seconds."""
        if self.completed_at is None:
            return 0.0
        return (self.completed_at - self.started_at).total_seconds()

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return {
            "step_name": self.step_name,
            "status": self.status.value,
            "started_at": self.started_at.isoformat(),
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "output": str(self.output) if self.output is not None else None,
            "error": self.error,
            "retries_used": self.retries_used,
            "duration_seconds": self.duration_seconds,
            "metadata": self.metadata,
        }


@dataclass
class PipelineRun:
    """Represents a single pipeline execution run."""

    run_id: str
    workflow_name: str
    lead_id: Optional[str] = None
    status: JobStatus = JobStatus.PENDING
    current_step: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    step_results: list[StepResult] = field(default_factory=list)
    error: Optional[str] = None
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def duration_seconds(self) -> float:
        """Calculate total run duration in seconds."""
        if self.started_at is None or self.completed_at is None:
            return 0.0
        return (self.completed_at - self.started_at).total_seconds()

    def get_step_result(self, step_name: str) -> Optional[StepResult]:
        """Get result for a specific step.

        Args:
            step_name: Name of the step.

        Returns:
            StepResult if found, None otherwise.
        """
        for result in self.step_results:
            if result.step_name == step_name:
                return result
        return None

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return {
            "run_id": self.run_id,
            "workflow_name": self.workflow_name,
            "lead_id": self.lead_id,
            "status": self.status.value,
            "current_step": self.current_step,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "step_results": [r.to_dict() for r in self.step_results],
            "error": self.error,
            "duration_seconds": self.duration_seconds,
            "metadata": self.metadata,
        }


@dataclass
class QueueTask:
    """Task in the processing queue."""

    task_id: str
    pipeline_run: PipelineRun
    priority: int = 0
    created_at: datetime = field(default_factory=datetime.now)
    scheduled_at: Optional[datetime] = None
    status: TaskStatus = TaskStatus.PENDING
    assigned_worker: Optional[str] = None
    error: Optional[str] = None

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return {
            "task_id": self.task_id,
            "pipeline_run_id": self.pipeline_run.run_id,
            "priority": self.priority,
            "created_at": self.created_at.isoformat(),
            "scheduled_at": self.scheduled_at.isoformat() if self.scheduled_at else None,
            "status": self.status.value,
            "assigned_worker": self.assigned_worker,
            "error": self.error,
        }


@dataclass
class ScheduledJob:
    """Scheduled job configuration."""

    job_id: str
    name: str
    workflow_name: str
    schedule: str  # Cron expression or interval
    enabled: bool = True
    last_run: Optional[datetime] = None
    next_run: Optional[datetime] = None
    run_count: int = 0
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return {
            "job_id": self.job_id,
            "name": self.name,
            "workflow_name": self.workflow_name,
            "schedule": self.schedule,
            "enabled": self.enabled,
            "last_run": self.last_run.isoformat() if self.last_run else None,
            "next_run": self.next_run.isoformat() if self.next_run else None,
            "run_count": self.run_count,
            "metadata": self.metadata,
        }
