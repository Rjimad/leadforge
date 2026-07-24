"""Evidence model for LeadForge AI.

Provides structured evidence for analysis findings.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class EvidenceType(str, Enum):
    """Type of evidence for a finding."""

    HTML_ELEMENT = "html_element"
    HTTP_HEADER = "http_header"
    META_TAG = "meta_tag"
    LINK = "link"
    IMAGE = "image"
    TEXT_CONTENT = "text_content"
    SCHEMA = "schema"
    PERFORMANCE = "performance"
    SECURITY = "security"
    API_RESPONSE = "api_response"
    MANUAL = "manual"
    HEADING = "heading"
    FORM = "form"
    BUTTON = "button"
    JSON_LD = "json_ld"
    POLICY = "policy"
    NAVIGATION = "navigation"
    STRUCTURED_DATA = "structured_data"


class EvidenceStrength(str, Enum):
    """Strength of evidence."""

    DEFINITIVE = "definitive"  # 100% certain
    STRONG = "strong"  # Very likely correct
    MODERATE = "moderate"  # Likely correct
    WEAK = "weak"  # Possibly correct
    INFERRED = "inferred"  # Inferred from context


@dataclass
class Evidence:
    """Represents a piece of evidence for an analysis finding."""

    evidence_type: EvidenceType
    description: str
    strength: EvidenceStrength = EvidenceStrength.MODERATE
    selector: str | None = None  # CSS selector or XPath
    value: str | None = None  # The actual value found
    expected_value: str | None = None  # What was expected
    location: str | None = None  # URL or file location
    line_number: int | None = None  # Line number if applicable
    screenshot_path: str | None = None  # Path to screenshot if available
    raw_data: dict[str, Any] | None = None  # Additional raw data

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary.

        Returns:
            Dictionary representation.
        """
        return {
            "type": self.evidence_type.value,
            "description": self.description,
            "strength": self.strength.value,
            "selector": self.selector,
            "value": self.value,
            "expected_value": self.expected_value,
            "location": self.location,
            "line_number": self.line_number,
            "screenshot_path": self.screenshot_path,
        }

    def get_confidence_contribution(self) -> float:
        """Get confidence contribution from this evidence.

        Returns:
            Confidence contribution (0-100).
        """
        strength_map = {
            EvidenceStrength.DEFINITIVE: 100.0,
            EvidenceStrength.STRONG: 85.0,
            EvidenceStrength.MODERATE: 60.0,
            EvidenceStrength.WEAK: 35.0,
            EvidenceStrength.INFERRED: 20.0,
        }
        return strength_map.get(self.strength, 50.0)


@dataclass
class EvidenceCollection:
    """Collection of evidence for a finding."""

    evidences: list[Evidence] = field(default_factory=list)

    def add_evidence(self, evidence: Evidence) -> None:
        """Add evidence to the collection.

        Args:
            evidence: Evidence to add.
        """
        self.evidences.append(evidence)

    def add_html_evidence(
        self,
        description: str,
        selector: str,
        value: str,
        expected: str | None = None,
        strength: EvidenceStrength = EvidenceStrength.DEFINITIVE,
    ) -> None:
        """Add HTML element evidence.

        Args:
            description: Description of the evidence.
            selector: CSS selector.
            value: Actual value found.
            expected: Expected value.
            strength: Evidence strength.
        """
        self.add_evidence(Evidence(
            evidence_type=EvidenceType.HTML_ELEMENT,
            description=description,
            strength=strength,
            selector=selector,
            value=value,
            expected_value=expected,
        ))

    def add_meta_evidence(
        self,
        description: str,
        meta_name: str,
        value: str,
        expected: str | None = None,
    ) -> None:
        """Add meta tag evidence.

        Args:
            description: Description of the evidence.
            meta_name: Meta tag name.
            value: Actual value found.
            expected: Expected value.
        """
        self.add_evidence(Evidence(
            evidence_type=EvidenceType.META_TAG,
            description=description,
            strength=EvidenceStrength.DEFINITIVE,
            selector=f'meta[name="{meta_name}"]',
            value=value,
            expected_value=expected,
        ))

    def calculate_confidence(self) -> float:
        """Calculate overall confidence from all evidence.

        Uses weighted average with higher weight for stronger evidence.

        Returns:
            Overall confidence score (0-100).
        """
        if not self.evidences:
            return 0.0

        total_weight = 0.0
        weighted_sum = 0.0

        strength_weights = {
            EvidenceStrength.DEFINITIVE: 4.0,
            EvidenceStrength.STRONG: 3.0,
            EvidenceStrength.MODERATE: 2.0,
            EvidenceStrength.WEAK: 1.0,
            EvidenceStrength.INFERRED: 0.5,
        }

        for evidence in self.evidences:
            weight = strength_weights.get(evidence.strength, 1.0)
            weighted_sum += evidence.get_confidence_contribution() * weight
            total_weight += weight

        if total_weight == 0:
            return 0.0

        return min(100.0, max(0.0, weighted_sum / total_weight))

    def to_list(self) -> list[dict[str, Any]]:
        """Convert to list of dictionaries.

        Returns:
            List of evidence dictionaries.
        """
        return [e.to_dict() for e in self.evidences]
