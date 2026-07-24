"""Retry manager for handling failed tasks in LeadForge AI.

Provides configurable retry logic with exponential backoff.
"""

from __future__ import annotations

import asyncio
import logging
import time
from typing import Any, Callable, TypeVar

from automation.models import RetryPolicy

logger = logging.getLogger(__name__)

T = TypeVar("T")


class RetryManager:
    """Manages retry logic for failed tasks."""

    def __init__(self, default_policy: RetryPolicy | None = None) -> None:
        """Initialize retry manager.

        Args:
            default_policy: Default retry policy to use.
        """
        self.default_policy = default_policy or RetryPolicy()
        self._retry_counts: dict[str, int] = {}

    def get_retry_count(self, task_id: str) -> int:
        """Get current retry count for a task.

        Args:
            task_id: Task identifier.

        Returns:
            Current retry count.
        """
        return self._retry_counts.get(task_id, 0)

    def increment_retry(self, task_id: str) -> int:
        """Increment retry count for a task.

        Args:
            task_id: Task identifier.

        Returns:
            New retry count.
        """
        count = self._retry_counts.get(task_id, 0) + 1
        self._retry_counts[task_id] = count
        return count

    def reset_retry(self, task_id: str) -> None:
        """Reset retry count for a task.

        Args:
            task_id: Task identifier.
        """
        self._retry_counts.pop(task_id, None)

    def should_retry(
        self,
        task_id: str,
        error: Exception,
        policy: RetryPolicy | None = None,
    ) -> bool:
        """Check if a task should be retried.

        Args:
            task_id: Task identifier.
            error: Exception that caused the failure.
            policy: Retry policy to use.

        Returns:
            True if task should be retried, False otherwise.
        """
        policy = policy or self.default_policy
        retry_count = self.get_retry_count(task_id)

        if retry_count > policy.max_retries:
            logger.warning(
                f"Task {task_id} exceeded max retries ({policy.max_retries})"
            )
            return False

        if not isinstance(error, policy.retry_on_exceptions):
            logger.debug(
                f"Task {task_id} error type {type(error).__name__} not in retry exceptions"
            )
            return False

        return True

    async def execute_with_retry(
        self,
        task_id: str,
        func: Callable[..., Any],
        *args: Any,
        policy: RetryPolicy | None = None,
        **kwargs: Any,
    ) -> Any:
        """Execute a function with retry logic.

        Args:
            task_id: Task identifier.
            func: Function to execute.
            policy: Retry policy to use.
            *args: Positional arguments for func.
            **kwargs: Keyword arguments for func.

        Returns:
            Result of the function.

        Raises:
            Last exception if all retries fail.
        """
        policy = policy or self.default_policy
        last_error: Exception | None = None

        for attempt in range(policy.max_retries + 1):
            try:
                if asyncio.iscoroutinefunction(func):
                    return await func(*args, **kwargs)
                return func(*args, **kwargs)
            except Exception as e:
                last_error = e
                retry_count = self.increment_retry(task_id)

                if not self.should_retry(task_id, e, policy):
                    raise

                delay = policy.get_delay(attempt)
                logger.warning(
                    f"Task {task_id} failed (attempt {attempt + 1}/{policy.max_retries}): {e}. "
                    f"Retrying in {delay:.1f}s"
                )
                await asyncio.sleep(delay)

        # All retries exhausted
        self.reset_retry(task_id)
        if last_error:
            raise last_error
        raise RuntimeError(f"Task {task_id} failed after {policy.max_retries} retries")

    def clear(self, task_id: str | None = None) -> None:
        """Clear retry counts.

        Args:
            task_id: Specific task to clear, or None to clear all.
        """
        if task_id is None:
            self._retry_counts.clear()
        else:
            self._retry_counts.pop(task_id, None)
