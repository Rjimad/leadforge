"""Tests for Evidence model."""

from __future__ import annotations

import pytest

from models.evidence import Evidence, EvidenceCollection, EvidenceStrength, EvidenceType


def test_evidence_creation() -> None:
    """Test creating an Evidence instance."""
    evidence = Evidence(
        evidence_type=EvidenceType.HTML_ELEMENT,
        description="Test evidence",
        strength=EvidenceStrength.DEFINITIVE,
        selector="h1",
        value="Test",
    )

    assert evidence.evidence_type == EvidenceType.HTML_ELEMENT
    assert evidence.description == "Test evidence"
    assert evidence.strength == EvidenceStrength.DEFINITIVE
    assert evidence.selector == "h1"
    assert evidence.value == "Test"


def test_evidence_to_dict() -> None:
    """Test Evidence to_dict method."""
    evidence = Evidence(
        evidence_type=EvidenceType.META_TAG,
        description="Meta evidence",
        strength=EvidenceStrength.STRONG,
        selector='meta[name="description"]',
        value="Test description",
        expected_value="Expected description",
    )

    result = evidence.to_dict()

    assert result["type"] == "meta_tag"  # Key is "type" not "evidence_type"
    assert result["description"] == "Meta evidence"
    assert result["strength"] == "strong"
    assert result["selector"] == 'meta[name="description"]'
    assert result["value"] == "Test description"
    assert result["expected_value"] == "Expected description"


def test_evidence_get_confidence_contribution() -> None:
    """Test Evidence get_confidence_contribution method."""
    definitive = Evidence(
        evidence_type=EvidenceType.HTML_ELEMENT,
        description="Definitive evidence",
        strength=EvidenceStrength.DEFINITIVE,
    )
    assert definitive.get_confidence_contribution() == 100.0

    strong = Evidence(
        evidence_type=EvidenceType.HTML_ELEMENT,
        description="Strong evidence",
        strength=EvidenceStrength.STRONG,
    )
    assert strong.get_confidence_contribution() == 85.0

    moderate = Evidence(
        evidence_type=EvidenceType.HTML_ELEMENT,
        description="Moderate evidence",
        strength=EvidenceStrength.MODERATE,
    )
    assert moderate.get_confidence_contribution() == 60.0

    weak = Evidence(
        evidence_type=EvidenceType.HTML_ELEMENT,
        description="Weak evidence",
        strength=EvidenceStrength.WEAK,
    )
    assert weak.get_confidence_contribution() == 35.0

    inferred = Evidence(
        evidence_type=EvidenceType.HTML_ELEMENT,
        description="Inferred evidence",
        strength=EvidenceStrength.INFERRED,
    )
    assert inferred.get_confidence_contribution() == 20.0


def test_evidence_collection_add_evidence() -> None:
    """Test adding evidence to EvidenceCollection."""
    collection = EvidenceCollection()
    evidence = Evidence(
        evidence_type=EvidenceType.HTML_ELEMENT,
        description="Test evidence",
        strength=EvidenceStrength.DEFINITIVE,
    )

    collection.add_evidence(evidence)

    assert len(collection.evidences) == 1
    assert collection.evidences[0] == evidence


def test_evidence_collection_add_html_evidence() -> None:
    """Test adding HTML evidence via convenience method."""
    collection = EvidenceCollection()

    collection.add_html_evidence(
        description="Title found",
        selector="title",
        value="Test Title",
        strength=EvidenceStrength.DEFINITIVE,
    )

    assert len(collection.evidences) == 1
    assert collection.evidences[0].evidence_type == EvidenceType.HTML_ELEMENT
    assert collection.evidences[0].description == "Title found"
    assert collection.evidences[0].selector == "title"
    assert collection.evidences[0].value == "Test Title"


def test_evidence_collection_add_meta_evidence() -> None:
    """Test adding meta evidence via convenience method."""
    collection = EvidenceCollection()

    collection.add_meta_evidence(
        description="Meta description found",
        meta_name="description",
        value="Test description",
    )

    assert len(collection.evidences) == 1
    assert collection.evidences[0].evidence_type == EvidenceType.META_TAG
    assert collection.evidences[0].description == "Meta description found"
    assert collection.evidences[0].selector == 'meta[name="description"]'
    assert collection.evidences[0].value == "Test description"


def test_evidence_collection_calculate_confidence() -> None:
    """Test EvidenceCollection calculate_confidence method."""
    collection = EvidenceCollection()

    # Empty collection should return 0
    assert collection.calculate_confidence() == 0.0

    # Add definitive evidence (weight 4.0)
    collection.add_html_evidence(
        description="Definitive evidence",
        selector="h1",
        value="Test",
        strength=EvidenceStrength.DEFINITIVE,
    )
    # (100 * 4.0) / 4.0 = 100.0
    assert collection.calculate_confidence() == 100.0

    # Add moderate evidence (weight 2.0)
    collection.add_html_evidence(
        description="Moderate evidence",
        selector="h2",
        value="Test",
        strength=EvidenceStrength.MODERATE,
    )
    # (100 * 4.0 + 60 * 2.0) / (4.0 + 2.0) = 520 / 6.0 = 86.67
    expected = (100.0 * 4.0 + 60.0 * 2.0) / (4.0 + 2.0)
    assert abs(collection.calculate_confidence() - expected) < 0.01


def test_evidence_collection_to_list() -> None:
    """Test EvidenceCollection to_list method."""
    collection = EvidenceCollection()
    collection.add_html_evidence(
        description="Test evidence",
        selector="h1",
        value="Test",
    )

    result = collection.to_list()

    assert isinstance(result, list)
    assert len(result) == 1
    assert result[0]["description"] == "Test evidence"
