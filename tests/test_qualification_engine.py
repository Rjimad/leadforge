"""Tests for qualification engine."""

from __future__ import annotations

import pytest
from unittest.mock import MagicMock

from qualification.qualification_engine import QualificationEngine
from qualification.models import QualifiedLead, PainLevel, PriorityRank


class TestQualificationEngine:
    """Tests for QualificationEngine class."""

    def setup_method(self) -> None:
        """Set up test fixtures."""
        self.engine = QualificationEngine()

    def test_engine_initialization(self) -> None:
        """Test engine initialization."""
        engine = QualificationEngine()
        assert engine is not None
        assert engine.signal_detector is not None
        assert engine.pain_calculator is not None
        assert engine.priority_engine is not None
        assert engine.contact_assessor is not None
        assert engine.outreach_generator is not None

    def test_qualify_lead_basic(self) -> None:
        """Test basic lead qualification."""
        store_data = {
            "domain": "test.myshopify.com",
            "url": "https://test.myshopify.com",
            "overall_score": 50.0,
            "seo_score": 45.0,
            "technical_score": 55.0,
            "performance_score": 50.0,
            "accessibility_score": 60.0,
            "pages_crawled": 10,
            "contact_page": None,
        }

        issues = [
            {
                "id": "1",
                "category": "seo",
                "subcategory": "meta",
                "title": "Missing meta description",
                "description": "Page lacks meta description",
                "severity": "high",
                "confidence": 100.0,
                "business_impact": 80.0,
                "opportunity_score": 85.0,
                "recommendation": "Add meta description",
                "fix_difficulty": "easy",
                "affected_url": "https://test.myshopify.com",
            },
            {
                "id": "2",
                "category": "technical",
                "subcategory": "security",
                "title": "HTTPS not enabled",
                "description": "Site is not using HTTPS",
                "severity": "critical",
                "confidence": 100.0,
                "business_impact": 95.0,
                "opportunity_score": 98.0,
                "recommendation": "Enable HTTPS",
                "fix_difficulty": "medium",
                "affected_url": "https://test.myshopify.com",
            },
        ]

        pages = [
            {
                "url": "https://test.myshopify.com",
                "page_type": "homepage",
                "html": "<html><head><title>Test</title></head><body>Test</body></html>",
                "text_content": "Test content",
            },
        ]

        qualified_lead = self.engine.qualify_lead(
            lead_id="test-lead-id",
            domain="test.myshopify.com",
            store_name="Test Store",
            store_data=store_data,
            issues=issues,
            pages=pages,
        )

        assert isinstance(qualified_lead, QualifiedLead)
        assert qualified_lead.lead_id == "test-lead-id"
        assert qualified_lead.domain == "test.myshopify.com"
        assert qualified_lead.qualification_score.overall_score >= 0
        assert qualified_lead.qualification_score.overall_score <= 100
        assert qualified_lead.pain_score.level in PainLevel
        assert qualified_lead.priority.rank in PriorityRank
        assert qualified_lead.qualified_at != ""

    def test_qualify_lead_no_issues(self) -> None:
        """Test lead qualification with no issues."""
        store_data = {
            "domain": "test.myshopify.com",
            "url": "https://test.myshopify.com",
            "overall_score": 95.0,
            "seo_score": 95.0,
            "technical_score": 95.0,
            "performance_score": 95.0,
            "accessibility_score": 95.0,
            "pages_crawled": 20,
            "contact_page": "https://test.myshopify.com/contact",
        }

        qualified_lead = self.engine.qualify_lead(
            lead_id="test-lead-id",
            domain="test.myshopify.com",
            store_name="Test Store",
            store_data=store_data,
            issues=[],
        )

        assert qualified_lead.qualification_score.overall_score >= 0
        assert qualified_lead.pain_score.level == PainLevel.LOW
        assert len(qualified_lead.buying_signals) == 0

    def test_qualify_lead_with_theme_data(self) -> None:
        """Test lead qualification with theme data."""
        store_data = {
            "domain": "test.myshopify.com",
            "url": "https://test.myshopify.com",
            "overall_score": 60.0,
            "seo_score": 60.0,
            "technical_score": 60.0,
            "performance_score": 60.0,
            "accessibility_score": 60.0,
            "pages_crawled": 15,
            "contact_page": None,
        }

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
                "recommendation": "Add meta",
                "fix_difficulty": "easy",
                "affected_url": "https://test.myshopify.com",
            },
        ]

        theme_data = {
            "theme_name": "dawn",
            "is_os_2_0": True,
            "theme_version": "2.0",
        }

        qualified_lead = self.engine.qualify_lead(
            lead_id="test-lead-id",
            domain="test.myshopify.com",
            store_name="Test Store",
            store_data=store_data,
            issues=issues,
            theme_data=theme_data,
        )

        assert qualified_lead.qualification_score.theme_modernity >= 80.0
        assert qualified_lead.qualification_score.recently_updated is True

    def test_qualification_score_components(self) -> None:
        """Test that all qualification components are calculated."""
        store_data = {
            "domain": "test.myshopify.com",
            "url": "https://test.myshopify.com",
            "overall_score": 50.0,
            "seo_score": 45.0,
            "technical_score": 55.0,
            "performance_score": 50.0,
            "accessibility_score": 60.0,
            "pages_crawled": 10,
            "contact_page": None,
        }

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
                "recommendation": "Fix SEO",
                "fix_difficulty": "easy",
                "affected_url": "https://test.myshopify.com",
            },
        ]

        qualified_lead = self.engine.qualify_lead(
            lead_id="test-lead-id",
            domain="test.myshopify.com",
            store_name="Test Store",
            store_data=store_data,
            issues=issues,
        )

        component_names = [c.name for c in qualified_lead.qualification_score.components]
        expected_components = [
            "Audit Opportunity Score",
            "High-Impact Issues",
            "Quick Wins",
            "Technical Quality",
            "SEO Quality",
            "CRO Quality",
            "Trust Signals",
            "Store Completeness",
            "Theme Modernity",
        ]

        for expected in expected_components:
            assert expected in component_names, f"Missing component: {expected}"

    def test_qualification_score_bounds(self) -> None:
        """Test that qualification score is bounded 0-100."""
        store_data = {
            "domain": "test.myshopify.com",
            "url": "https://test.myshopify.com",
            "overall_score": 0.0,
            "seo_score": 0.0,
            "technical_score": 0.0,
            "performance_score": 0.0,
            "accessibility_score": 0.0,
            "pages_crawled": 5,
            "contact_page": None,
        }

        issues = [
            {
                "id": "1",
                "category": "technical",
                "title": "Critical issue",
                "description": "Critical problem",
                "severity": "critical",
                "confidence": 100.0,
                "business_impact": 100.0,
                "opportunity_score": 100.0,
                "recommendation": "Fix it",
                "fix_difficulty": "easy",
                "affected_url": "https://test.myshopify.com",
            },
        ]

        qualified_lead = self.engine.qualify_lead(
            lead_id="test-lead-id",
            domain="test.myshopify.com",
            store_name="Test Store",
            store_data=store_data,
            issues=issues * 10,  # Many issues
        )

        assert 0 <= qualified_lead.qualification_score.overall_score <= 100

    def test_buying_signals_detected(self) -> None:
        """Test that buying signals are detected."""
        store_data = {
            "domain": "test.myshopify.com",
            "url": "https://test.myshopify.com",
            "overall_score": 40.0,
            "seo_score": 35.0,
            "technical_score": 45.0,
            "performance_score": 40.0,
            "accessibility_score": 50.0,
            "pages_crawled": 5,
            "contact_page": None,
        }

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
                "recommendation": "Add meta description",
                "fix_difficulty": "easy",
                "affected_url": "https://test.myshopify.com",
            },
            {
                "id": "2",
                "category": "trust",
                "title": "Missing contact information",
                "description": "No contact info found",
                "severity": "high",
                "confidence": 100.0,
                "business_impact": 85.0,
                "opportunity_score": 90.0,
                "recommendation": "Add contact info",
                "fix_difficulty": "easy",
                "affected_url": "https://test.myshopify.com",
            },
            {
                "id": "3",
                "category": "product",
                "title": "Missing reviews",
                "description": "No reviews found",
                "severity": "medium",
                "confidence": 90.0,
                "business_impact": 70.0,
                "opportunity_score": 75.0,
                "recommendation": "Add reviews",
                "fix_difficulty": "easy",
                "affected_url": "https://test.myshopify.com",
            },
        ]

        qualified_lead = self.engine.qualify_lead(
            lead_id="test-lead-id",
            domain="test.myshopify.com",
            store_name="Test Store",
            store_data=store_data,
            issues=issues,
        )

        signal_types = {s.signal_type for s in qualified_lead.buying_signals}
        assert "weak_seo" in signal_types
        assert "low_trust_signals" in signal_types
        assert "missing_reviews" in signal_types

    def test_contact_readiness_assessed(self) -> None:
        """Test that contact readiness is assessed."""
        store_data = {
            "domain": "test.myshopify.com",
            "url": "https://test.myshopify.com",
            "overall_score": 50.0,
            "seo_score": 50.0,
            "technical_score": 50.0,
            "performance_score": 50.0,
            "accessibility_score": 50.0,
            "pages_crawled": 10,
            "contact_page": "https://test.myshopify.com/contact",
        }

        issues = [
            {
                "id": "1",
                "category": "seo",
                "title": "SEO issue",
                "description": "SEO problem",
                "severity": "medium",
                "confidence": 80.0,
                "business_impact": 50.0,
                "opportunity_score": 60.0,
                "recommendation": "Fix SEO",
                "fix_difficulty": "easy",
                "affected_url": "https://test.myshopify.com",
            },
        ]

        qualified_lead = self.engine.qualify_lead(
            lead_id="test-lead-id",
            domain="test.myshopify.com",
            store_name="Test Store",
            store_data=store_data,
            issues=issues,
        )

        assert qualified_lead.contact_readiness is not None
        assert qualified_lead.contact_readiness.readiness_score >= 0
        assert qualified_lead.contact_readiness.recommended_channel != ""

    def test_outreach_context_generated(self) -> None:
        """Test that outreach context is generated."""
        store_data = {
            "domain": "test.myshopify.com",
            "url": "https://test.myshopify.com",
            "overall_score": 50.0,
            "seo_score": 50.0,
            "technical_score": 50.0,
            "performance_score": 50.0,
            "accessibility_score": 50.0,
            "pages_crawled": 10,
            "contact_page": None,
        }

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
                "recommendation": "Add meta description",
                "fix_difficulty": "easy",
                "affected_url": "https://test.myshopify.com",
            },
        ]

        qualified_lead = self.engine.qualify_lead(
            lead_id="test-lead-id",
            domain="test.myshopify.com",
            store_name="Test Store",
            store_data=store_data,
            issues=issues,
        )

        assert qualified_lead.outreach_context is not None
        assert qualified_lead.outreach_context.best_opening_sentence != ""
        assert qualified_lead.outreach_context.best_value_proposition != ""
        assert len(qualified_lead.outreach_context.suggested_subject_lines) > 0

    def test_audit_summary_generated(self) -> None:
        """Test that audit summary is generated."""
        store_data = {
            "domain": "test.myshopify.com",
            "url": "https://test.myshopify.com",
            "overall_score": 50.0,
            "seo_score": 50.0,
            "technical_score": 50.0,
            "performance_score": 50.0,
            "accessibility_score": 50.0,
            "pages_crawled": 10,
            "contact_page": None,
        }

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
                "recommendation": "Fix SEO",
                "fix_difficulty": "easy",
                "affected_url": "https://test.myshopify.com",
            },
        ]

        qualified_lead = self.engine.qualify_lead(
            lead_id="test-lead-id",
            domain="test.myshopify.com",
            store_name="Test Store",
            store_data=store_data,
            issues=issues,
        )

        assert qualified_lead.audit_summary != ""
        assert "test.myshopify.com" in qualified_lead.audit_summary
        assert "1 issues" in qualified_lead.audit_summary

    def test_qualified_lead_to_dict(self) -> None:
        """Test converting qualified lead to dictionary."""
        store_data = {
            "domain": "test.myshopify.com",
            "url": "https://test.myshopify.com",
            "overall_score": 50.0,
            "seo_score": 50.0,
            "technical_score": 50.0,
            "performance_score": 50.0,
            "accessibility_score": 50.0,
            "pages_crawled": 10,
            "contact_page": None,
        }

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
                "recommendation": "Fix SEO",
                "fix_difficulty": "easy",
                "affected_url": "https://test.myshopify.com",
            },
        ]

        qualified_lead = self.engine.qualify_lead(
            lead_id="test-lead-id",
            domain="test.myshopify.com",
            store_name="Test Store",
            store_data=store_data,
            issues=issues,
        )

        data = qualified_lead.to_dict()
        assert data["lead_id"] == "test-lead-id"
        assert data["domain"] == "test.myshopify.com"
        assert "qualification_score" in data
        assert "pain_score" in data
        assert "priority" in data
        assert "buying_signals" in data
        assert "contact_readiness" in data
        assert "outreach_context" in data
        assert "audit_summary" in data
