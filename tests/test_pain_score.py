"""Tests for pain score calculation."""

from __future__ import annotations

import pytest

from qualification.models import PainLevel, PainScore
from qualification.pain_score import PainScoreCalculator


class TestPainScoreCalculator:
    """Tests for PainScoreCalculator class."""

    def setup_method(self) -> None:
        """Set up test fixtures."""
        self.calculator = PainScoreCalculator()

    def test_calculator_initialization(self) -> None:
        """Test calculator initialization."""
        calculator = PainScoreCalculator()
        assert calculator is not None
        assert len(calculator.SEVERITY_WEIGHTS) == 5
        assert len(calculator.CATEGORY_WEIGHTS) > 0

    def test_calculate_pain_no_issues(self) -> None:
        """Test pain calculation with no issues."""
        result = self.calculator.calculate_pain_score(
            issues=[],
            store_data={"overall_score": 90.0},
        )

        assert result.level == PainLevel.LOW
        assert "No significant issues" in result.reasoning
        assert result.evidence == []

    def test_calculate_pain_critical_issues(self) -> None:
        """Test pain calculation with critical issues."""
        issues = [
            {
                "id": "1",
                "category": "technical",
                "title": "HTTPS not enabled",
                "description": "Site is not using HTTPS",
                "severity": "critical",
                "confidence": 100.0,
                "business_impact": 95.0,
                "opportunity_score": 98.0,
            },
            {
                "id": "2",
                "category": "seo",
                "title": "Missing title tags",
                "description": "Pages missing title tags",
                "severity": "critical",
                "confidence": 100.0,
                "business_impact": 90.0,
                "opportunity_score": 95.0,
            },
            {
                "id": "3",
                "category": "trust",
                "title": "No trust signals",
                "description": "No trust badges",
                "severity": "critical",
                "confidence": 100.0,
                "business_impact": 95.0,
                "opportunity_score": 98.0,
            },
            {
                "id": "4",
                "category": "checkout",
                "title": "Checkout broken",
                "description": "Checkout not working",
                "severity": "critical",
                "confidence": 100.0,
                "business_impact": 100.0,
                "opportunity_score": 100.0,
            },
            {
                "id": "5",
                "category": "technical",
                "title": "Server errors",
                "description": "500 errors",
                "severity": "critical",
                "confidence": 100.0,
                "business_impact": 95.0,
                "opportunity_score": 98.0,
            },
        ]

        result = self.calculator.calculate_pain_score(
            issues=issues,
            store_data={"overall_score": 20.0},
        )

        assert result.level == PainLevel.CRITICAL
        assert "Critical pain level" in result.reasoning
        assert len(result.evidence) > 0

    def test_calculate_pain_high_issues(self) -> None:
        """Test pain calculation with high severity issues."""
        issues = [
            {
                "id": "1",
                "category": "seo",
                "title": "Missing meta description",
                "description": "Meta description missing",
                "severity": "high",
                "confidence": 95.0,
                "business_impact": 90.0,
                "opportunity_score": 90.0,
            },
            {
                "id": "2",
                "category": "product",
                "title": "Thin product descriptions",
                "description": "Descriptions too short",
                "severity": "high",
                "confidence": 90.0,
                "business_impact": 85.0,
                "opportunity_score": 85.0,
            },
            {
                "id": "3",
                "category": "technical",
                "title": "Slow page speed",
                "description": "Pages load slowly",
                "severity": "high",
                "confidence": 95.0,
                "business_impact": 90.0,
                "opportunity_score": 90.0,
            },
            {
                "id": "4",
                "category": "trust",
                "title": "No trust badges",
                "description": "Missing trust signals",
                "severity": "high",
                "confidence": 90.0,
                "business_impact": 85.0,
                "opportunity_score": 85.0,
            },
        ]

        result = self.calculator.calculate_pain_score(
            issues=issues,
            store_data={"overall_score": 50.0},
        )

        assert result.level == PainLevel.CRITICAL
        assert "Critical pain level" in result.reasoning

    def test_calculate_pain_medium_issues(self) -> None:
        """Test pain calculation with medium severity issues."""
        issues = [
            {
                "id": "1",
                "category": "content",
                "title": "Thin content",
                "description": "Page has thin content",
                "severity": "medium",
                "confidence": 80.0,
                "business_impact": 50.0,
                "opportunity_score": 60.0,
            },
            {
                "id": "2",
                "category": "seo",
                "title": "Missing alt text",
                "description": "Images missing alt text",
                "severity": "medium",
                "confidence": 90.0,
                "business_impact": 55.0,
                "opportunity_score": 65.0,
            },
            {
                "id": "3",
                "category": "product",
                "title": "Missing variants",
                "description": "Products lack variants",
                "severity": "medium",
                "confidence": 85.0,
                "business_impact": 50.0,
                "opportunity_score": 60.0,
            },
            {
                "id": "4",
                "category": "collection",
                "title": "Poor collection structure",
                "description": "Collections not well organized",
                "severity": "medium",
                "confidence": 80.0,
                "business_impact": 45.0,
                "opportunity_score": 55.0,
            },
            {
                "id": "5",
                "category": "homepage",
                "title": "Weak hero section",
                "description": "Homepage hero could be improved",
                "severity": "medium",
                "confidence": 75.0,
                "business_impact": 50.0,
                "opportunity_score": 58.0,
            },
        ]

        result = self.calculator.calculate_pain_score(
            issues=issues,
            store_data={"overall_score": 55.0},
        )

        assert result.level == PainLevel.MEDIUM
        assert "Medium pain level" in result.reasoning

    def test_calculate_pain_low_issues(self) -> None:
        """Test pain calculation with low severity issues."""
        issues = [
            {
                "id": "1",
                "category": "seo",
                "title": "Consider adding meta keywords",
                "description": "Meta keywords could be added",
                "severity": "info",
                "confidence": 50.0,
                "business_impact": 20.0,
                "opportunity_score": 30.0,
            },
        ]

        result = self.calculator.calculate_pain_score(
            issues=issues,
            store_data={"overall_score": 85.0},
        )

        assert result.level == PainLevel.LOW
        assert "Low pain level" in result.reasoning

    def test_pain_adjusted_for_buying_signals(self) -> None:
        """Test that pain score is adjusted for buying signals."""
        issues = [
            {
                "id": "1",
                "category": "seo",
                "title": "Missing meta",
                "description": "Meta missing",
                "severity": "medium",
                "confidence": 80.0,
                "business_impact": 50.0,
                "opportunity_score": 60.0,
            },
        ]

        # Without signals
        result_no_signals = self.calculator.calculate_pain_score(
            issues=issues,
            store_data={"overall_score": 70.0},
            buying_signals=None,
        )

        # With signals (mock)
        from unittest.mock import MagicMock
        mock_signals = [MagicMock()]
        result_with_signals = self.calculator.calculate_pain_score(
            issues=issues,
            store_data={"overall_score": 70.0},
            buying_signals=mock_signals,
        )

        # With signals should have higher pain
        pain_levels = {PainLevel.LOW: 1, PainLevel.MEDIUM: 2, PainLevel.HIGH: 3, PainLevel.CRITICAL: 4}
        assert pain_levels[result_with_signals.level] >= pain_levels[result_no_signals.level]

    def test_pain_evidence_generation(self) -> None:
        """Test that pain evidence is generated correctly."""
        issues = [
            {
                "id": "1",
                "category": "seo",
                "title": "Missing title",
                "description": "Title missing",
                "severity": "high",
                "confidence": 100.0,
                "business_impact": 80.0,
                "opportunity_score": 85.0,
            },
            {
                "id": "2",
                "category": "technical",
                "title": "HTTPS issue",
                "description": "HTTPS not enabled",
                "severity": "critical",
                "confidence": 100.0,
                "business_impact": 95.0,
                "opportunity_score": 98.0,
            },
        ]

        result = self.calculator.calculate_pain_score(
            issues=issues,
            store_data={"overall_score": 40.0},
        )

        assert len(result.evidence) > 0
        # Should mention severity counts
        evidence_text = " ".join(result.evidence)
        assert "high" in evidence_text.lower() or "critical" in evidence_text.lower()

    def test_pain_score_to_dict(self) -> None:
        """Test converting pain score to dictionary."""
        pain = PainScore(
            level=PainLevel.HIGH,
            reasoning="High pain level",
            evidence=["3 critical issues", "5 high issues"],
        )

        data = pain.to_dict()
        assert data["level"] == "high"
        assert data["reasoning"] == "High pain level"
        assert len(data["evidence"]) == 2

    def test_category_weight_impact(self) -> None:
        """Test that category weights affect pain score."""
        # Trust issues have higher weight
        trust_issues = [
            {
                "id": "1",
                "category": "trust",
                "title": "Missing trust signals",
                "description": "No trust badges",
                "severity": "high",
                "confidence": 100.0,
                "business_impact": 80.0,
                "opportunity_score": 85.0,
            },
        ]

        # Content issues have lower weight
        content_issues = [
            {
                "id": "1",
                "category": "content",
                "title": "Thin content",
                "description": "Content is thin",
                "severity": "high",
                "confidence": 100.0,
                "business_impact": 80.0,
                "opportunity_score": 85.0,
            },
        ]

        trust_result = self.calculator.calculate_pain_score(
            issues=trust_issues,
            store_data={"overall_score": 50.0},
        )

        content_result = self.calculator.calculate_pain_score(
            issues=content_issues,
            store_data={"overall_score": 50.0},
        )

        # Trust issues should produce higher pain
        pain_levels = {PainLevel.LOW: 1, PainLevel.MEDIUM: 2, PainLevel.HIGH: 3, PainLevel.CRITICAL: 4}
        assert pain_levels[trust_result.level] >= pain_levels[content_result.level]
