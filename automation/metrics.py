"""Metrics tracking for LeadForge AI automation.

Tracks pipeline performance, API usage, and system health.
"""

from __future__ import annotations

import logging
import time
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

logger = logging.getLogger(__name__)


@dataclass
class MetricPoint:
    """Single metric measurement."""

    name: str
    value: float
    timestamp: datetime = field(default_factory=datetime.now)
    tags: dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return {
            "name": self.name,
            "value": self.value,
            "timestamp": self.timestamp.isoformat(),
            "tags": self.tags,
        }


@dataclass
class PipelineMetrics:
    """Aggregated pipeline metrics."""

    leads_processed: int = 0
    leads_succeeded: int = 0
    leads_failed: int = 0
    total_processing_time: float = 0.0
    api_calls: int = 0
    api_errors: int = 0
    cache_hits: int = 0
    cache_misses: int = 0
    queue_size: int = 0
    active_workers: int = 0

    @property
    def success_rate(self) -> float:
        """Calculate success rate as percentage."""
        if self.leads_processed == 0:
            return 0.0
        return (self.leads_succeeded / self.leads_processed) * 100.0

    @property
    def failure_rate(self) -> float:
        """Calculate failure rate as percentage."""
        if self.leads_processed == 0:
            return 0.0
        return (self.leads_failed / self.leads_processed) * 100.0

    @property
    def average_processing_time(self) -> float:
        """Calculate average processing time per lead."""
        if self.leads_processed == 0:
            return 0.0
        return self.total_processing_time / self.leads_processed

    @property
    def cache_hit_rate(self) -> float:
        """Calculate cache hit rate as percentage."""
        total = self.cache_hits + self.cache_misses
        if total == 0:
            return 0.0
        return (self.cache_hits / total) * 100.0

    @property
    def api_error_rate(self) -> float:
        """Calculate API error rate as percentage."""
        if self.api_calls == 0:
            return 0.0
        return (self.api_errors / self.api_calls) * 100.0

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return {
            "leads_processed": self.leads_processed,
            "leads_succeeded": self.leads_succeeded,
            "leads_failed": self.leads_failed,
            "success_rate": round(self.success_rate, 2),
            "failure_rate": round(self.failure_rate, 2),
            "average_processing_time": round(self.average_processing_time, 2),
            "api_calls": self.api_calls,
            "api_errors": self.api_errors,
            "api_error_rate": round(self.api_error_rate, 2),
            "cache_hits": self.cache_hits,
            "cache_misses": self.cache_misses,
            "cache_hit_rate": round(self.cache_hit_rate, 2),
            "queue_size": self.queue_size,
            "active_workers": self.active_workers,
        }


class MetricsCollector:
    """Collects and aggregates pipeline metrics."""

    def __init__(self, max_history: int = 1000) -> None:
        """Initialize metrics collector.

        Args:
            max_history: Maximum number of metric points to keep.
        """
        self.max_history = max_history
        self._metrics: deque[MetricPoint] = deque(maxlen=max_history)
        self._pipeline_metrics = PipelineMetrics()
        self._start_times: dict[str, float] = {}

    def record_metric(
        self,
        name: str,
        value: float,
        tags: dict[str, str] | None = None,
    ) -> None:
        """Record a metric point.

        Args:
            name: Metric name.
            value: Metric value.
            tags: Optional tags for the metric.
        """
        point = MetricPoint(name=name, value=value, tags=tags or {})
        self._metrics.append(point)
        logger.debug(f"Recorded metric: {name}={value}")

    def record_api_call(self, success: bool = True) -> None:
        """Record an API call.

        Args:
            success: Whether the call succeeded.
        """
        self._pipeline_metrics.api_calls += 1
        if not success:
            self._pipeline_metrics.api_errors += 1

    def record_cache_access(self, hit: bool) -> None:
        """Record a cache access.

        Args:
            hit: Whether the access was a cache hit.
        """
        if hit:
            self._pipeline_metrics.cache_hits += 1
        else:
            self._pipeline_metrics.cache_misses += 1

    def start_lead_processing(self, lead_id: str) -> None:
        """Start timing lead processing.

        Args:
            lead_id: Lead identifier.
        """
        self._start_times[lead_id] = time.time()

    def end_lead_processing(self, lead_id: str, success: bool = True) -> None:
        """End timing lead processing.

        Args:
            lead_id: Lead identifier.
            success: Whether processing succeeded.
        """
        start_time = self._start_times.pop(lead_id, None)
        if start_time:
            duration = time.time() - start_time
            self._pipeline_metrics.leads_processed += 1
            self._pipeline_metrics.total_processing_time += duration

            if success:
                self._pipeline_metrics.leads_succeeded += 1
            else:
                self._pipeline_metrics.leads_failed += 1

    def update_queue_size(self, size: int) -> None:
        """Update current queue size.

        Args:
            size: Current queue size.
        """
        self._pipeline_metrics.queue_size = size

    def update_active_workers(self, count: int) -> None:
        """Update number of active workers.

        Args:
            count: Number of active workers.
        """
        self._pipeline_metrics.active_workers = count

    def get_metrics(self) -> PipelineMetrics:
        """Get current pipeline metrics.

        Returns:
            Current metrics snapshot.
        """
        return self._pipeline_metrics

    def get_metric_history(
        self, metric_name: str, limit: int | None = None
    ) -> list[MetricPoint]:
        """Get history for a specific metric.

        Args:
            metric_name: Name of metric to retrieve.
            limit: Maximum number of points to return.

        Returns:
            List of metric points.
        """
        points = [m for m in self._metrics if m.name == metric_name]
        if limit:
            points = points[-limit:]
        return points

    def get_summary(self) -> dict[str, Any]:
        """Get metrics summary.

        Returns:
            Summary dictionary with pipeline metrics and recent metric points.
        """
        return {
            "pipeline": self._pipeline_metrics.to_dict(),
            "recent_metrics": [m.to_dict() for m in list(self._metrics)[-10:]],
        }

    def reset(self) -> None:
        """Reset all metrics."""
        self._metrics.clear()
        self._pipeline_metrics = PipelineMetrics()
        self._start_times.clear()
        logger.info("Metrics reset")
