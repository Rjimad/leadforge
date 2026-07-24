"""Tests for qualification models."""

from __future__ import annotations

import pytest

from qualification.models import (
    BuyingSignal,
    ContactReadiness,
    OutreachContext,
    PainLevel,
    PainScore,
    PriorityAssessment,
    PriorityRank,
    QualificationComponent,
    QualificationScore,
    QualifiedLead,
)


class TestPainLevel:
    """Tests for PainLevel enum."""

    def test_pain_level_values(self) -> None:
        """Test PainLevel enum values."""
        assert PainLevel.LOW.value == "low"
        assert PainLevel.MEDIUM.value == "medium"
        assert PainLevel.HIGH.value == "high"
        assert PainLevel.CRITICAL.value == "critical"

    def test_pain_level_from_string(self) -> None:
        """Test creating PainLevel from string."""
        assert PainLevel("low") == PainLevel.LOW
        assert PainLevel("critical") == PainLevel.CRITICAL


class TestPriorityRank:
    """Tests for PriorityRank enum."""

    def test_priority_rank_values(self) -> None:
        """Test PriorityRank enum values."""
        assert PriorityRank.A.value == "A"
        assert PriorityRank.B.value == "B"
        assert PriorityRank.C.value == "C"
        assert PriorityRank.D.value == "D"

    def test_priority_rank_from_string(self) -> None:
        """Test creating PriorityRank from string."""
        assert PriorityRank("A") == PriorityRank.A
        assert PriorityRank("D") == PriorityRank.D


class TestBuyingSignal:
    """Tests for BuyingSignal dataclass."""

    def test_create_buying_signal(self) -> None:
        """Test creating buying signal."""
        signal = BuyingSignal(
            signal_type="weak_seo",
            description="Store has significant SEO issues",
            evidence="Missing meta tags on 5 pages",
            confidence=0.85,
            business_impact=0.9,
        )
        assert signal.signal_type == "weak_seo"
        assert signal.description == "Store has significant SEO issues"
        assert signal.evidence == "Missing meta tags on 5 pages"
        assert signal.confidence == 0.85
        assert signal.business_impact == 0.9

    def test_buying_signal_defaults(self) -> None:
        """Test buying signal defaults."""
        signal = BuyingSignal(
            signal_type="test",
            description="Test signal",
            evidence="Test evidence",
            confidence=0.5,
            business_impact=0.5,
        )
        assert signal.raw_data == {}

    def test_buying_signal_to_dict(self) -> None:
        """Test converting buying signal to dictionary."""
        signal = BuyingSignal(
            signal_type="missing_reviews",
            description="No reviews found",
            evidence="No review widgets detected",
            confidence=0.9,
            business_impact=0.75,
            raw_data={"review_issues": 3},
        )
        data = signal.to_dict()
        assert data["signal_type"] == "missing_reviews"
        assert data["confidence"] == 0.9
        assert data["raw_data"]["review_issues"] == 3


class TestQualificationComponent:
    """Tests for QualificationComponent dataclass."""

    def test_create_component(self) -> None:
        """Test creating qualification component."""
        component = QualificationComponent(
            name="SEO Quality",
            score=75.0,
            max_score=100.0,
            explanation="Good SEO score with minor issues",
            evidence=["Missing meta description on 2 pages"],
        )
        assert component.name == "SEO Quality"
        assert component.score == 75.0
        assert component.max_score == 100.0
        assert component.percentage == 75.0

    def test_component_percentage(self) -> None:
        """Test component percentage calculation."""
        component = QualificationComponent(
            name="Test",
            score=50.0,
            max_score=100.0,
            explanation="Test",
        )
        assert component.percentage == 50.0

    def test_component_percentage_zero_max(self) -> None:
        """Test component percentage with zero max score."""
        component = QualificationComponent(
            name="Test",
            score=0.0,
            max_score=0.0,
            explanation="Test",
        )
        assert component.percentage == 0.0

    def test_component_to_dict(self) -> None:
        """Test converting component to dictionary."""
        component = QualificationComponent(
            name="Technical Quality",
            score=80.0,
            max_score=100.0,
            explanation="Good technical health",
            evidence=["HTTPS enabled", "No broken links"],
        )
        data = component.to_dict()
        assert data["name"] == "Technical Quality"
        assert data["score"] == 80.0
        assert data["percentage"] == 80.0
        assert len(data["evidence"]) == 2


class TestQualificationScore:
    """Tests for QualificationScore dataclass."""

    def test_create_qualification_score(self) -> None:
        """Test creating qualification score."""
        components = [
            QualificationComponent(
                name="SEO Quality",
                score=75.0,
                max_score=100.0,
                explanation="Good SEO",
            ),
        ]
        score = QualificationScore(
            overall_score=75.0,
            components=components,
            audit_opportunity_score=70.0,
            high_impact_issues_count=3,
            quick_wins_count=2,
            technical_quality=80.0,
            seo_quality=75.0,
            cro_quality=70.0,
            trust_signals=85.0,
            store_completeness=90.0,
            theme_modernity=80.0,
            recently_updated=True,
            explanation="Good overall qualification",
        )
        assert score.overall_score == 75.0
        assert len(score.components) == 1
        assert score.high_impact_issues_count == 3
        assert score.quick_wins_count == 2
        assert score.recently_updated is True

    def test_qualification_score_to_dict(self) -> None:
        """Test converting qualification score to dictionary."""
        components = [
            QualificationComponent(
                name="Test",
                score=50.0,
                max_score=100.0,
                explanation="Test",
            ),
        ]
        score = QualificationScore(
            overall_score=50.0,
            components=components,
            audit_opportunity_score=50.0,
            high_impact_issues_count=1,
            quick_wins_count=1,
            technical_quality=50.0,
            seo_quality=50.0,
            cro_quality=50.0,
            trust_signals=50.0,
            store_completeness=50.0,
            theme_modernity=50.0,
            recently_updated=False,
            explanation="Test",
        )
        data = score.to_dict()
        assert data["overall_score"] == 50.0
        assert data["high_impact_issues_count"] == 1
        assert data["recently_updated"] is False
        assert len(data["components"]) == 1


class TestPainScore:
    """Tests for PainScore dataclass."""

    def test_create_pain_score(self) -> None:
        """Test creating pain score."""
        pain = PainScore(
            level=PainLevel.HIGH,
            reasoning="Store has significant issues affecting performance",
            evidence=["3 critical issues", "5 high-severity issues"],
        )
        assert pain.level == PainLevel.HIGH
        assert "significant issues" in pain.reasoning
        assert len(pain.evidence) == 2

    def test_pain_score_defaults(self) -> None:
        """Test pain score defaults."""
        pain = PainScore(
            level=PainLevel.LOW,
            reasoning="No issues found",
        )
        assert pain.evidence == []
        assert pain.estimated_value == ""

    def test_pain_score_to_dict(self) -> None:
        """Test converting pain score to dictionary."""
        pain = PainScore(
            level=PainLevel.CRITICAL,
            reasoning="Critical issues require immediate attention",
            evidence=["HTTPS not enabled", "Missing title tags"],
            estimated_value="High - immediate revenue impact",
        )
        data = pain.to_dict()
        assert data["level"] == "critical"
        assert data["reasoning"] == "Critical issues require immediate attention"
        assert len(data["evidence"]) == 2
        assert data["estimated_value"] == "High - immediate revenue impact"


class TestPriorityAssessment:
    """Tests for PriorityAssessment dataclass."""

    def test_create_priority_assessment(self) -> None:
        """Test creating priority assessment."""
        priority = PriorityAssessment(
            rank=PriorityRank.A,
            score=85.0,
            why_worth_contacting="High qualification score and critical pain level",
            first_talking_point="Address HTTPS issue immediately",
            recommended_audit_section="technical_audit",
        )
        assert priority.rank == PriorityRank.A
        assert priority.score == 85.0
        assert "critical pain" in priority.why_worth_contacting

    def test_priority_assessment_defaults(self) -> None:
        """Test priority assessment defaults."""
        priority = PriorityAssessment(
            rank=PriorityRank.D,
            score=20.0,
            why_worth_contacting="Low potential",
            first_talking_point="General review",
            recommended_audit_section="overview",
        )
        assert priority.reasoning == []

    def test_priority_assessment_to_dict(self) -> None:
        """Test converting priority assessment to dictionary."""
        priority = PriorityAssessment(
            rank=PriorityRank.B,
            score=65.0,
            why_worth_contacting="Good potential for optimization",
            first_talking_point="Fix SEO issues",
            recommended_audit_section="seo_audit",
            reasoning=["Score: 65/100", "Pain: high"],
        )
        data = priority.to_dict()
        assert data["rank"] == "B"
        assert data["score"] == 65.0
        assert len(data["reasoning"]) == 2


class TestContactReadiness:
    """Tests for ContactReadiness dataclass."""

    def test_create_contact_readiness(self) -> None:
        """Test creating contact readiness."""
        readiness = ContactReadiness(
            has_contact_page=True,
            has_email=True,
            has_phone=False,
            has_social_links=True,
            readiness_score=85.0,
            recommended_channel="email",
            notes="Email found - direct outreach possible",
        )
        assert readiness.has_contact_page is True
        assert readiness.has_email is True
        assert readiness.readiness_score == 85.0
        assert readiness.recommended_channel == "email"

    def test_contact_readiness_defaults(self) -> None:
        """Test contact readiness defaults."""
        readiness = ContactReadiness(
            has_contact_page=False,
            has_email=False,
            has_phone=False,
            has_social_links=False,
            readiness_score=0.0,
            recommended_channel="linkedin",
        )
        assert readiness.notes == ""

    def test_contact_readiness_to_dict(self) -> None:
        """Test converting contact readiness to dictionary."""
        readiness = ContactReadiness(
            has_contact_page=True,
            has_email=True,
            has_phone=True,
            has_social_links=False,
            readiness_score=100.0,
            recommended_channel="email",
            notes="All contact info available",
        )
        data = readiness.to_dict()
        assert data["has_contact_page"] is True
        assert data["readiness_score"] == 100.0
        assert data["notes"] == "All contact info available"


class TestOutreachContext:
    """Tests for OutreachContext dataclass."""

    def test_create_outreach_context(self) -> None:
        """Test creating outreach context."""
        context = OutreachContext(
            top_issues=[{"title": "Missing title", "severity": "high"}],
            top_strengths=[{"type": "seo_strength", "description": "Good SEO score"}],
            best_opening_sentence="I analyzed your store and found 5 issues",
            best_value_proposition="We can fix these issues to increase your sales",
            suggested_subject_lines=["Quick question about your store"],
            recommended_follow_up_angle="Share case study",
        )
        assert len(context.top_issues) == 1
        assert len(context.top_strengths) == 1
        assert "5 issues" in context.best_opening_sentence

    def test_outreach_context_defaults(self) -> None:
        """Test outreach context defaults."""
        context = OutreachContext(
            top_issues=[],
            top_strengths=[],
            best_opening_sentence="Test opening",
            best_value_proposition="Test value prop",
            suggested_subject_lines=[],
            recommended_follow_up_angle="Test follow-up",
        )
        assert context.raw_data == {}

    def test_outreach_context_to_dict(self) -> None:
        """Test converting outreach context to dictionary."""
        context = OutreachContext(
            top_issues=[{"id": 1, "title": "Issue 1"}],
            top_strengths=[{"id": 1, "type": "strength"}],
            best_opening_sentence="Opening",
            best_value_proposition="Value prop",
            suggested_subject_lines=["Subject 1", "Subject 2"],
            recommended_follow_up_angle="Follow-up angle",
            raw_data={"test": True},
        )
        data = context.to_dict()
        assert len(data["top_issues"]) == 1
        assert len(data["suggested_subject_lines"]) == 2
        assert data["raw_data"]["test"] is True


class TestQualifiedLead:
    """Tests for QualifiedLead dataclass."""

    def test_create_qualified_lead(self) -> None:
        """Test creating qualified lead."""
        qualification_score = QualificationScore(
            overall_score=75.0,
            components=[],
            audit_opportunity_score=70.0,
            high_impact_issues_count=3,
            quick_wins_count=2,
            technical_quality=80.0,
            seo_quality=75.0,
            cro_quality=70.0,
            trust_signals=85.0,
            store_completeness=90.0,
            theme_modernity=80.0,
            recently_updated=True,
            explanation="Good qualification",
        )
        pain_score = PainScore(
            level=PainLevel.HIGH,
            reasoning="High pain level",
        )
        priority = PriorityAssessment(
            rank=PriorityRank.A,
            score=85.0,
            why_worth_contacting="High potential",
            first_talking_point="Fix critical issues",
            recommended_audit_section="technical",
        )
        contact_readiness = ContactReadiness(
            has_contact_page=True,
            has_email=True,
            has_phone=False,
            has_social_links=True,
            readiness_score=85.0,
            recommended_channel="email",
        )
        outreach_context = OutreachContext(
            top_issues=[],
            top_strengths=[],
            best_opening_sentence="Opening",
            best_value_proposition="Value",
            suggested_subject_lines=["Subject"],
            recommended_follow_up_angle="Follow-up",
        )

        lead = QualifiedLead(
            lead_id="test-lead-id",
            domain="test.myshopify.com",
            store_name="Test Store",
            qualification_score=qualification_score,
            pain_score=pain_score,
            priority=priority,
            buying_signals=[],
            contact_readiness=contact_readiness,
            outreach_context=outreach_context,
            audit_summary="Test summary",
        )
        assert lead.lead_id == "test-lead-id"
        assert lead.domain == "test.myshopify.com"
        assert lead.qualification_score.overall_score == 75.0
        assert lead.pain_score.level == PainLevel.HIGH
        assert lead.priority.rank == PriorityRank.A

    def test_qualified_lead_to_dict(self) -> None:
        """Test converting qualified lead to dictionary."""
        qualification_score = QualificationScore(
            overall_score=50.0,
            components=[],
            audit_opportunity_score=50.0,
            high_impact_issues_count=1,
            quick_wins_count=1,
            technical_quality=50.0,
            seo_quality=50.0,
            cro_quality=50.0,
            trust_signals=50.0,
            store_completeness=50.0,
            theme_modernity=50.0,
            recently_updated=False,
            explanation="Test",
        )
        pain_score = PainScore(
            level=PainLevel.MEDIUM,
            reasoning="Medium pain",
        )
        priority = PriorityAssessment(
            rank=PriorityRank.C,
            score=50.0,
            why_worth_contacting="Medium potential",
            first_talking_point="Review findings",
            recommended_audit_section="overview",
        )
        contact_readiness = ContactReadiness(
            has_contact_page=False,
            has_email=False,
            has_phone=False,
            has_social_links=False,
            readiness_score=0.0,
            recommended_channel="linkedin",
        )
        outreach_context = OutreachContext(
            top_issues=[],
            top_strengths=[],
            best_opening_sentence="Opening",
            best_value_proposition="Value",
            suggested_subject_lines=[],
            recommended_follow_up_angle="Follow-up",
        )

        lead = QualifiedLead(
            lead_id="test-id",
            domain="test.com",
            store_name="Test",
            qualification_score=qualification_score,
            pain_score=pain_score,
            priority=priority,
            buying_signals=[],
            contact_readiness=contact_readiness,
            outreach_context=outreach_context,
            audit_summary="Summary",
            qualified_at="2024-01-01T00:00:00",
        )
        data = lead.to_dict()
        assert data["lead_id"] == "test-id"
        assert data["qualification_score"]["overall_score"] == 50.0
        assert data["pain_score"]["level"] == "medium"
        assert data["priority"]["rank"] == "C"
        assert data["qualified_at"] == "2024-01-01T00:00:00"
