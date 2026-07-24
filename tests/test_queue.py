"""Tests for task queue."""

from __future__ import annotations

import asyncio
import pytest

from automation.models import PipelineRun, QueueTask, TaskStatus
from automation.queue import QueueConfig, TaskQueue


class TestTaskQueue:
    """Tests for TaskQueue."""

    @pytest.fixture
    def queue_config(self) -> QueueConfig:
        """Create queue configuration."""
        return QueueConfig(max_concurrency=2, rate_limit_per_minute=120)

    @pytest.fixture
    def task_queue(self, queue_config: QueueConfig) -> TaskQueue:
        """Create task queue instance."""
        return TaskQueue(queue_config)

    @pytest.fixture
    def sample_run(self) -> PipelineRun:
        """Create sample pipeline run."""
        return PipelineRun(
            run_id="run-001",
            workflow_name="default",
            lead_id="lead-001",
        )

    @pytest.fixture
    def sample_task(self, sample_run: PipelineRun) -> QueueTask:
        """Create sample queue task."""
        return QueueTask(task_id="task-001", pipeline_run=sample_run)

    def test_initialization(self, task_queue: TaskQueue) -> None:
        """Test queue initialization."""
        assert task_queue is not None
        assert task_queue.config.max_concurrency == 2

    def test_register_handler(self, task_queue: TaskQueue) -> None:
        """Test registering a task handler."""
        async def handler(run: PipelineRun) -> str:
            return "done"

        task_queue.register_handler("default", handler)
        assert "default" in task_queue._task_handlers

    @pytest.mark.asyncio
    async def test_enqueue(self, task_queue: TaskQueue, sample_task: QueueTask) -> None:
        """Test enqueuing a task."""
        task_id = await task_queue.enqueue(sample_task)
        assert task_id == "task-001"
        assert sample_task.status == TaskStatus.QUEUED

    @pytest.mark.asyncio
    async def test_enqueue_batch(self, task_queue: TaskQueue, sample_run: PipelineRun) -> None:
        """Test enqueuing multiple tasks."""
        tasks = [
            QueueTask(task_id=f"task-{i}", pipeline_run=sample_run)
            for i in range(3)
        ]
        task_ids = await task_queue.enqueue_batch(tasks)
        assert len(task_ids) == 3
        assert all(t.status == TaskStatus.QUEUED for t in tasks)

    def test_get_status(self, task_queue: TaskQueue) -> None:
        """Test getting queue status."""
        status = task_queue.get_status()
        assert "state" in status
        assert "queued_tasks" in status
        assert "running_tasks" in status

    def test_get_task_result_not_found(self, task_queue: TaskQueue) -> None:
        """Test getting result for non-existent task."""
        assert task_queue.get_task_result("nonexistent") is None

    def test_get_task_error_not_found(self, task_queue: TaskQueue) -> None:
        """Test getting error for non-existent task."""
        assert task_queue.get_task_error("nonexistent") is None

    @pytest.mark.asyncio
    async def test_cancel_queued_task(self, task_queue: TaskQueue, sample_task: QueueTask) -> None:
        """Test cancelling a queued task."""
        await task_queue.enqueue(sample_task)
        result = await task_queue.cancel("task-001")
        assert result is True
        assert sample_task.status == TaskStatus.CANCELLED

    @pytest.mark.asyncio
    async def test_cancel_nonexistent_task(self, task_queue: TaskQueue) -> None:
        """Test cancelling non-existent task."""
        result = await task_queue.cancel("nonexistent")
        assert result is False

    @pytest.mark.asyncio
    async def test_start_stop(self, task_queue: TaskQueue) -> None:
        """Test starting and stopping queue."""
        start_task = asyncio.create_task(task_queue.start())
        await asyncio.sleep(0.05)
        assert task_queue._state.value == "running"
        await task_queue.stop()
        await start_task
        assert task_queue._state.value == "stopped"

    @pytest.mark.asyncio
    async def test_pause_resume(self, task_queue: TaskQueue) -> None:
        """Test pausing and resuming queue."""
        start_task = asyncio.create_task(task_queue.start())
        await asyncio.sleep(0.05)
        await task_queue.pause()
        assert task_queue._state.value == "paused"
        await task_queue.resume()
        assert task_queue._state.value == "running"
        await task_queue.stop()
        await start_task
        assert task_queue._state.value == "stopped"
