"""Models for the Lead Discovery Engine."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any


class LeadStatus(str, Enum):
    """Status of a discovered lead."""

    NEW = "new"
    QUALIFIED = "qualified"
    AUDITED = "audited"
    CONTACTED = "contacted"
    CONVERTED = "converted"
    REJECTED = "rejected"


@dataclass
class ShopifyDetectionEvidence:
    """Evidence for Shopify detection."""

    indicator: str
    confidence: float
    details: str | None = None


@dataclass
class DetectionResult:
    """Result of Shopify detection."""

    detected: bool
    confidence: float
    evidence: list[ShopifyDetectionEvidence] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return {
            "detected": self.detected,
            "confidence": self.confidence,
            "evidence": [
                {
                    "indicator": e.indicator,
                    "confidence": e.confidence,
                    "details": e.details,
                }
                for e in self.evidence
            ],
        }


@dataclass
class PriorityScore:
    """Priority score for a lead."""

    score: float
    reasoning: list[str] = field(default_factory=list)
    confidence: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return {
            "score": self.score,
            "reasoning": self.reasoning,
            "confidence": self.confidence,
        }


@dataclass
class Lead:
    """Represents a discovered lead."""

    store_name: str
    website: str
    country: str | None = None
    language: str | None = None
    niche: str | None = None
    currency: str | None = None
    shopify_detected: bool = False
    shopify_confidence: float = 0.0
    contact_page: str | None = None
    priority_score: PriorityScore | None = None
    discovery_source: str = "unknown"
    discovered_at: datetime = field(default_factory=datetime.now)
    status: LeadStatus = LeadStatus.NEW
    id: str | None = None
    detection_evidence: list[ShopifyDetectionEvidence] = field(default_factory=list)
    raw_data: dict[str, Any] | None = None

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "store_name": self.store_name,
            "website": self.website,
            "country": self.country,
            "language": self.language,
            "niche": self.niche,
            "currency": self.currency,
            "shopify_detected": self.shopify_detected,
            "shopify_confidence": self.shopify_confidence,
            "contact_page": self.contact_page,
            "priority_score": self.priority_score.to_dict() if self.priority_score else None,
            "discovery_source": self.discovery_source,
            "discovered_at": self.discovered_at.isoformat() if self.discovered_at else None,
            "status": self.status.value,
            "detection_evidence": [
                {
                    "indicator": e.indicator,
                    "confidence": e.confidence,
                    "details": e.details,
                }
                for e in self.detection_evidence
            ],
        }
