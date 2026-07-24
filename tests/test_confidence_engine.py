"""Tests for ConfidenceEngine."""

from __future__ import annotations

import pytest

from scoring.confidence_engine import ConfidenceEngine
from models.evidence import EvidenceCollection, EvidenceStrength


@pytest.fixture
def confidence_engine() -> ConfidenceEngine:
    """Create a ConfidenceEngine instance."""
    return ConfidenceEngine()


def test_calculate_confidence_with_evidence(confidence_engine: ConfidenceEngine) -> None:
    """Test confidence calculation with evidence."""
    evidence = EvidenceCollection()
    evidence.add_html_evidence(
        description="Title found",
        selector="title",
        value="Test Title",
        strength=EvidenceStrength.DEFINITIVE,
    )

    confidence = confidence_engine.calculate_confidence(
        category="seo",
        evidence_collection=evidence,
        has_html=True,
    )

    # With evidence: (90 * 0.3) + (100 * 0.7) = 27 + 70 = 97
    assert confidence >= 90.0


def test_calculate_confidence_without_html(confidence_engine: ConfidenceEngine) -> None:
    """Test confidence calculation without HTML."""
    evidence = EvidenceCollection()
    evidence.add_html_evidence(
        description="Title found",
        selector="title",
        value="Test Title",
        strength=EvidenceStrength.DEFINITIVE,
    )

    confidence = confidence_engine.calculate_confidence(
        category="seo",
        evidence_collection=evidence,
        has_html=False,
    )

    # Without HTML, base is reduced: 90 * 0.3 = 27
    # Then blended: (27 * 0.3) + (100 * 0.7) = 8.1 + 70 = 78.1
    assert confidence < 90.0


def test_calculate_confidence_empty_evidence(confidence_engine: ConfidenceEngine) -> None:
    """Test confidence calculation with no evidence."""
    evidence = EvidenceCollection()

    confidence = confidence_engine.calculate_confidence(
        category="seo",
        evidence_collection=evidence,
        has_html=True,
    )

    # No evidence: base_confidence * 0.5 = 90 * 0.5 = 45
    assert confidence == 45.0


def test_calculate_confidence_different_categories(confidence_engine: ConfidenceEngine) -> None:
    """Test confidence calculation for different categories."""
    evidence = EvidenceCollection()

    seo_confidence = confidence_engine.calculate_confidence(
        category="seo",
        evidence_collection=evidence,
        has_html=True,
    )
    assert seo_confidence == 45.0  # 90 * 0.5

    technical_confidence = confidence_engine.calculate_confidence(
        category="technical",
        evidence_collection=evidence,
        has_html=True,
    )
    assert technical_confidence == 42.5  # 85 * 0.5

    # Unknown category should use default
    unknown_confidence = confidence_engine.calculate_confidence(
        category="unknown",
        evidence_collection=evidence,
        has_html=True,
    )
    assert unknown_confidence == 35.0  # 70 * 0.5


def test_calculate_confidence_with_weak_evidence(confidence_engine: ConfidenceEngine) -> None:
    """Test confidence calculation with weak evidence."""
    evidence = EvidenceCollection()
    evidence.add_html_evidence(
        description="Weak evidence",
        selector="title",
        value="Test",
        strength=EvidenceStrength.WEAK,
    )

    confidence = confidence_engine.calculate_confidence(
        category="seo",
        evidence_collection=evidence,
        has_html=True,
    )

    # With weak evidence: (90 * 0.3) + (35 * 0.7) = 27 + 24.5 = 51.5
    assert confidence < 90.0


def test_calculate_business_impact(confidence_engine: ConfidenceEngine) -> None:
    """Test business impact calculation."""
    impact = confidence_engine.calculate_business_impact(
        category="seo",
        severity="critical",
        affects_conversion=True,
        affects_seo=True,
    )

    # Critical severity (95) * 1.2 (SEO) * 1.2 (conversion) = 136.8, capped at 100
    assert impact == 100.0


def test_calculate_business_impact_low_confidence(confidence_engine: ConfidenceEngine) -> None:
    """Test business impact with different severity."""
    impact = confidence_engine.calculate_business_impact(
        category="seo",
        severity="low",
        affects_seo=True,
    )

    # Low severity (25) * 1.15 (affects_seo) * 1.2 (SEO category) = 34.5
    assert impact == 34.5


def test_calculate_opportunity_score(confidence_engine: ConfidenceEngine) -> None:
    """Test opportunity score calculation."""
    score = confidence_engine.calculate_opportunity_score(
        confidence=80.0,
        business_impact=70.0,
        fix_difficulty="easy",
    )

    # (80 * 70 / 100) * 1.2 (easy) = 67.2
    assert score >= 60.0


def test_calculate_opportunity_score_hard_fix(confidence_engine: ConfidenceEngine) -> None:
    """Test opportunity score with hard fix."""
    score = confidence_engine.calculate_opportunity_score(
        confidence=80.0,
        business_impact=70.0,
        fix_difficulty="hard",
    )

    # (80 * 70 / 100) * 0.7 (hard) = 39.2
    assert score < 50.0
