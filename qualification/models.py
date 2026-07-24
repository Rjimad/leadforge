"""Models for the Lead Qualification & Outreach Intelligence module."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class PainLevel(str, Enum):
    """Pain score levels."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class PriorityRank(str, Enum):
    """Priority ranking for leads."""

    A = "A"  # Highest priority
    B = "B"  # High priority
    C = "C"  # Medium priority
    D = "D"  # Low priority


@dataclass
class BuyingSignal:
    """Detected buying signal for a lead."""

    signal_type: str
    description: str
    evidence: str
    confidence: float
    business_impact: float
    raw_data: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return {
            "signal_type": self.signal_type,
            "description": self.description,
            "evidence": self.evidence,
            "confidence": self.confidence,
            "business_impact": self.business_impact,
            "raw_data": self.raw_data,
        }


@dataclass
class QualificationComponent:
    """Individual component of the qualification score."""

    name: str
    score: float
    max_score: float
    explanation: str
    evidence: list[str] = field(default_factory=list)

    @property
    def percentage(self) -> float:
        """Get percentage of max score."""
        if self.max_score == 0:
            return 0.0
        return (self.score / self.max_score) * 100

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return {
            "name": self.name,
            "score": self.score,
            "max_score": self.max_score,
            "percentage": self.percentage,
            "explanation": self.explanation,
            "evidence": self.evidence,
        }


@dataclass
class QualificationScore:
    """Overall qualification score for a lead."""

    overall_score: float
    components: list[QualificationComponent]
    audit_opportunity_score: float
    high_impact_issues_count: int
    quick_wins_count: int
    technical_quality: float
    seo_quality: float
    cro_quality: float
    trust_signals: float
    store_completeness: float
    theme_modernity: float
    recently_updated: bool
    explanation: str

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return {
            "overall_score": self.overall_score,
            "components": [c.to_dict() for c in self.components],
            "audit_opportunity_score": self.audit_opportunity_score,
            "high_impact_issues_count": self.high_impact_issues_count,
            "quick_wins_count": self.quick_wins_count,
            "technical_quality": self.technical_quality,
            "seo_quality": self.seo_quality,
            "cro_quality": self.cro_quality,
            "trust_signals": self.trust_signals,
            "store_completeness": self.store_completeness,
            "theme_modernity": self.theme_modernity,
            "recently_updated": self.recently_updated,
            "explanation": self.explanation,
        }


@dataclass
class PainScore:
    """Pain score assessment for a lead."""

    level: PainLevel
    reasoning: str
    evidence: list[str] = field(default_factory=list)
    estimated_value: str = ""

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return {
            "level": self.level.value,
            "reasoning": self.reasoning,
            "evidence": self.evidence,
            "estimated_value": self.estimated_value,
        }


@dataclass
class PriorityAssessment:
    """Priority assessment for a lead."""

    rank: PriorityRank
    score: float
    why_worth_contacting: str
    first_talking_point: str
    recommended_audit_section: str
    reasoning: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return {
            "rank": self.rank.value,
            "score": self.score,
            "why_worth_contacting": self.why_worth_contacting,
            "first_talking_point": self.first_talking_point,
            "recommended_audit_section": self.recommended_audit_section,
            "reasoning": self.reasoning,
        }


@dataclass
class OutreachContext:
    """Outreach context for a lead."""

    top_issues: list[dict[str, Any]]
    top_strengths: list[dict[str, Any]]
    best_opening_sentence: str
    best_value_proposition: str
    suggested_subject_lines: list[str]
    recommended_follow_up_angle: str
    raw_data: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return {
            "top_issues": self.top_issues,
            "top_strengths": self.top_strengths,
            "best_opening_sentence": self.best_opening_sentence,
            "best_value_proposition": self.best_value_proposition,
            "suggested_subject_lines": self.suggested_subject_lines,
            "recommended_follow_up_angle": self.recommended_follow_up_angle,
            "raw_data": self.raw_data,
        }


@dataclass
class ContactReadiness:
    """Contact readiness assessment."""

    has_contact_page: bool
    has_email: bool
    has_phone: bool
    has_social_links: bool
    readiness_score: float
    recommended_channel: str
    notes: str = ""

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return {
            "has_contact_page": self.has_contact_page,
            "has_email": self.has_email,
            "has_phone": self.has_phone,
            "has_social_links": self.has_social_links,
            "readiness_score": self.readiness_score,
            "recommended_channel": self.recommended_channel,
            "notes": self.notes,
        }


@dataclass
class QualifiedLead:
    """Fully qualified lead with all assessment data."""

    lead_id: str
    domain: str
    store_name: str
    qualification_score: QualificationScore
    pain_score: PainScore
    priority: PriorityAssessment
    buying_signals: list[BuyingSignal]
    contact_readiness: ContactReadiness
    outreach_context: OutreachContext
    audit_summary: str
    qualified_at: str = ""
    raw_data: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return {
            "lead_id": self.lead_id,
            "domain": self.domain,
            "store_name": self.store_name,
            "qualification_score": self.qualification_score.to_dict(),
            "pain_score": self.pain_score.to_dict(),
            "priority": self.priority.to_dict(),
            "buying_signals": [s.to_dict() for s in self.buying_signals],
            "contact_readiness": self.contact_readiness.to_dict(),
            "outreach_context": self.outreach_context.to_dict(),
            "audit_summary": self.audit_summary,
            "qualified_at": self.qualified_at,
            "raw_data": self.raw_data,
        }
