"""Tests for scoring module."""

from __future__ import annotations

import pytest

from scoring.engine import ScoringEngine
from scoring.models import ScoredIssue
from analyzers.base import Issue, Severity


def test_scoring_engine_initialization() -> None:
    """Test scoring engine initialization."""
    engine = ScoringEngine()

    assert engine.severity_weight == 0.4
    assert engine.confidence_weight == 0.3
    assert engine.business_impact_weight == 0.3


def test_critical_issue_score() -> None:
    """Test scoring of critical issue."""
    engine = ScoringEngine()

    issue = Issue(
        category="technical",
        title="HTTPS not enabled",
        description="Site is not using HTTPS",
        severity=Severity.CRITICAL,
        confidence=100.0,
        business_impact=95.0,
    )

    scored = engine.calculate_opportunity_score(issue)

    # Critical (100) * 0.4 + 100 * 0.3 + 95 * 0.3 = 40 + 30 + 28.5 = 98.5
    assert scored.opportunity_score == pytest.approx(98.5, rel=0.01)
    assert scored.severity_score == 100


def test_info_issue_score() -> None:
    """Test scoring of info issue."""
    engine = ScoringEngine()

    issue = Issue(
        category="seo",
        title="Consider adding meta keywords",
        description="Meta keywords could be added",
        severity=Severity.INFO,
        confidence=30.0,
        business_impact=10.0,
    )

    scored = engine.calculate_opportunity_score(issue)

    # Info (10) * 0.4 + 30 * 0.3 + 10 * 0.3 = 4 + 9 + 3 = 16
    assert scored.opportunity_score == pytest.approx(16.0, rel=0.01)


def test_score_bounds() -> None:
    """Test that scores are bounded 0-100."""
    engine = ScoringEngine()

    # Test with values > 100
    issue = Issue(
        category="test",
        title="Test",
        severity=Severity.CRITICAL,
        confidence=150.0,  # > 100
        business_impact=150.0,  # > 100
    )

    scored = engine.calculate_opportunity_score(issue)

    assert 0 <= scored.opportunity_score <= 100
    assert 0 <= scored.confidence <= 100
    assert 0 <= scored.business_impact <= 100


def test_top_issues() -> None:
    """Test getting top issues."""
    engine = ScoringEngine()

    issues = [
        Issue(category="a", title="Low", severity=Severity.INFO, confidence=10.0, business_impact=10.0),
        Issue(category="b", title="High", severity=Severity.CRITICAL, confidence=100.0, business_impact=100.0),
        Issue(category="c", title="Medium", severity=Severity.MEDIUM, confidence=50.0, business_impact=50.0),
    ]

    top = engine.get_top_issues(issues, limit=2)

    assert len(top) == 2
    assert top[0].issue.title == "High"
    assert top[1].issue.title == "Medium"
