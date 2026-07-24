"""Tests for buying signal detection."""

from __future__ import annotations

import pytest

from qualification.buying_signals import BuyingSignalDetector
from qualification.models import BuyingSignal


class TestBuyingSignalDetector:
    """Tests for BuyingSignalDetector class."""

    def setup_method(self) -> None:
        """Set up test fixtures."""
        self.detector = BuyingSignalDetector()

    def test_detector_initialization(self) -> None:
        """Test detector initialization."""
        detector = BuyingSignalDetector()
        assert detector is not None
        assert len(detector.SIGNALS) == 9

    def test_detect_signals_empty_data(self) -> None:
        """Test signal detection with empty data."""
        signals = self.detector.detect_signals(
            store_data={"pages_crawled": 10, "overall_score": 60.0, "contact_page": True},
            issues=[],
            pages=None,
            theme_data=None,
        )
        assert signals == []

    def test_detect_weak_seo_signals(self) -> None:
        """Test detection of weak SEO signals."""
        issues = [
            {
                "id": "1",
                "category": "seo",
                "title": "Missing meta description",
                "description": "Page lacks meta description",
                "severity": "high",
                "confidence": 100.0,
                "business_impact": 80.0,
                "opportunity_score": 85.0,
            },
            {
                "id": "2",
                "category": "seo",
                "title": "Missing title tag",
                "description": "Page lacks title tag",
                "severity": "critical",
                "confidence": 100.0,
                "business_impact": 95.0,
                "opportunity_score": 98.0,
            },
        ]

        signals = self.detector.detect_signals(
            store_data={"overall_score": 40.0},
            issues=issues,
        )

        seo_signals = [s for s in signals if s.signal_type == "weak_seo"]
        assert len(seo_signals) == 1
        assert seo_signals[0].confidence >= 0.3
        assert seo_signals[0].business_impact == 0.9

    def test_detect_missing_reviews(self) -> None:
        """Test detection of missing reviews."""
        issues = [
            {
                "id": "1",
                "category": "product",
                "title": "Missing reviews section",
                "description": "No reviews found on product pages",
                "severity": "medium",
                "confidence": 90.0,
                "business_impact": 70.0,
                "opportunity_score": 75.0,
            },
        ]

        signals = self.detector.detect_signals(
            store_data={},
            issues=issues,
            pages=[{"html": "<html>No reviews here</html>", "text_content": "No reviews here"}],
        )

        review_signals = [s for s in signals if s.signal_type == "missing_reviews"]
        assert len(review_signals) == 1

    def test_detect_low_trust_signals(self) -> None:
        """Test detection of low trust signals."""
        issues = [
            {
                "id": "1",
                "category": "trust",
                "title": "Missing contact information",
                "description": "No phone or email found",
                "severity": "high",
                "confidence": 100.0,
                "business_impact": 85.0,
                "opportunity_score": 90.0,
            },
        ]

        signals = self.detector.detect_signals(
            store_data={"contact_page": None},
            issues=issues,
        )

        trust_signals = [s for s in signals if s.signal_type == "low_trust_signals"]
        assert len(trust_signals) == 1
        assert trust_signals[0].business_impact == 0.85

    def test_detect_poor_navigation(self) -> None:
        """Test detection of poor navigation."""
        issues = [
            {
                "id": "1",
                "category": "navigation",
                "title": "Missing header navigation",
                "description": "No header nav detected",
                "severity": "high",
                "confidence": 100.0,
                "business_impact": 70.0,
                "opportunity_score": 80.0,
            },
        ]

        signals = self.detector.detect_signals(
            store_data={},
            issues=issues,
        )

        nav_signals = [s for s in signals if s.signal_type == "poor_navigation"]
        assert len(nav_signals) == 1

    def test_detect_weak_conversion_features(self) -> None:
        """Test detection of weak conversion features."""
        issues = [
            {
                "id": "1",
                "category": "checkout",
                "title": "Missing guest checkout",
                "description": "Guest checkout not available",
                "severity": "high",
                "confidence": 100.0,
                "business_impact": 80.0,
                "opportunity_score": 85.0,
            },
        ]

        signals = self.detector.detect_signals(
            store_data={},
            issues=issues,
        )

        conversion_signals = [s for s in signals if s.signal_type == "weak_conversion_features"]
        assert len(conversion_signals) == 1

    def test_detect_recently_launched(self) -> None:
        """Test detection of recently launched store."""
        theme_data = {"is_os_2_0": True}
        store_data = {
            "pages_crawled": 5,
            "overall_score": 45.0,
        }

        signals = self.detector.detect_signals(
            store_data=store_data,
            issues=[],
            theme_data=theme_data,
        )

        launch_signals = [s for s in signals if s.signal_type == "recently_launched"]
        assert len(launch_signals) == 1

    def test_detect_missing_essential_pages(self) -> None:
        """Test detection of missing essential pages."""
        pages = [
            {"page_type": "homepage"},
            {"page_type": "product"},
        ]
        issues = [
            {
                "id": "1",
                "category": "content",
                "title": "Missing about page",
                "description": "About page not found",
                "severity": "medium",
                "confidence": 100.0,
                "business_impact": 50.0,
                "opportunity_score": 60.0,
            },
        ]

        signals = self.detector.detect_signals(
            store_data={},
            issues=issues,
            pages=pages,
        )

        page_signals = [s for s in signals if s.signal_type == "missing_essential_pages"]
        assert len(page_signals) == 1

    def test_detect_thin_product_descriptions(self) -> None:
        """Test detection of thin product descriptions."""
        issues = [
            {
                "id": "1",
                "category": "product",
                "title": "Thin product description",
                "description": "Product description is too short",
                "severity": "medium",
                "confidence": 90.0,
                "business_impact": 60.0,
                "opportunity_score": 70.0,
            },
        ]

        signals = self.detector.detect_signals(
            store_data={},
            issues=issues,
        )

        desc_signals = [s for s in signals if s.signal_type == "thin_product_descriptions"]
        assert len(desc_signals) == 1

    def test_detect_missing_faqs(self) -> None:
        """Test detection of missing FAQs."""
        issues = [
            {
                "id": "1",
                "category": "content",
                "title": "Missing FAQ section",
                "description": "No FAQ content found",
                "severity": "low",
                "confidence": 80.0,
                "business_impact": 40.0,
                "opportunity_score": 50.0,
            },
        ]

        signals = self.detector.detect_signals(
            store_data={},
            issues=issues,
            pages=[{"text_content": "No FAQ content here"}],
        )

        faq_signals = [s for s in signals if s.signal_type == "missing_faqs"]
        assert len(faq_signals) == 1

    def test_multiple_signals_detected(self) -> None:
        """Test that multiple signals can be detected simultaneously."""
        issues = [
            {
                "id": "1",
                "category": "seo",
                "title": "Missing meta description",
                "description": "Page lacks meta description",
                "severity": "high",
                "confidence": 100.0,
                "business_impact": 80.0,
                "opportunity_score": 85.0,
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
            },
            {
                "id": "3",
                "category": "product",
                "title": "Missing reviews",
                "description": "No reviews on products",
                "severity": "medium",
                "confidence": 90.0,
                "business_impact": 70.0,
                "opportunity_score": 75.0,
            },
        ]

        signals = self.detector.detect_signals(
            store_data={"overall_score": 40.0, "contact_page": None},
            issues=issues,
        )

        signal_types = {s.signal_type for s in signals}
        assert "weak_seo" in signal_types
        assert "low_trust_signals" in signal_types
        assert "missing_reviews" in signal_types

    def test_signal_confidence_bounds(self) -> None:
        """Test that signal confidence is bounded 0-1."""
        issues = [
            {
                "id": "1",
                "category": "seo",
                "title": "Missing meta",
                "description": "Meta missing",
                "severity": "critical",
                "confidence": 100.0,
                "business_impact": 100.0,
                "opportunity_score": 100.0,
            },
        ]

        signals = self.detector.detect_signals(
            store_data={"overall_score": 0.0},
            issues=issues * 5,  # Multiple issues to max out confidence
        )

        for signal in signals:
            assert 0.0 <= signal.confidence <= 1.0
            assert 0.0 <= signal.business_impact <= 1.0
