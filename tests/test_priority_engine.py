"""Tests for priority engine."""

from __future__ import annotations

import pytest
from unittest.mock import MagicMock

from qualification.models import PriorityRank, PriorityAssessment
from qualification.priority_engine import PriorityEngine


class TestPriorityEngine:
    """Tests for PriorityEngine class."""

    def setup_method(self) -> None:
        """Set up test fixtures."""
        self.engine = PriorityEngine()

    def test_engine_initialization(self) -> None:
        """Test engine initialization."""
        engine = PriorityEngine()
        assert engine is not None
        assert len(engine.WEIGHTS) == 4
        assert len(engine.RANK_THRESHOLDS) == 4

    def test_calculate_priority_high_scores(self) -> None:
        """Test priority calculation with high scores."""
        priority = self.engine.calculate_priority(
            qualification_score=90.0,
            pain_level="critical",
            buying_signals=[MagicMock(), MagicMock()],
            contact_readiness=85.0,
            store_data={"overall_score": 30.0},
            issues=[
                {"severity": "critical", "category": "technical", "title": "HTTPS issue"},
            ],
        )

        assert priority.rank == PriorityRank.A
        assert priority.score >= 80.0
        assert "critical pain" in priority.why_worth_contacting.lower()

    def test_calculate_priority_medium_scores(self) -> None:
        """Test priority calculation with medium scores."""
        priority = self.engine.calculate_priority(
            qualification_score=55.0,
            pain_level="medium",
            buying_signals=[MagicMock()],
            contact_readiness=50.0,
            store_data={"overall_score": 60.0},
            issues=[
                {"severity": "medium", "category": "seo", "title": "SEO issue"},
            ],
        )

        assert priority.rank == PriorityRank.C
        assert 40.0 <= priority.score <= 79.0

    def test_calculate_priority_low_scores(self) -> None:
        """Test priority calculation with low scores."""
        priority = self.engine.calculate_priority(
            qualification_score=20.0,
            pain_level="low",
            buying_signals=[],
            contact_readiness=10.0,
            store_data={"overall_score": 85.0},
            issues=[],
        )

        assert priority.rank == PriorityRank.D
        assert priority.score < 40.0

    def test_determine_rank_thresholds(self) -> None:
        """Test rank determination thresholds."""
        # Test each rank threshold
        assert self.engine._determine_rank(95.0) == PriorityRank.A
        assert self.engine._determine_rank(85.0) == PriorityRank.A
        assert self.engine._determine_rank(65.0) == PriorityRank.B
        assert self.engine._determine_rank(50.0) == PriorityRank.C
        assert self.engine._determine_rank(45.0) == PriorityRank.C
        assert self.engine._determine_rank(20.0) == PriorityRank.D

    def test_score_qualification(self) -> None:
        """Test qualification scoring component."""
        assert self.engine._score_qualification(100.0) == 1.0
        assert self.engine._score_qualification(50.0) == 0.5
        assert self.engine._score_qualification(0.0) == 0.0
        assert self.engine._score_qualification(150.0) == 1.0  # Capped

    def test_score_pain(self) -> None:
        """Test pain scoring component."""
        assert self.engine._score_pain("critical") == 1.0
        assert self.engine._score_pain("high") == 0.8
        assert self.engine._score_pain("medium") == 0.5
        assert self.engine._score_pain("low") == 0.2
        assert self.engine._score_pain("unknown") == 0.0

    def test_score_buying_signals(self) -> None:
        """Test buying signals scoring component."""
        assert self.engine._score_buying_signals([]) == 0.0
        assert self.engine._score_buying_signals([MagicMock()]) == 0.2
        assert self.engine._score_buying_signals([MagicMock()] * 3) == 0.6
        assert self.engine._score_buying_signals([MagicMock()] * 10) == 1.0  # Capped

    def test_score_contact_readiness(self) -> None:
        """Test contact readiness scoring component."""
        assert self.engine._score_contact_readiness(100.0) == 1.0
        assert self.engine._score_contact_readiness(50.0) == 0.5
        assert self.engine._score_contact_readiness(0.0) == 0.0
        assert self.engine._score_contact_readiness(150.0) == 1.0  # Capped

    def test_generate_why_worth_contacting_high_qual(self) -> None:
        """Test why worth contacting with high qualification."""
        priority = self.engine.calculate_priority(
            qualification_score=85.0,
            pain_level="high",
            buying_signals=[MagicMock()],
            contact_readiness=70.0,
            store_data={},
            issues=[],
        )

        assert "high qualification score" in priority.why_worth_contacting.lower()

    def test_generate_why_worth_contacting_low_qual(self) -> None:
        """Test why worth contacting with low qualification."""
        priority = self.engine.calculate_priority(
            qualification_score=20.0,
            pain_level="low",
            buying_signals=[],
            contact_readiness=10.0,
            store_data={},
            issues=[],
        )

        assert "potential" in priority.why_worth_contacting.lower()

    def test_generate_first_talking_point_with_issues(self) -> None:
        """Test first talking point generation with issues."""
        issues = [
            {"severity": "critical", "title": "HTTPS not enabled", "description": "Site not using HTTPS"},
            {"severity": "high", "title": "Missing title", "description": "Title tag missing"},
        ]

        priority = self.engine.calculate_priority(
            qualification_score=50.0,
            pain_level="medium",
            buying_signals=[],
            contact_readiness=50.0,
            store_data={},
            issues=issues,
        )

        assert "HTTPS" in priority.first_talking_point or "critical" in priority.first_talking_point.lower()

    def test_generate_first_talking_point_no_issues(self) -> None:
        """Test first talking point generation without issues."""
        priority = self.engine.calculate_priority(
            qualification_score=50.0,
            pain_level="low",
            buying_signals=[],
            contact_readiness=50.0,
            store_data={},
            issues=[],
        )

        assert "optimization" in priority.first_talking_point.lower() or "review" in priority.first_talking_point.lower()

    def test_recommend_audit_section(self) -> None:
        """Test audit section recommendation."""
        issues = [
            {"category": "seo", "title": "SEO issue 1"},
            {"category": "seo", "title": "SEO issue 2"},
            {"category": "technical", "title": "Tech issue"},
        ]

        priority = self.engine.calculate_priority(
            qualification_score=50.0,
            pain_level="medium",
            buying_signals=[],
            contact_readiness=50.0,
            store_data={},
            issues=issues,
        )

        assert "seo" in priority.recommended_audit_section.lower()

    def test_recommend_audit_section_no_issues(self) -> None:
        """Test audit section recommendation with no issues."""
        priority = self.engine.calculate_priority(
            qualification_score=50.0,
            pain_level="low",
            buying_signals=[],
            contact_readiness=50.0,
            store_data={},
            issues=[],
        )

        assert priority.recommended_audit_section == "general_overview"

    def test_generate_reasoning(self) -> None:
        """Test reasoning generation."""
        priority = self.engine.calculate_priority(
            qualification_score=75.0,
            pain_level="high",
            buying_signals=[MagicMock(), MagicMock()],
            contact_readiness=60.0,
            store_data={},
            issues=[],
        )

        assert len(priority.reasoning) == 5
        assert any("Qualification score: 75.0" in r for r in priority.reasoning)
        assert any("Pain level: high" in r for r in priority.reasoning)
        assert any("Buying signals detected: 2" in r for r in priority.reasoning)

    def test_priority_to_dict(self) -> None:
        """Test converting priority to dictionary."""
        priority = PriorityAssessment(
            rank=PriorityRank.A,
            score=90.0,
            why_worth_contacting="High potential",
            first_talking_point="Fix critical issues",
            recommended_audit_section="technical",
            reasoning=["Score: 90/100"],
        )

        data = priority.to_dict()
        assert data["rank"] == "A"
        assert data["score"] == 90.0
        assert len(data["reasoning"]) == 1
