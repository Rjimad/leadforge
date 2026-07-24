"""Tests for outreach context generation."""

from __future__ import annotations

import pytest
from unittest.mock import MagicMock

from qualification.outreach_context import OutreachContextGenerator
from qualification.models import OutreachContext


class TestOutreachContextGenerator:
    """Tests for OutreachContextGenerator class."""

    def setup_method(self) -> None:
        """Set up test fixtures."""
        self.generator = OutreachContextGenerator()

    def test_generator_initialization(self) -> None:
        """Test generator initialization."""
        generator = OutreachContextGenerator()
        assert generator is not None
        assert len(generator.OPENING_TEMPLATES) > 0
        assert len(generator.VALUE_PROPOSITIONS) > 0
        assert len(generator.SUBJECT_LINE_TEMPLATES) > 0
        assert len(generator.FOLLOW_UP_ANGLES) > 0

    def test_generate_outreach_context_basic(self) -> None:
        """Test basic outreach context generation."""
        store_data = {"domain": "test.myshopify.com"}
        issues = [
            {
                "id": "1",
                "category": "seo",
                "title": "Missing meta description",
                "description": "Meta description missing",
                "severity": "high",
                "confidence": 100.0,
                "business_impact": 80.0,
                "opportunity_score": 85.0,
            },
        ]

        context = self.generator.generate_outreach_context(
            store_data=store_data,
            issues=issues,
        )

        assert context.best_opening_sentence != ""
        assert context.best_value_proposition != ""
        assert len(context.suggested_subject_lines) > 0
        assert context.recommended_follow_up_angle != ""

    def test_generate_outreach_context_no_issues(self) -> None:
        """Test outreach context generation with no issues."""
        store_data = {"domain": "test.myshopify.com"}
        issues = []

        context = self.generator.generate_outreach_context(
            store_data=store_data,
            issues=issues,
        )

        assert "optimization opportunities" in context.best_opening_sentence.lower()
        assert len(context.top_issues) == 0

    def test_generate_outreach_context_top_issues(self) -> None:
        """Test that top issues are correctly identified."""
        store_data = {"domain": "test.myshopify.com"}
        issues = [
            {
                "id": "1",
                "category": "seo",
                "title": "Missing meta",
                "description": "Meta missing",
                "severity": "critical",
                "confidence": 100.0,
                "business_impact": 95.0,
                "opportunity_score": 98.0,
            },
            {
                "id": "2",
                "category": "technical",
                "title": "HTTPS issue",
                "description": "HTTPS not enabled",
                "severity": "high",
                "confidence": 100.0,
                "business_impact": 90.0,
                "opportunity_score": 95.0,
            },
            {
                "id": "3",
                "category": "product",
                "title": "Thin description",
                "description": "Description too short",
                "severity": "medium",
                "confidence": 80.0,
                "business_impact": 60.0,
                "opportunity_score": 70.0,
            },
        ]

        context = self.generator.generate_outreach_context(
            store_data=store_data,
            issues=issues,
        )

        # Should have top 5 issues
        assert len(context.top_issues) == 3  # Only 3 issues provided
        # First issue should be highest opportunity score
        assert context.top_issues[0]["opportunity_score"] >= context.top_issues[-1]["opportunity_score"]

    def test_generate_outreach_context_top_strengths(self) -> None:
        """Test that strengths are correctly identified."""
        store_data = {
            "domain": "test.myshopify.com",
            "overall_score": 85.0,
            "seo_score": 90.0,
            "technical_score": 88.0,
        }
        issues = [
            {
                "id": "1",
                "category": "seo",
                "title": "Minor SEO issue",
                "description": "Minor issue",
                "severity": "low",
                "confidence": 50.0,
                "business_impact": 30.0,
                "opportunity_score": 40.0,
            },
        ]

        context = self.generator.generate_outreach_context(
            store_data=store_data,
            issues=issues,
        )

        # Should identify strengths from high scores
        assert len(context.top_strengths) > 0
        strength_types = [s["type"] for s in context.top_strengths]
        assert any("overall_health" in s for s in strength_types) or any("seo_strength" in s for s in strength_types)

    def test_generate_opening_sentence_critical(self) -> None:
        """Test opening sentence with critical issue."""
        store_data = {"domain": "test.myshopify.com"}
        issues = [
            {
                "id": "1",
                "category": "technical",
                "title": "HTTPS not enabled",
                "description": "Site not using HTTPS",
                "severity": "critical",
                "confidence": 100.0,
                "business_impact": 95.0,
                "opportunity_score": 98.0,
            },
        ]

        context = self.generator.generate_outreach_context(
            store_data=store_data,
            issues=issues,
        )

        assert "critical" in context.best_opening_sentence.lower() or "technical" in context.best_opening_sentence.lower()

    def test_generate_value_proposition(self) -> None:
        """Test value proposition generation."""
        store_data = {"domain": "test.myshopify.com"}
        issues = [
            {
                "id": "1",
                "category": "seo",
                "title": "SEO issue",
                "description": "SEO problem",
                "severity": "high",
                "confidence": 100.0,
                "business_impact": 80.0,
                "opportunity_score": 85.0,
            },
            {
                "id": "2",
                "category": "technical",
                "title": "Tech issue",
                "description": "Technical problem",
                "severity": "high",
                "confidence": 100.0,
                "business_impact": 80.0,
                "opportunity_score": 85.0,
            },
        ]

        context = self.generator.generate_outreach_context(
            store_data=store_data,
            issues=issues,
        )

        assert "test.myshopify.com" in context.best_value_proposition
        assert "fix" in context.best_value_proposition.lower() or "resolve" in context.best_value_proposition.lower()

    def test_generate_subject_lines(self) -> None:
        """Test subject line generation."""
        store_data = {"domain": "test.myshopify.com"}
        issues = [
            {
                "id": "1",
                "category": "seo",
                "title": "Missing meta description",
                "description": "Meta description missing",
                "severity": "high",
                "confidence": 100.0,
                "business_impact": 80.0,
                "opportunity_score": 85.0,
            },
        ]

        context = self.generator.generate_outreach_context(
            store_data=store_data,
            issues=issues,
        )

        assert len(context.suggested_subject_lines) <= 5
        assert all("test.myshopify.com" in s or "issues" in s.lower() for s in context.suggested_subject_lines)

    def test_generate_follow_up_angle_critical(self) -> None:
        """Test follow-up angle with critical issue."""
        store_data = {"domain": "test.myshopify.com"}
        issues = [
            {
                "id": "1",
                "category": "technical",
                "title": "Critical issue",
                "description": "Critical problem",
                "severity": "critical",
                "confidence": 100.0,
                "business_impact": 95.0,
                "opportunity_score": 98.0,
            },
        ]

        context = self.generator.generate_outreach_context(
            store_data=store_data,
            issues=issues,
        )

        assert "case study" in context.recommended_follow_up_angle.lower() or "consultation" in context.recommended_follow_up_angle.lower()

    def test_generate_follow_up_angle_seo(self) -> None:
        """Test follow-up angle with SEO issue."""
        store_data = {"domain": "test.myshopify.com"}
        issues = [
            {
                "id": "1",
                "category": "seo",
                "title": "SEO issue",
                "description": "SEO problem",
                "severity": "high",
                "confidence": 100.0,
                "business_impact": 80.0,
                "opportunity_score": 85.0,
            },
        ]

        context = self.generator.generate_outreach_context(
            store_data=store_data,
            issues=issues,
        )

        assert "seo" in context.recommended_follow_up_angle.lower() or "action plan" in context.recommended_follow_up_angle.lower()

    def test_outreach_context_with_buying_signals(self) -> None:
        """Test outreach context with buying signals."""
        store_data = {"domain": "test.myshopify.com"}
        issues = [
            {
                "id": "1",
                "category": "seo",
                "title": "SEO issue",
                "description": "SEO problem",
                "severity": "high",
                "confidence": 100.0,
                "business_impact": 80.0,
                "opportunity_score": 85.0,
            },
        ]

        mock_signals = [MagicMock()]
        mock_signals[0].signal_type = "weak_seo"

        context = self.generator.generate_outreach_context(
            store_data=store_data,
            issues=issues,
            buying_signals=mock_signals,
            qualification_score=75.0,
        )

        assert context.raw_data["qualification_score"] == 75.0
        assert context.raw_data["total_issues"] == 1

    def test_outreach_context_to_dict(self) -> None:
        """Test converting outreach context to dictionary."""
        context = OutreachContext(
            top_issues=[{"id": 1, "title": "Issue 1"}],
            top_strengths=[{"id": 1, "type": "strength"}],
            best_opening_sentence="Opening",
            best_value_proposition="Value",
            suggested_subject_lines=["Subject 1"],
            recommended_follow_up_angle="Follow-up",
            raw_data={"test": True},
        )

        data = context.to_dict()
        assert data["best_opening_sentence"] == "Opening"
        assert len(data["suggested_subject_lines"]) == 1
        assert data["raw_data"]["test"] is True
