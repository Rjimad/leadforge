"""Retry utilities for LeadForge AI."""

from __future__ import annotations

import asyncio
import functools
from typing import Any, Callable, TypeVar

from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

T = TypeVar("T")


def retry_with_backoff(
    max_attempts: int = 3,
    min_wait: float = 1.0,
    max_wait: float = 10.0,
    exceptions: tuple[type[Exception], ...] = (Exception,),
) -> Callable[[Callable[..., T]], Callable[..., T]]:
    """Decorator for retrying with exponential backoff.

    Args:
        max_attempts: Maximum number of attempts.
        min_wait: Minimum wait time in seconds.
        max_wait: Maximum wait time in seconds.
        exceptions: Exception types to retry on.

    Returns:
        Decorated function.
    """
    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @retry(
            retry=retry_if_exception_type(exceptions),
            stop=stop_after_attempt(max_attempts),
            wait=wait_exponential(multiplier=1, min=min_wait, max=max_wait),
            reraise=True,
        )
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> T:
            return func(*args, **kwargs)

        return wrapper

    return decorator


async def retry_async(
    func: Callable[..., Any],
    *args: Any,
    max_attempts: int = 3,
    min_wait: float = 1.0,
    max_wait: float = 10.0,
    **kwargs: Any,
) -> Any:
    """Retry an async function with exponential backoff.

    Args:
        func: Async function to retry.
        *args: Positional arguments.
        max_attempts: Maximum number of attempts.
        min_wait: Minimum wait time in seconds.
        max_wait: Maximum wait time in seconds.
        **kwargs: Keyword arguments.

    Returns:
        Function result.

    Raises:
        Last exception if all attempts fail.
    """
    last_exception = None

    for attempt in range(max_attempts):
        try:
            return await func(*args, **kwargs)
        except Exception as e:
            last_exception = e
            if attempt < max_attempts - 1:
                wait_time = min(min_wait * (2 ** attempt), max_wait)
                await asyncio.sleep(wait_time)

    raise last_exception  # type: ignore
