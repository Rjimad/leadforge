"""Tests for models module."""

from __future__ import annotations

import pytest

from analyzers.base import Issue, Severity
from scoring.engine import ScoringEngine
from scoring.models import ScoredIssue


def test_issue_creation() -> None:
    """Test issue creation."""
    issue = Issue(
        category="seo",
        title="Missing title",
        description="Page is missing a title tag",
        severity=Severity.HIGH,
        confidence=100.0,
        business_impact=80.0,
        recommendation="Add a title tag",
    )

    assert issue.category == "seo"
    assert issue.severity == Severity.HIGH
    assert issue.confidence == 100.0
    assert issue.business_impact == 80.0


def test_scoring_engine() -> None:
    """Test scoring engine."""
    engine = ScoringEngine()

    issue = Issue(
        category="seo",
        title="Missing title",
        description="Page is missing a title tag",
        severity=Severity.CRITICAL,
        confidence=100.0,
        business_impact=90.0,
    )

    scored = engine.calculate_opportunity_score(issue)

    assert scored.opportunity_score > 0
    assert scored.severity_score == 100
    assert scored.confidence == 100.0
    assert scored.business_impact == 90.0


def test_scoring_ranking() -> None:
    """Test issue ranking."""
    engine = ScoringEngine()

    issues = [
        Issue(category="seo", title="Issue 1", severity=Severity.LOW, confidence=50.0, business_impact=30.0),
        Issue(category="seo", title="Issue 2", severity=Severity.CRITICAL, confidence=100.0, business_impact=90.0),
        Issue(category="seo", title="Issue 3", severity=Severity.MEDIUM, confidence=75.0, business_impact=60.0),
    ]

    ranked = engine.rank_issues(issues)

    assert len(ranked) == 3
    assert ranked[0].issue.title == "Issue 2"  # Highest score first
    assert ranked[-1].issue.title == "Issue 1"  # Lowest score last


def test_scored_issue_comparison() -> None:
    """Test scored issue comparison."""
    issue1 = Issue(category="seo", title="Issue 1", severity=Severity.HIGH, confidence=80.0, business_impact=70.0)
    issue2 = Issue(category="seo", title="Issue 2", severity=Severity.CRITICAL, confidence=100.0, business_impact=90.0)

    engine = ScoringEngine()
    scored1 = engine.calculate_opportunity_score(issue1)
    scored2 = engine.calculate_opportunity_score(issue2)

    assert scored2 > scored1
