"""Evidence models for the Evidence Intelligence Engine.

Extends the base evidence models with additional types and structures
needed for the evidence-first architecture.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from models.evidence import (
    Evidence as BaseEvidence,
)
from models.evidence import (
    EvidenceCollection as BaseEvidenceCollection,
)
from models.evidence import (
    EvidenceStrength,
    EvidenceType,
)


class EvidenceCategory(str, Enum):
    """Category of evidence for grouping and reporting."""

    HTML = "html"
    META = "meta"
    HEADING = "heading"
    SCHEMA = "schema"
    IMAGE = "image"
    LINK = "link"
    FORM = "form"
    BUTTON = "button"
    TEXT = "text"
    STRUCTURED_DATA = "structured_data"
    POLICY = "policy"
    NAVIGATION = "navigation"
    JSON_LD = "json_ld"
    PERFORMANCE = "performance"
    SECURITY = "security"
    API_RESPONSE = "api_response"


@dataclass
class Evidence(BaseEvidence):
    """Extended evidence model with additional fields for the evidence engine."""

    category: EvidenceCategory | None = None
    analyzer_source: str | None = None
    page_url: str | None = None
    timestamp: str | None = None
    merged: bool = False
    merge_sources: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        base = super().to_dict()
        base.update({
            "category": self.category.value if self.category else None,
            "analyzer_source": self.analyzer_source,
            "page_url": self.page_url,
            "timestamp": self.timestamp,
            "merged": self.merged,
            "merge_sources": self.merge_sources,
        })
        return base


@dataclass
class EvidenceCollection(BaseEvidenceCollection):
    """Extended evidence collection with validation and merging support."""

    category: str | None = None
    page_url: str | None = None
    analyzer_source: str | None = None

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
        category: EvidenceCategory | None = None,
        page_url: str | None = None,
        analyzer_source: str | None = None,
    ) -> None:
        """Add HTML element evidence.

        Args:
            description: Description of the evidence.
            selector: CSS selector.
            value: Actual value found.
            expected: Expected value.
            strength: Evidence strength.
            category: Evidence category.
            page_url: Page URL where evidence was found.
            analyzer_source: Name of the analyzer that found this.
        """
        self.add_evidence(Evidence(
            evidence_type=EvidenceType.HTML_ELEMENT,
            description=description,
            strength=strength,
            selector=selector,
            value=value,
            expected_value=expected,
            category=category or EvidenceCategory.HTML,
            page_url=page_url,
            analyzer_source=analyzer_source,
        ))

    def add_meta_evidence(
        self,
        description: str,
        meta_name: str,
        value: str,
        expected: str | None = None,
        strength: EvidenceStrength = EvidenceStrength.DEFINITIVE,
        page_url: str | None = None,
        analyzer_source: str | None = None,
    ) -> None:
        """Add meta tag evidence.

        Args:
            description: Description of the evidence.
            meta_name: Meta tag name.
            value: Actual value found.
            expected: Expected value.
            strength: Evidence strength.
            page_url: Page URL where evidence was found.
            analyzer_source: Name of the analyzer that found this.
        """
        self.add_evidence(Evidence(
            evidence_type=EvidenceType.META_TAG,
            description=description,
            strength=strength,
            selector=f'meta[name="{meta_name}"]',
            value=value,
            expected_value=expected,
            category=EvidenceCategory.META,
            page_url=page_url,
            analyzer_source=analyzer_source,
        ))

    def add_heading_evidence(
        self,
        description: str,
        heading_tag: str,
        text: str,
        strength: EvidenceStrength = EvidenceStrength.DEFINITIVE,
        page_url: str | None = None,
        analyzer_source: str | None = None,
    ) -> None:
        """Add heading evidence.

        Args:
            description: Description of the evidence.
            heading_tag: Heading tag (h1, h2, etc.).
            text: Heading text content.
            strength: Evidence strength.
            page_url: Page URL where evidence was found.
            analyzer_source: Name of the analyzer that found this.
        """
        self.add_evidence(Evidence(
            evidence_type=EvidenceType.HEADING,
            description=description,
            strength=strength,
            selector=heading_tag,
            value=text,
            category=EvidenceCategory.HEADING,
            page_url=page_url,
            analyzer_source=analyzer_source,
        ))

    def add_schema_evidence(
        self,
        description: str,
        schema_type: str,
        value: str,
        strength: EvidenceStrength = EvidenceStrength.DEFINITIVE,
        page_url: str | None = None,
        analyzer_source: str | None = None,
    ) -> None:
        """Add schema/structured data evidence.

        Args:
            description: Description of the evidence.
            schema_type: Type of schema (e.g., Product, Organization).
            value: Schema content or URL.
            strength: Evidence strength.
            page_url: Page URL where evidence was found.
            analyzer_source: Name of the analyzer that found this.
        """
        self.add_evidence(Evidence(
            evidence_type=EvidenceType.SCHEMA,
            description=description,
            strength=strength,
            selector=f'schema[type="{schema_type}"]',
            value=value,
            category=EvidenceCategory.SCHEMA,
            page_url=page_url,
            analyzer_source=analyzer_source,
        ))

    def add_image_evidence(
        self,
        description: str,
        src: str,
        alt_text: str | None = None,
        strength: EvidenceStrength = EvidenceStrength.DEFINITIVE,
        page_url: str | None = None,
        analyzer_source: str | None = None,
    ) -> None:
        """Add image evidence.

        Args:
            description: Description of the evidence.
            src: Image source URL.
            alt_text: Alt text of the image.
            strength: Evidence strength.
            page_url: Page URL where evidence was found.
            analyzer_source: Name of the analyzer that found this.
        """
        self.add_evidence(Evidence(
            evidence_type=EvidenceType.IMAGE,
            description=description,
            strength=strength,
            selector=f'img[src="{src}"]',
            value=src,
            raw_data={"alt_text": alt_text} if alt_text else None,
            category=EvidenceCategory.IMAGE,
            page_url=page_url,
            analyzer_source=analyzer_source,
        ))

    def add_link_evidence(
        self,
        description: str,
        href: str,
        link_text: str,
        is_internal: bool = True,
        strength: EvidenceStrength = EvidenceStrength.DEFINITIVE,
        page_url: str | None = None,
        analyzer_source: str | None = None,
    ) -> None:
        """Add link evidence.

        Args:
            description: Description of the evidence.
            href: Link href.
            link_text: Link text content.
            is_internal: Whether the link is internal.
            strength: Evidence strength.
            page_url: Page URL where evidence was found.
            analyzer_source: Name of the analyzer that found this.
        """
        self.add_evidence(Evidence(
            evidence_type=EvidenceType.LINK,
            description=description,
            strength=strength,
            selector=f'a[href="{href}"]',
            value=href,
            raw_data={"link_text": link_text, "is_internal": is_internal},
            category=EvidenceCategory.LINK,
            page_url=page_url,
            analyzer_source=analyzer_source,
        ))

    def add_form_evidence(
        self,
        description: str,
        form_action: str | None = None,
        form_method: str | None = None,
        strength: EvidenceStrength = EvidenceStrength.DEFINITIVE,
        page_url: str | None = None,
        analyzer_source: str | None = None,
    ) -> None:
        """Add form evidence.

        Args:
            description: Description of the evidence.
            form_action: Form action URL.
            form_method: Form method (GET/POST).
            strength: Evidence strength.
            page_url: Page URL where evidence was found.
            analyzer_source: Name of the analyzer that found this.
        """
        self.add_evidence(Evidence(
            evidence_type=EvidenceType.HTML_ELEMENT,
            description=description,
            strength=strength,
            selector="form",
            value=form_action or "",
            raw_data={"form_method": form_method} if form_method else None,
            category=EvidenceCategory.FORM,
            page_url=page_url,
            analyzer_source=analyzer_source,
        ))

    def add_button_evidence(
        self,
        description: str,
        button_text: str,
        button_type: str | None = None,
        strength: EvidenceStrength = EvidenceStrength.DEFINITIVE,
        page_url: str | None = None,
        analyzer_source: str | None = None,
    ) -> None:
        """Add button evidence.

        Args:
            description: Description of the evidence.
            button_text: Button text content.
            button_type: Button type (submit, button, etc.).
            strength: Evidence strength.
            page_url: Page URL where evidence was found.
            analyzer_source: Name of the analyzer that found this.
        """
        self.add_evidence(Evidence(
            evidence_type=EvidenceType.HTML_ELEMENT,
            description=description,
            strength=strength,
            selector="button",
            value=button_text,
            raw_data={"button_type": button_type} if button_type else None,
            category=EvidenceCategory.BUTTON,
            page_url=page_url,
            analyzer_source=analyzer_source,
        ))

    def add_text_evidence(
        self,
        description: str,
        text_content: str,
        context: str | None = None,
        strength: EvidenceStrength = EvidenceStrength.MODERATE,
        page_url: str | None = None,
        analyzer_source: str | None = None,
    ) -> None:
        """Add text content evidence.

        Args:
            description: Description of the evidence.
            text_content: The text content found.
            context: Surrounding context.
            strength: Evidence strength.
            page_url: Page URL where evidence was found.
            analyzer_source: Name of the analyzer that found this.
        """
        self.add_evidence(Evidence(
            evidence_type=EvidenceType.TEXT_CONTENT,
            description=description,
            strength=strength,
            value=text_content,
            raw_data={"context": context} if context else None,
            category=EvidenceCategory.TEXT,
            page_url=page_url,
            analyzer_source=analyzer_source,
        ))

    def add_json_ld_evidence(
        self,
        description: str,
        json_ld_type: str,
        json_data: dict[str, Any],
        strength: EvidenceStrength = EvidenceStrength.DEFINITIVE,
        page_url: str | None = None,
        analyzer_source: str | None = None,
    ) -> None:
        """Add JSON-LD structured data evidence.

        Args:
            description: Description of the evidence.
            json_ld_type: Type of JSON-LD (e.g., Product, Organization).
            json_data: The JSON-LD data.
            strength: Evidence strength.
            page_url: Page URL where evidence was found.
            analyzer_source: Name of the analyzer that found this.
        """
        self.add_evidence(Evidence(
            evidence_type=EvidenceType.JSON_LD,
            description=description,
            strength=strength,
            selector=f'script[type="application/ld+json"]',
            value=json_ld_type,
            raw_data={"json_data": json_data},
            category=EvidenceCategory.JSON_LD,
            page_url=page_url,
            analyzer_source=analyzer_source,
        ))

    def add_navigation_evidence(
        self,
        description: str,
        nav_items: list[str],
        strength: EvidenceStrength = EvidenceStrength.DEFINITIVE,
        page_url: str | None = None,
        analyzer_source: str | None = None,
    ) -> None:
        """Add navigation evidence.

        Args:
            description: Description of the evidence.
            nav_items: List of navigation items.
            strength: Evidence strength.
            page_url: Page URL where evidence was found.
            analyzer_source: Name of the analyzer that found this.
        """
        self.add_evidence(Evidence(
            evidence_type=EvidenceType.HTML_ELEMENT,
            description=description,
            strength=strength,
            selector="nav",
            value=", ".join(nav_items),
            raw_data={"nav_items": nav_items},
            category=EvidenceCategory.NAVIGATION,
            page_url=page_url,
            analyzer_source=analyzer_source,
        ))

    def add_policy_evidence(
        self,
        description: str,
        policy_type: str,
        policy_url: str,
        strength: EvidenceStrength = EvidenceStrength.DEFINITIVE,
        page_url: str | None = None,
        analyzer_source: str | None = None,
    ) -> None:
        """Add policy evidence (privacy policy, terms, etc.).

        Args:
            description: Description of the evidence.
            policy_type: Type of policy (privacy, terms, refund, etc.).
            policy_url: URL to the policy page.
            strength: Evidence strength.
            page_url: Page URL where evidence was found.
            analyzer_source: Name of the analyzer that found this.
        """
        self.add_evidence(Evidence(
            evidence_type=EvidenceType.LINK,
            description=description,
            strength=strength,
            selector=f'a[href*="{policy_type}"]',
            value=policy_url,
            category=EvidenceCategory.POLICY,
            page_url=page_url,
            analyzer_source=analyzer_source,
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
