"""Tests for discovery models."""

from __future__ import annotations

import pytest
from datetime import datetime

from discovery.models import (
    LeadStatus,
    ShopifyDetectionEvidence,
    DetectionResult,
    PriorityScore,
    Lead,
)


class TestLeadStatus:
    """Tests for LeadStatus enum."""

    def test_lead_status_values(self) -> None:
        """Test LeadStatus enum values."""
        assert LeadStatus.NEW.value == "new"
        assert LeadStatus.QUALIFIED.value == "qualified"
        assert LeadStatus.AUDITED.value == "audited"
        assert LeadStatus.CONTACTED.value == "contacted"
        assert LeadStatus.CONVERTED.value == "converted"
        assert LeadStatus.REJECTED.value == "rejected"

    def test_lead_status_from_string(self) -> None:
        """Test creating LeadStatus from string."""
        assert LeadStatus("new") == LeadStatus.NEW
        assert LeadStatus("qualified") == LeadStatus.QUALIFIED


class TestShopifyDetectionEvidence:
    """Tests for ShopifyDetectionEvidence dataclass."""

    def test_create_evidence(self) -> None:
        """Test creating detection evidence."""
        evidence = ShopifyDetectionEvidence(
            indicator="cdn.shopify.com",
            confidence=0.95,
            details="Shopify CDN asset",
        )
        assert evidence.indicator == "cdn.shopify.com"
        assert evidence.confidence == 0.95
        assert evidence.details == "Shopify CDN asset"

    def test_evidence_without_details(self) -> None:
        """Test creating evidence without details."""
        evidence = ShopifyDetectionEvidence(
            indicator="shopify.com",
            confidence=0.90,
        )
        assert evidence.details is None


class TestDetectionResult:
    """Tests for DetectionResult dataclass."""

    def test_detected_result(self) -> None:
        """Test detected result."""
        result = DetectionResult(
            detected=True,
            confidence=0.95,
            evidence=[
                ShopifyDetectionEvidence("cdn.shopify.com", 0.95),
            ],
        )
        assert result.detected is True
        assert result.confidence == 0.95
        assert len(result.evidence) == 1

    def test_not_detected_result(self) -> None:
        """Test not detected result."""
        result = DetectionResult(detected=False, confidence=0.0)
        assert result.detected is False
        assert result.confidence == 0.0
        assert len(result.evidence) == 0

    def test_to_dict(self) -> None:
        """Test converting to dictionary."""
        result = DetectionResult(
            detected=True,
            confidence=0.95,
            evidence=[
                ShopifyDetectionEvidence("cdn.shopify.com", 0.95, "Shopify CDN"),
            ],
        )
        data = result.to_dict()
        assert data["detected"] is True
        assert data["confidence"] == 0.95
        assert len(data["evidence"]) == 1
        assert data["evidence"][0]["indicator"] == "cdn.shopify.com"


class TestPriorityScore:
    """Tests for PriorityScore dataclass."""

    def test_create_priority_score(self) -> None:
        """Test creating priority score."""
        score = PriorityScore(
            score=85.5,
            reasoning=["High Shopify confidence", "Has contact page"],
            confidence=90.0,
        )
        assert score.score == 85.5
        assert len(score.reasoning) == 2
        assert score.confidence == 90.0

    def test_priority_score_defaults(self) -> None:
        """Test priority score defaults."""
        score = PriorityScore(score=50.0)
        assert score.reasoning == []
        assert score.confidence == 0.0

    def test_to_dict(self) -> None:
        """Test converting to dictionary."""
        score = PriorityScore(
            score=75.0,
            reasoning=["Good match"],
            confidence=80.0,
        )
        data = score.to_dict()
        assert data["score"] == 75.0
        assert data["reasoning"] == ["Good match"]
        assert data["confidence"] == 80.0


class TestLead:
    """Tests for Lead dataclass."""

    def test_create_lead(self) -> None:
        """Test creating a lead."""
        lead = Lead(
            store_name="Test Store",
            website="https://teststore.com",
            country="US",
            language="en",
            niche="fashion",
            shopify_detected=True,
            shopify_confidence=0.95,
            priority_score=PriorityScore(score=85.0),
            discovery_source="manual",
            status=LeadStatus.NEW,
        )
        assert lead.store_name == "Test Store"
        assert lead.website == "https://teststore.com"
        assert lead.country == "US"
        assert lead.language == "en"
        assert lead.niche == "fashion"
        assert lead.shopify_detected is True
        assert lead.shopify_confidence == 0.95
        assert lead.priority_score.score == 85.0
        assert lead.discovery_source == "manual"
        assert lead.status == LeadStatus.NEW

    def test_lead_defaults(self) -> None:
        """Test lead default values."""
        lead = Lead(store_name="Test", website="https://test.com")
        assert lead.country is None
        assert lead.language is None
        assert lead.niche is None
        assert lead.shopify_detected is False
        assert lead.shopify_confidence == 0.0
        assert lead.priority_score is None
        assert lead.discovery_source == "unknown"
        assert lead.status == LeadStatus.NEW
        assert lead.contact_page is None
        assert lead.currency is None
        assert lead.id is None
        assert lead.detection_evidence == []
        assert lead.raw_data is None

    def test_lead_to_dict(self) -> None:
        """Test converting lead to dictionary."""
        lead = Lead(
            store_name="Test Store",
            website="https://teststore.com",
            country="US",
            language="en",
            niche="fashion",
            shopify_detected=True,
            shopify_confidence=0.95,
            priority_score=PriorityScore(score=85.0, reasoning=["Good match"], confidence=90.0),
            discovery_source="manual",
            status=LeadStatus.QUALIFIED,
            detection_evidence=[
                ShopifyDetectionEvidence("cdn.shopify.com", 0.95, "Shopify CDN"),
            ],
        )
        data = lead.to_dict()
        assert data["store_name"] == "Test Store"
        assert data["website"] == "https://teststore.com"
        assert data["country"] == "US"
        assert data["shopify_detected"] is True
        assert data["shopify_confidence"] == 0.95
        assert data["priority_score"]["score"] == 85.0
        assert data["status"] == "qualified"
        assert len(data["detection_evidence"]) == 1

    def test_lead_to_dict_with_none_priority(self) -> None:
        """Test converting lead to dictionary with None priority score."""
        lead = Lead(store_name="Test", website="https://test.com")
        data = lead.to_dict()
        assert data["priority_score"] is None

    def test_lead_discovered_at_default(self) -> None:
        """Test that discovered_at defaults to current time."""
        before = datetime.now()
        lead = Lead(store_name="Test", website="https://test.com")
        after = datetime.now()
        assert before <= lead.discovered_at <= after
