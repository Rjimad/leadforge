"""Tests for retry manager."""

from __future__ import annotations

import asyncio
import pytest
from unittest.mock import AsyncMock, MagicMock

from automation.models import RetryPolicy
from automation.retry_manager import RetryManager


class TestRetryManager:
    """Tests for RetryManager."""

    @pytest.fixture
    def retry_manager(self) -> RetryManager:
        """Create retry manager instance."""
        return RetryManager()

    @pytest.fixture
    def custom_policy(self) -> RetryPolicy:
        """Create custom retry policy."""
        return RetryPolicy(max_retries=2, retry_delay_seconds=0.1)

    def test_initialization(self, retry_manager: RetryManager) -> None:
        """Test retry manager initialization."""
        assert retry_manager is not None
        assert retry_manager.default_policy is not None

    def test_get_retry_count_initial(self, retry_manager: RetryManager) -> None:
        """Test initial retry count."""
        assert retry_manager.get_retry_count("task-001") == 0

    def test_increment_retry(self, retry_manager: RetryManager) -> None:
        """Test incrementing retry count."""
        assert retry_manager.increment_retry("task-001") == 1
        assert retry_manager.increment_retry("task-001") == 2
        assert retry_manager.get_retry_count("task-001") == 2

    def test_reset_retry(self, retry_manager: RetryManager) -> None:
        """Test resetting retry count."""
        retry_manager.increment_retry("task-001")
        retry_manager.reset_retry("task-001")
        assert retry_manager.get_retry_count("task-001") == 0

    def test_should_retry_within_limit(self, retry_manager: RetryManager) -> None:
        """Test should retry when within limit."""
        retry_manager.increment_retry("task-001")
        assert retry_manager.should_retry("task-001", Exception("test"))

    def test_should_retry_exceeds_limit(self, retry_manager: RetryManager) -> None:
        """Test should not retry when limit exceeded."""
        for _ in range(4):
            retry_manager.increment_retry("task-001")
        assert not retry_manager.should_retry("task-001", Exception("test"))

    def test_should_retry_wrong_exception(self, retry_manager: RetryManager) -> None:
        """Test should not retry for wrong exception type."""
        policy = RetryPolicy(retry_on_exceptions=(ValueError,))
        retry_manager.default_policy = policy
        assert not retry_manager.should_retry("task-001", TypeError("test"))

    def test_execute_with_retry_success(self, retry_manager: RetryManager) -> None:
        """Test successful execution without retries."""
        async def success_func():
            return "success"

        result = asyncio.run(retry_manager.execute_with_retry("task-001", success_func))
        assert result == "success"

    def test_execute_with_retry_eventual_success(
        self, retry_manager: RetryManager, custom_policy: RetryPolicy
    ) -> None:
        """Test execution that succeeds after retries."""
        call_count = 0

        async def flaky_func():
            nonlocal call_count
            call_count += 1
            if call_count < 3:
                raise ConnectionError("Connection failed")
            return "success"

        result = asyncio.run(
            retry_manager.execute_with_retry("task-001", flaky_func, policy=custom_policy)
        )
        assert result == "success"
        assert call_count == 3

    def test_execute_with_retry_all_fail(
        self, retry_manager: RetryManager, custom_policy: RetryPolicy
    ) -> None:
        """Test execution that fails all retries."""
        async def always_fail():
            raise ConnectionError("Always fails")

        with pytest.raises(ConnectionError):
            asyncio.run(
                retry_manager.execute_with_retry("task-001", always_fail, policy=custom_policy)
            )

    def test_clear_specific(self, retry_manager: RetryManager) -> None:
        """Test clearing specific task retry count."""
        retry_manager.increment_retry("task-001")
        retry_manager.increment_retry("task-001")
        retry_manager.increment_retry("task-002")
        retry_manager.clear("task-001")
        assert retry_manager.get_retry_count("task-001") == 0
        assert retry_manager.get_retry_count("task-002") == 1

    def test_clear_all(self, retry_manager: RetryManager) -> None:
        """Test clearing all retry counts."""
        retry_manager.increment_retry("task-001")
        retry_manager.increment_retry("task-002")
        retry_manager.clear()
        assert retry_manager.get_retry_count("task-001") == 0
        assert retry_manager.get_retry_count("task-002") == 0
