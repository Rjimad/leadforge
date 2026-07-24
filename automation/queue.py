"""Task queue for LeadForge AI automation.

Provides a configurable task queue with concurrency control,
rate limiting, and task lifecycle management.
"""

from __future__ import annotations

import asyncio
import logging
import time
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Coroutine, Optional

from automation.models import QueueTask, TaskStatus

logger = logging.getLogger(__name__)


class QueueState(str, Enum):
    """Queue operational states."""

    RUNNING = "running"
    PAUSED = "paused"
    STOPPING = "stopping"
    STOPPED = "stopped"


@dataclass
class QueueConfig:
    """Configuration for the task queue."""

    max_concurrency: int = 5
    rate_limit_per_minute: int = 60
    rate_limit_burst: int = 10
    task_timeout_seconds: float = 300.0
    retry_policy: Any = None  # RetryPolicy instance


class TaskQueue:
    """Async task queue with concurrency and rate limiting."""

    def __init__(self, config: QueueConfig | None = None) -> None:
        """Initialize task queue.

        Args:
            config: Queue configuration.
        """
        self.config = config or QueueConfig()
        self._tasks: deque[QueueTask] = deque()
        self._running_tasks: dict[str, asyncio.Task[Any]] = {}
        self._state = QueueState.STOPPED
        self._rate_limiter = _RateLimiter(
            self.config.rate_limit_per_minute,
            self.config.rate_limit_burst,
        )
        self._semaphore = asyncio.Semaphore(self.config.max_concurrency)
        self._task_handlers: dict[str, Callable[..., Coroutine[Any, Any, Any]]] = {}
        self._results: dict[str, Any] = {}
        self._errors: dict[str, Exception] = {}

    def register_handler(
        self, task_type: str, handler: Callable[..., Coroutine[Any, Any, Any]]
    ) -> None:
        """Register a task handler.

        Args:
            task_type: Type of task this handler processes.
            handler: Async function to handle the task.
        """
        self._task_handlers[task_type] = handler

    async def enqueue(self, task: QueueTask) -> str:
        """Add a task to the queue.

        Args:
            task: Task to enqueue.

        Returns:
            Task ID.
        """
        task.status = TaskStatus.QUEUED
        self._tasks.append(task)
        logger.debug(f"Enqueued task {task.task_id}")
        return task.task_id

    async def enqueue_batch(self, tasks: list[QueueTask]) -> list[str]:
        """Add multiple tasks to the queue.

        Args:
            tasks: List of tasks to enqueue.

        Returns:
            List of task IDs.
        """
        return [await self.enqueue(task) for task in tasks]

    async def start(self) -> None:
        """Start processing tasks from the queue."""
        if self._state == QueueState.RUNNING:
            logger.warning("Queue is already running")
            return

        self._state = QueueState.RUNNING
        logger.info(f"Task queue started with max concurrency {self.config.max_concurrency}")

        while self._state == QueueState.RUNNING:
            if not self._tasks:
                await asyncio.sleep(0.1)
                continue

            task = self._tasks.popleft()
            await self._process_task(task)

    async def pause(self) -> None:
        """Pause the queue (finish current tasks, don't start new ones)."""
        if self._state == QueueState.RUNNING:
            self._state = QueueState.PAUSED
            logger.info("Task queue paused")

    async def resume(self) -> None:
        """Resume a paused queue."""
        if self._state == QueueState.PAUSED:
            self._state = QueueState.RUNNING
            logger.info("Task queue resumed")

    async def cancel(self, task_id: str) -> bool:
        """Cancel a specific task.

        Args:
            task_id: ID of task to cancel.

        Returns:
            True if task was cancelled, False if not found.
        """
        # Check if task is in queue
        for i, task in enumerate(self._tasks):
            if task.task_id == task_id:
                task.status = TaskStatus.CANCELLED
                self._tasks.remove(task)
                logger.info(f"Cancelled queued task {task_id}")
                return True

        # Check if task is running
        if task_id in self._running_tasks:
            running_task = self._running_tasks[task_id]
            running_task.cancel()
            del self._running_tasks[task_id]
            logger.info(f"Cancelled running task {task_id}")
            return True

        return False

    async def stop(self) -> None:
        """Stop the queue and cancel all running tasks."""
        self._state = QueueState.STOPPING
        logger.info("Stopping task queue...")

        # Cancel all running tasks
        for task_id, task in list(self._running_tasks.items()):
            task.cancel()
        self._running_tasks.clear()

        self._state = QueueState.STOPPED
        logger.info("Task queue stopped")

    def get_status(self) -> dict[str, Any]:
        """Get current queue status.

        Returns:
            Queue status dictionary.
        """
        return {
            "state": self._state.value,
            "queued_tasks": len(self._tasks),
            "running_tasks": len(self._running_tasks),
            "max_concurrency": self.config.max_concurrency,
            "rate_limit_per_minute": self.config.rate_limit_per_minute,
        }

    def get_task_result(self, task_id: str) -> Any | None:
        """Get result of a completed task.

        Args:
            task_id: Task identifier.

        Returns:
            Task result or None if not found.
        """
        return self._results.get(task_id)

    def get_task_error(self, task_id: str) -> Exception | None:
        """Get error from a failed task.

        Args:
            task_id: Task identifier.

        Returns:
            Task error or None if not found.
        """
        return self._errors.get(task_id)

    async def _process_task(self, task: QueueTask) -> None:
        """Process a single task.

        Args:
            task: Task to process.
        """
        async with self._semaphore:
            await self._rate_limiter.acquire()

            task.status = TaskStatus.RUNNING
            task.assigned_worker = f"worker-{id(self)}"

            logger.debug(f"Processing task {task.task_id}")

            try:
                handler = self._task_handlers.get(task.pipeline_run.workflow_name)
                if not handler:
                    raise ValueError(f"No handler for workflow {task.pipeline_run.workflow_name}")

                result = await asyncio.wait_for(
                    handler(task.pipeline_run),
                    timeout=self.config.task_timeout_seconds,
                )

                task.status = TaskStatus.COMPLETED
                self._results[task.task_id] = result
                logger.debug(f"Task {task.task_id} completed")

            except asyncio.TimeoutError:
                task.status = TaskStatus.FAILED
                task.error = "Task timed out"
                self._errors[task.task_id] = TimeoutError("Task timed out")
                logger.error(f"Task {task.task_id} timed out")

            except Exception as e:
                task.status = TaskStatus.FAILED
                task.error = str(e)
                self._errors[task.task_id] = e
                logger.error(f"Task {task.task_id} failed: {e}")


class _RateLimiter:
    """Simple token bucket rate limiter."""

    def __init__(self, rate_per_minute: int, burst: int) -> None:
        """Initialize rate limiter.

        Args:
            rate_per_minute: Maximum requests per minute.
            burst: Maximum burst size.
        """
        self.rate_per_minute = rate_per_minute
        self.burst = burst
        self._tokens = burst
        self._last_update = time.time()
        self._lock = asyncio.Lock()

    async def acquire(self) -> None:
        """Acquire a token (wait if necessary)."""
        async with self._lock:
            now = time.time()
            elapsed = now - self._last_update
            tokens_to_add = elapsed * (self.rate_per_minute / 60.0)
            self._tokens = min(self.burst, self._tokens + tokens_to_add)
            self._last_update = now

            if self._tokens < 1:
                wait_time = (1.0 - self._tokens) / (self.rate_per_minute / 60.0)
                await asyncio.sleep(wait_time)
                self._tokens = 0
            else:
                self._tokens -= 1
