"""Tests for metrics tracking."""

from __future__ import annotations

import pytest
from datetime import datetime

from automation.metrics import MetricPoint, MetricsCollector, PipelineMetrics


class TestMetricPoint:
    """Tests for MetricPoint dataclass."""

    def test_create_metric_point(self) -> None:
        """Test creating a metric point."""
        point = MetricPoint(name="test_metric", value=42.0)
        assert point.name == "test_metric"
        assert point.value == 42.0
        assert point.tags == {}

    def test_metric_point_with_tags(self) -> None:
        """Test creating metric point with tags."""
        point = MetricPoint(
            name="test_metric",
            value=42.0,
            tags={"env": "test", "service": "pipeline"},
        )
        assert point.tags["env"] == "test"

    def test_metric_point_to_dict(self) -> None:
        """Test converting metric point to dict."""
        point = MetricPoint(name="test", value=10.0)
        d = point.to_dict()
        assert d["name"] == "test"
        assert d["value"] == 10.0
        assert "timestamp" in d


class TestPipelineMetrics:
    """Tests for PipelineMetrics dataclass."""

    def test_default_metrics(self) -> None:
        """Test default metrics values."""
        metrics = PipelineMetrics()
        assert metrics.leads_processed == 0
        assert metrics.leads_succeeded == 0
        assert metrics.leads_failed == 0

    def test_success_rate(self) -> None:
        """Test success rate calculation."""
        metrics = PipelineMetrics(leads_processed=10, leads_succeeded=8)
        assert metrics.success_rate == 80.0

    def test_success_rate_zero(self) -> None:
        """Test success rate with no processed leads."""
        metrics = PipelineMetrics()
        assert metrics.success_rate == 0.0

    def test_failure_rate(self) -> None:
        """Test failure rate calculation."""
        metrics = PipelineMetrics(leads_processed=10, leads_failed=2)
        assert metrics.failure_rate == 20.0

    def test_average_processing_time(self) -> None:
        """Test average processing time calculation."""
        metrics = PipelineMetrics(leads_processed=5, total_processing_time=50.0)
        assert metrics.average_processing_time == 10.0

    def test_cache_hit_rate(self) -> None:
        """Test cache hit rate calculation."""
        metrics = PipelineMetrics(cache_hits=80, cache_misses=20)
        assert metrics.cache_hit_rate == 80.0

    def test_cache_hit_rate_zero(self) -> None:
        """Test cache hit rate with no accesses."""
        metrics = PipelineMetrics()
        assert metrics.cache_hit_rate == 0.0

    def test_api_error_rate(self) -> None:
        """Test API error rate calculation."""
        metrics = PipelineMetrics(api_calls=100, api_errors=5)
        assert metrics.api_error_rate == 5.0

    def test_api_error_rate_zero_calls(self) -> None:
        """Test API error rate with no calls."""
        metrics = PipelineMetrics()
        assert metrics.api_error_rate == 0.0

    def test_metrics_to_dict(self) -> None:
        """Test converting metrics to dict."""
        metrics = PipelineMetrics(
            leads_processed=10,
            leads_succeeded=8,
            leads_failed=2,
        )
        d = metrics.to_dict()
        assert d["leads_processed"] == 10
        assert d["success_rate"] == 80.0
        assert d["failure_rate"] == 20.0


class TestMetricsCollector:
    """Tests for MetricsCollector."""

    @pytest.fixture
    def collector(self) -> MetricsCollector:
        """Create metrics collector instance."""
        return MetricsCollector()

    def test_initialization(self, collector: MetricsCollector) -> None:
        """Test collector initialization."""
        assert collector is not None
        assert collector.max_history == 1000

    def test_record_metric(self, collector: MetricsCollector) -> None:
        """Test recording a metric."""
        collector.record_metric("test_metric", 42.0)
        assert len(collector._metrics) == 1
        assert collector._metrics[0].name == "test_metric"
        assert collector._metrics[0].value == 42.0

    def test_record_metric_with_tags(self, collector: MetricsCollector) -> None:
        """Test recording metric with tags."""
        collector.record_metric("test", 10.0, tags={"env": "test"})
        assert collector._metrics[0].tags["env"] == "test"

    def test_record_api_call_success(self, collector: MetricsCollector) -> None:
        """Test recording successful API call."""
        collector.record_api_call(success=True)
        assert collector._pipeline_metrics.api_calls == 1
        assert collector._pipeline_metrics.api_errors == 0

    def test_record_api_call_failure(self, collector: MetricsCollector) -> None:
        """Test recording failed API call."""
        collector.record_api_call(success=False)
        assert collector._pipeline_metrics.api_calls == 1
        assert collector._pipeline_metrics.api_errors == 1

    def test_record_cache_access_hit(self, collector: MetricsCollector) -> None:
        """Test recording cache hit."""
        collector.record_cache_access(hit=True)
        assert collector._pipeline_metrics.cache_hits == 1
        assert collector._pipeline_metrics.cache_misses == 0

    def test_record_cache_access_miss(self, collector: MetricsCollector) -> None:
        """Test recording cache miss."""
        collector.record_cache_access(hit=False)
        assert collector._pipeline_metrics.cache_hits == 0
        assert collector._pipeline_metrics.cache_misses == 1

    def test_start_end_lead_processing(self, collector: MetricsCollector) -> None:
        """Test timing lead processing."""
        collector.start_lead_processing("lead-001")
        import time
        time.sleep(0.01)
        collector.end_lead_processing("lead-001", success=True)

        assert collector._pipeline_metrics.leads_processed == 1
        assert collector._pipeline_metrics.leads_succeeded == 1
        assert collector._pipeline_metrics.leads_failed == 0

    def test_start_end_lead_processing_failure(self, collector: MetricsCollector) -> None:
        """Test timing failed lead processing."""
        collector.start_lead_processing("lead-001")
        collector.end_lead_processing("lead-001", success=False)

        assert collector._pipeline_metrics.leads_processed == 1
        assert collector._pipeline_metrics.leads_failed == 1

    def test_update_queue_size(self, collector: MetricsCollector) -> None:
        """Test updating queue size."""
        collector.update_queue_size(10)
        assert collector._pipeline_metrics.queue_size == 10

    def test_update_active_workers(self, collector: MetricsCollector) -> None:
        """Test updating active workers."""
        collector.update_active_workers(5)
        assert collector._pipeline_metrics.active_workers == 5

    def test_get_metrics(self, collector: MetricsCollector) -> None:
        """Test getting metrics snapshot."""
        collector.record_api_call(success=True)
        metrics = collector.get_metrics()
        assert metrics.api_calls == 1

    def test_get_metric_history(self, collector: MetricsCollector) -> None:
        """Test getting metric history."""
        collector.record_metric("test", 1.0)
        collector.record_metric("test", 2.0)
        collector.record_metric("other", 3.0)

        history = collector.get_metric_history("test")
        assert len(history) == 2
        assert history[0].value == 1.0
        assert history[1].value == 2.0

    def test_get_metric_history_with_limit(self, collector: MetricsCollector) -> None:
        """Test getting metric history with limit."""
        for i in range(10):
            collector.record_metric("test", float(i))

        history = collector.get_metric_history("test", limit=3)
        assert len(history) == 3

    def test_get_summary(self, collector: MetricsCollector) -> None:
        """Test getting metrics summary."""
        collector.record_metric("test", 1.0)
        summary = collector.get_summary()
        assert "pipeline" in summary
        assert "recent_metrics" in summary

    def test_reset(self, collector: MetricsCollector) -> None:
        """Test resetting metrics."""
        collector.record_metric("test", 1.0)
        collector.record_api_call(success=True)
        collector.reset()

        assert len(collector._metrics) == 0
        assert collector._pipeline_metrics.api_calls == 0
