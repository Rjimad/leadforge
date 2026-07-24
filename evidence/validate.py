"""Evidence validator for LeadForge AI.

Validates evidence before issues are reported.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from evidence.models import Evidence, EvidenceCollection, EvidenceStrength


@dataclass
class ValidationResult:
    """Result of evidence validation."""

    is_valid: bool
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    adjusted_confidence: float | None = None

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return {
            "is_valid": self.is_valid,
            "errors": self.errors,
            "warnings": self.warnings,
            "adjusted_confidence": self.adjusted_confidence,
        }


class EvidenceValidator:
    """Validates evidence before issues are reported.

    Rules:
    - Every issue must contain at least one evidence item.
    - No issue may have confidence above 90 without definitive or strong evidence.
    - If evidence is weak, reduce confidence automatically.
    """

    # Maximum confidence without definitive/strong evidence
    MAX_CONFIDENCE_WITHOUT_STRONG_EVIDENCE = 90.0

    # Confidence reduction for weak evidence
    WEAK_EVIDENCE_CONFIDENCE_REDUCTION = 20.0

    # Confidence reduction for inferred evidence
    INFERRED_EVIDENCE_CONFIDENCE_REDUCTION = 40.0

    def validate_issue(
        self,
        title: str,
        description: str,
        evidence_collection: EvidenceCollection | None,
        confidence: float,
        severity: str,
    ) -> ValidationResult:
        """Validate an issue's evidence.

        Args:
            title: Issue title.
            description: Issue description.
            evidence_collection: Collection of evidence.
            confidence: Confidence score (0-100).
            severity: Issue severity.

        Returns:
            ValidationResult with validation outcome.
        """
        errors: list[str] = []
        warnings: list[str] = []
        adjusted_confidence = confidence

        # Rule 1: Every issue must contain at least one evidence item
        if not evidence_collection or not evidence_collection.evidences:
            errors.append(
                "Issue has no evidence. Every issue must contain at least one evidence item."
            )
            return ValidationResult(
                is_valid=False,
                errors=errors,
                warnings=warnings,
                adjusted_confidence=0.0,
            )

        # Rule 2: No issue may have confidence above 90 without definitive or strong evidence
        has_strong_evidence = any(
            e.strength in (EvidenceStrength.DEFINITIVE, EvidenceStrength.STRONG)
            for e in evidence_collection.evidences
        )

        if confidence > self.MAX_CONFIDENCE_WITHOUT_STRONG_EVIDENCE and not has_strong_evidence:
            warnings.append(
                f"Confidence ({confidence}) is above {self.MAX_CONFIDENCE_WITHOUT_STRONG_EVIDENCE} "
                "but no definitive or strong evidence found. Reducing confidence."
            )
            adjusted_confidence = self.MAX_CONFIDENCE_WITHOUT_STRONG_EVIDENCE

        # Rule 3: If evidence is weak, reduce confidence automatically
        has_weak_evidence = any(
            e.strength == EvidenceStrength.WEAK
            for e in evidence_collection.evidences
        )

        if has_weak_evidence:
            warnings.append(
                "Issue contains weak evidence. Confidence automatically reduced."
            )
            adjusted_confidence = max(
                0.0,
                adjusted_confidence - self.WEAK_EVIDENCE_CONFIDENCE_REDUCTION,
            )

        # Rule 4: If evidence is inferred, reduce confidence more
        has_inferred_evidence = any(
            e.strength == EvidenceStrength.INFERRED
            for e in evidence_collection.evidences
        )

        if has_inferred_evidence:
            warnings.append(
                "Issue contains inferred evidence. Confidence automatically reduced."
            )
            adjusted_confidence = max(
                0.0,
                adjusted_confidence - self.INFERRED_EVIDENCE_CONFIDENCE_REDUCTION,
            )

        # Rule 5: Validate required fields
        if not title or not title.strip():
            errors.append("Issue title is required.")

        if not description or not description.strip():
            errors.append("Issue description is required.")

        # Rule 6: Validate confidence bounds
        if confidence < 0 or confidence > 100:
            errors.append(f"Confidence must be between 0 and 100, got {confidence}.")

        # Rule 7: Validate severity
        valid_severities = {"critical", "high", "medium", "low", "info"}
        if severity not in valid_severities:
            errors.append(
                f"Invalid severity '{severity}'. Must be one of {valid_severities}."
            )

        is_valid = len(errors) == 0

        return ValidationResult(
            is_valid=is_valid,
            errors=errors,
            warnings=warnings,
            adjusted_confidence=adjusted_confidence if warnings else None,
        )

    def validate_evidence_collection(
        self,
        evidence_collection: EvidenceCollection,
    ) -> ValidationResult:
        """Validate an evidence collection.

        Args:
            evidence_collection: Collection of evidence to validate.

        Returns:
            ValidationResult with validation outcome.
        """
        errors: list[str] = []
        warnings: list[str] = []

        if not evidence_collection:
            errors.append("Evidence collection is required.")
            return ValidationResult(is_valid=False, errors=errors)

        if not evidence_collection.evidences:
            errors.append("Evidence collection must contain at least one evidence item.")
            return ValidationResult(is_valid=False, errors=errors)

        # Check for duplicate evidence
        seen_descriptions: set[str] = set()
        for evidence in evidence_collection.evidences:
            if evidence.description in seen_descriptions:
                warnings.append(
                    f"Duplicate evidence found: '{evidence.description}'"
                )
            seen_descriptions.add(evidence.description)

        # Check for missing required fields
        for evidence in evidence_collection.evidences:
            if not evidence.description:
                errors.append("Evidence item missing description.")

            if evidence.evidence_type is None:
                errors.append("Evidence item missing type.")

        is_valid = len(errors) == 0

        return ValidationResult(
            is_valid=is_valid,
            errors=errors,
            warnings=warnings,
        )

    def validate_and_adjust(
        self,
        title: str,
        description: str,
        evidence_collection: EvidenceCollection | None,
        confidence: float,
        severity: str,
    ) -> tuple[ValidationResult, float]:
        """Validate an issue and return adjusted confidence.

        Args:
            title: Issue title.
            description: Issue description.
            evidence_collection: Collection of evidence.
            confidence: Confidence score (0-100).
            severity: Issue severity.

        Returns:
            Tuple of (ValidationResult, adjusted_confidence).
        """
        result = self.validate_issue(
            title=title,
            description=description,
            evidence_collection=evidence_collection,
            confidence=confidence,
            severity=severity,
        )

        adjusted = result.adjusted_confidence if result.adjusted_confidence is not None else confidence

        return result, adjusted
