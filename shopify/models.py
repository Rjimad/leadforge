"""Shopify-specific data models.

Pydantic models for Shopify analysis results.
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class ThemeInfo(BaseModel):
    """Theme information model."""

    name: str | None = None
    version: str | None = None
    is_os_2_0: bool = False
    os_2_0_indicators: list[str] = Field(default_factory=list)
    confidence: float = 0.0
    evidence: list[str] = Field(default_factory=list)


class AppInfo(BaseModel):
    """Detected app information model."""

    name: str
    category: str
    confidence: float
    evidence: list[str] = Field(default_factory=list)


class CapabilityInfo(BaseModel):
    """Theme capability model."""

    capability: str
    is_supported: bool
    confidence: float
    implementation_quality: str = "unknown"


class ShopifyScoresModel(BaseModel):
    """Shopify scores model."""

    seo_score: float = 0.0
    conversion_score: float = 0.0
    trust_score: float = 0.0
    content_score: float = 0.0
    catalog_score: float = 0.0
    ux_score: float = 0.0
    technical_score: float = 0.0
    overall_opportunity_score: float = 0.0
    score_explanations: dict[str, str] = Field(default_factory=dict)


class ShopifyAuditReport(BaseModel):
    """Shopify audit report model."""

    store_info: dict[str, Any] = Field(default_factory=dict)
    executive_summary: dict[str, Any] = Field(default_factory=dict)
    store_strengths: list[str] = Field(default_factory=list)
    verified_issues: list[dict[str, Any]] = Field(default_factory=list)
    verified_opportunities: list[dict[str, Any]] = Field(default_factory=list)
    quick_wins: list[dict[str, Any]] = Field(default_factory=list)
    high_impact_improvements: list[dict[str, Any]] = Field(default_factory=list)
    priority_matrix: dict[str, list[dict[str, Any]]] = Field(default_factory=dict)
    scores: ShopifyScoresModel = Field(default_factory=ShopifyScoresModel)
    theme_info: ThemeInfo = Field(default_factory=ThemeInfo)
    detected_apps: list[AppInfo] = Field(default_factory=list)
    recommendations_summary: list[str] = Field(default_factory=list)
