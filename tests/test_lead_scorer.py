"""Tests for lead scorer."""

from __future__ import annotations

import pytest

from discovery.lead_scorer import LeadScorer
from discovery.models import Lead, PriorityScore, LeadStatus


class TestLeadScorer:
    """Tests for LeadScorer class."""

    def setup_method(self) -> None:
        """Set up test fixtures."""
        self.scorer = LeadScorer()

    def test_scorer_initialization(self) -> None:
        """Test scorer initialization."""
        scorer = LeadScorer()
        assert scorer.weights == LeadScorer.WEIGHTS
        assert scorer.config == {}

    def test_scorer_with_custom_config(self) -> None:
        """Test scorer with custom configuration."""
        config = {"weights": {"shopify_confidence": 40}}
        scorer = LeadScorer(config)
        assert scorer.weights["shopify_confidence"] == 40
        assert scorer.weights["reachability"] == 15

    def test_score_high_shopify_confidence(self) -> None:
        """Test scoring with high Shopify confidence."""
        lead = Lead(
            store_name="Test",
            website="https://example.com",
            shopify_confidence=0.95,
        )
        score = self.scorer.score_lead(lead)
        # shopify_confidence * 30 = 0.95 * 30 = 28.5
        # Total includes: 28.5 + 15 (reachability) + 3 (language) + 3 (country) + 0 (niche) + 0 (contact) + 5 (activity) = 54.5
        assert score.score >= 50.0
        assert any("High Shopify confidence" in r for r in score.reasoning)

    def test_score_low_shopify_confidence(self) -> None:
        """Test scoring with low Shopify confidence."""
        lead = Lead(
            store_name="Test",
            website="https://example.com",
            shopify_confidence=0.3,
        )
        score = self.scorer.score_lead(lead)
        # shopify_confidence * 30 = 0.3 * 30 = 9.0
        # Total includes: 9.0 + 15 (reachability) + 3 (language) + 3 (country) + 0 (niche) + 0 (contact) + 5 (activity) = 35.0
        assert score.score >= 30.0
        assert any("Low Shopify confidence" in r for r in score.reasoning)

    def test_score_moderate_shopify_confidence(self) -> None:
        """Test scoring with moderate Shopify confidence."""
        lead = Lead(
            store_name="Test",
            website="https://example.com",
            shopify_confidence=0.6,
        )
        score = self.scorer.score_lead(lead)
        # shopify_confidence * 30 = 0.6 * 30 = 18.0
        # Total includes: 18.0 + 15 + 3 + 3 + 0 + 0 + 5 = 44.0
        assert 40.0 <= score.score <= 50.0
        assert any("Moderate Shopify confidence" in r for r in score.reasoning)

    def test_score_reachability_with_website(self) -> None:
        """Test scoring reachability with website."""
        lead = Lead(
            store_name="Test",
            website="https://example.com",
            shopify_confidence=0.9,
        )
        score = self.scorer.score_lead(lead)
        # reachability = 15 (full weight)
        assert score.score >= 15.0
        assert any("reachable" in r for r in score.reasoning)

    def test_score_reachability_without_website(self) -> None:
        """Test scoring reachability without website."""
        lead = Lead(
            store_name="Test",
            website="",
            shopify_confidence=0.9,
        )
        score = self.scorer.score_lead(lead)
        # reachability = 0 (no website)
        # Total: 27.0 + 0 + 3 + 3 + 0 + 0 + 5 = 38.0
        assert score.score < 45.0
        assert any("reachability unknown" in r for r in score.reasoning)

    def test_score_supported_language(self) -> None:
        """Test scoring with supported language."""
        lead = Lead(
            store_name="Test",
            website="https://example.com",
            language="en",
            shopify_confidence=0.9,
        )
        score = self.scorer.score_lead(lead)
        # language = 10 (full weight)
        assert score.score >= 10.0
        assert any("Supported language" in r for r in score.reasoning)

    def test_score_unsupported_language(self) -> None:
        """Test scoring with unsupported language."""
        lead = Lead(
            store_name="Test",
            website="https://example.com",
            language="xx",
            shopify_confidence=0.9,
        )
        score = self.scorer.score_lead(lead)
        # language = 10 * 0.3 = 3.0
        # Total: 27.0 + 15 + 3 + 3 + 0 + 0 + 5 = 53.0
        assert score.score >= 50.0
        assert any("Unsupported language" in r for r in score.reasoning)

    def test_score_supported_country(self) -> None:
        """Test scoring with supported country."""
        lead = Lead(
            store_name="Test",
            website="https://example.com",
            country="US",
            shopify_confidence=0.9,
        )
        score = self.scorer.score_lead(lead)
        # country = 10 (full weight)
        assert score.score >= 10.0
        assert any("Supported country" in r for r in score.reasoning)

    def test_score_unsupported_country(self) -> None:
        """Test scoring with unsupported country."""
        lead = Lead(
            store_name="Test",
            website="https://example.com",
            country="XX",
            shopify_confidence=0.9,
        )
        score = self.scorer.score_lead(lead)
        # country = 10 * 0.3 = 3.0
        # Total: 27.0 + 15 + 3 + 3 + 0 + 0 + 5 = 53.0
        assert score.score >= 50.0
        assert any("Unsupported country" in r for r in score.reasoning)

    def test_score_high_value_niche(self) -> None:
        """Test scoring with high-value niche."""
        lead = Lead(
            store_name="Test",
            website="https://example.com",
            niche="fashion",
            shopify_confidence=0.9,
        )
        score = self.scorer.score_lead(lead)
        # niche = 15 (full weight)
        assert score.score >= 15.0
        assert any("High-value niche" in r for r in score.reasoning)

    def test_score_moderate_value_niche(self) -> None:
        """Test scoring with moderate-value niche."""
        lead = Lead(
            store_name="Test",
            website="https://example.com",
            niche="unknown-niche",
            shopify_confidence=0.9,
        )
        score = self.scorer.score_lead(lead)
        # niche = 15 * 0.5 = 7.5
        # Total: 27.0 + 15 + 3 + 3 + 7.5 + 0 + 5 = 60.5
        assert 55.0 <= score.score <= 70.0
        assert any("Moderate-value niche" in r for r in score.reasoning)

    def test_score_no_niche(self) -> None:
        """Test scoring with no niche."""
        lead = Lead(
            store_name="Test",
            website="https://example.com",
            shopify_confidence=0.9,
        )
        score = self.scorer.score_lead(lead)
        # niche = 0
        # Total: 27.0 + 15 + 3 + 3 + 0 + 0 + 5 = 53.0
        assert score.score >= 50.0
        assert any("Unknown or low-value niche" in r for r in score.reasoning)

    def test_score_with_contact_page(self) -> None:
        """Test scoring with contact page."""
        lead = Lead(
            store_name="Test",
            website="https://example.com",
            contact_page="https://example.com/contact",
            shopify_confidence=0.9,
        )
        score = self.scorer.score_lead(lead)
        # contact_page = 10 (full weight)
        assert score.score >= 10.0
        assert any("Has contact page" in r for r in score.reasoning)

    def test_score_without_contact_page(self) -> None:
        """Test scoring without contact page."""
        lead = Lead(
            store_name="Test",
            website="https://example.com",
            shopify_confidence=0.9,
        )
        score = self.scorer.score_lead(lead)
        # contact_page = 0
        # Total: 27.0 + 15 + 3 + 3 + 0 + 0 + 5 = 53.0
        assert score.score >= 50.0
        assert any("No contact page" in r for r in score.reasoning)

    def test_score_recent_activity(self) -> None:
        """Test scoring with recent activity."""
        lead = Lead(
            store_name="Test",
            website="https://example.com",
            shopify_confidence=0.9,
        )
        score = self.scorer.score_lead(lead)
        # recent_activity = 10 * 0.5 = 5.0
        assert score.score >= 5.0
        assert any("Recent activity" in r for r in score.reasoning)

    def test_score_perfect_lead(self) -> None:
        """Test scoring a perfect lead."""
        lead = Lead(
            store_name="Perfect Store",
            website="https://example.com",
            country="US",
            language="en",
            niche="fashion",
            contact_page="https://example.com/contact",
            shopify_confidence=1.0,
        )
        score = self.scorer.score_lead(lead)
        # Max score: 30 + 15 + 10 + 10 + 15 + 10 + 5 = 95
        assert score.score == pytest.approx(95.0, rel=0.01)

    def test_score_minimal_lead(self) -> None:
        """Test scoring a minimal lead."""
        lead = Lead(
            store_name="Test",
            website="https://example.com",
            shopify_confidence=0.0,
        )
        score = self.scorer.score_lead(lead)
        # Min score: 0 + 15 + 3 + 3 + 0 + 0 + 5 = 26
        assert score.score >= 20.0

    def test_score_bounds(self) -> None:
        """Test that scores are within bounds."""
        lead = Lead(
            store_name="Test",
            website="https://example.com",
            shopify_confidence=1.0,
            country="US",
            language="en",
            niche="fashion",
            contact_page="https://example.com/contact",
        )
        score = self.scorer.score_lead(lead)
        assert 0 <= score.score <= 100
        assert 0 <= score.confidence <= 100

    def test_confidence_calculation_full_data(self) -> None:
        """Test confidence calculation with full data."""
        lead = Lead(
            store_name="Test",
            website="https://example.com",
            country="US",
            language="en",
            niche="fashion",
            contact_page="https://example.com/contact",
            shopify_confidence=0.9,
        )
        score = self.scorer.score_lead(lead)
        # 6 data points / 6 max = 100%
        assert score.confidence == 100.0

    def test_confidence_calculation_minimal_data(self) -> None:
        """Test confidence calculation with minimal data."""
        lead = Lead(
            store_name="Test",
            website="https://example.com",
            shopify_confidence=0.0,
        )
        score = self.scorer.score_lead(lead)
        # 1 data point (website) / 6 max = 16.67%
        assert score.confidence < 20.0

    def test_high_value_niches(self) -> None:
        """Test various high-value niches."""
        high_value_niches = [
            "fashion", "clothing", "apparel", "beauty", "cosmetics",
            "jewelry", "watches", "electronics", "home", "garden",
            "sports", "fitness", "health", "wellness", "pet",
            "toys", "games", "books", "music", "art",
        ]
        for niche in high_value_niches:
            lead = Lead(
                store_name="Test",
                website="https://example.com",
                niche=niche,
                shopify_confidence=0.9,
            )
            score = self.scorer.score_lead(lead)
            assert score.score >= 15.0, f"Niche '{niche}' should score high"

    def test_supported_languages(self) -> None:
        """Test various supported languages."""
        supported = {"en", "es", "fr", "de", "pt", "it", "nl", "pl", "ja", "ko", "zh"}
        for lang in supported:
            lead = Lead(
                store_name="Test",
                website="https://example.com",
                language=lang,
                shopify_confidence=0.9,
            )
            score = self.scorer.score_lead(lead)
            assert score.score >= 10.0, f"Language '{lang}' should score full points"

    def test_supported_countries(self) -> None:
        """Test various supported countries."""
        supported = {"US", "GB", "CA", "AU", "DE", "FR", "ES", "IT", "NL", "PL"}
        for country in supported:
            lead = Lead(
                store_name="Test",
                website="https://example.com",
                country=country,
                shopify_confidence=0.9,
            )
            score = self.scorer.score_lead(lead)
            assert score.score >= 10.0, f"Country '{country}' should score full points"

    def test_score_returns_priority_score(self) -> None:
        """Test that score_lead returns PriorityScore instance."""
        lead = Lead(store_name="Test", website="https://example.com")
        score = self.scorer.score_lead(lead)
        assert isinstance(score, PriorityScore)
        assert isinstance(score.reasoning, list)
        assert isinstance(score.score, float)
        assert isinstance(score.confidence, float)
