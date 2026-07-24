"""Rate limiting and retry logic for discovery providers."""

from __future__ import annotations

import asyncio
import logging
import time
from typing import Any

from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

logger = logging.getLogger(__name__)


class RateLimiter:
    """Token bucket rate limiter for API requests."""

    def __init__(self, requests_per_minute: int = 60) -> None:
        """Initialize rate limiter.

        Args:
            requests_per_minute: Maximum requests per minute.
        """
        self.requests_per_minute = requests_per_minute
        self.interval = 60.0 / requests_per_minute
        self.last_request_time: float = 0.0
        self._lock = asyncio.Lock()

    async def acquire(self) -> None:
        """Acquire a rate limit token.

        This method blocks until a request is allowed.
        """
        async with self._lock:
            now = time.time()
            time_since_last = now - self.last_request_time

            if time_since_last < self.interval:
                sleep_time = self.interval - time_since_last
                logger.debug(f"Rate limit: sleeping for {sleep_time:.2f}s")
                await asyncio.sleep(sleep_time)

            self.last_request_time = time.time()


def retry_on_failure(
    max_attempts: int = 3,
    min_wait: float = 1.0,
    max_wait: float = 10.0,
):
    """Decorator for retrying failed API requests.

    Args:
        max_attempts: Maximum number of retry attempts.
        min_wait: Minimum wait time between retries (seconds).
        max_wait: Maximum wait time between retries (seconds).

    Returns:
        Decorated function with retry logic.
    """
    return retry(
        retry=retry_if_exception_type((Exception,)),
        stop=stop_after_attempt(max_attempts),
        wait=wait_exponential(multiplier=1, min=min_wait, max=max_wait),
        reraise=True,
    )


class ProviderError(Exception):
    """Base exception for provider errors."""

    def __init__(self, message: str, provider: str, original_error: Exception | None = None) -> None:
        """Initialize provider error.

        Args:
            message: Error message.
            provider: Provider name that raised the error.
            original_error: Original exception that caused this error.
        """
        super().__init__(message)
        self.provider = provider
        self.original_error = original_error
        logger.error(f"Provider error in {provider}: {message}")


class RateLimitError(ProviderError):
    """Exception raised when rate limit is exceeded."""

    def __init__(self, provider: str, retry_after: float | None = None) -> None:
        """Initialize rate limit error.

        Args:
            provider: Provider name.
            retry_after: Seconds to wait before retrying.
        """
        message = f"Rate limit exceeded for provider: {provider}"
        if retry_after:
            message += f" (retry after {retry_after}s)"
        super().__init__(message, provider)
        self.retry_after = retry_after


class AuthenticationError(ProviderError):
    """Exception raised when authentication fails."""

    def __init__(self, provider: str, message: str = "Authentication failed") -> None:
        """Initialize authentication error.

        Args:
            provider: Provider name.
            message: Error message.
        """
        super().__init__(message, provider)


class ProviderTimeoutError(ProviderError):
    """Exception raised when a provider request times out."""

    def __init__(self, provider: str, timeout: float) -> None:
        """Initialize timeout error.

        Args:
            provider: Provider name.
            timeout: Timeout duration in seconds.
        """
        super().__init__(f"Request timed out after {timeout}s", provider)
