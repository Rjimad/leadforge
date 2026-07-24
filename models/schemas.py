"""Structured output schemas for LeadForge AI.

Pydantic models for structured Gemini outputs.
"""

from __future__ import annotations

from typing import Any, List, Optional

from pydantic import BaseModel, Field


class EvidenceSchema(BaseModel):
    """Schema for evidence in structured output."""

    type: str = Field(..., description="Type of evidence (html_element, meta_tag, etc.)")
    description: str = Field(..., description="Description of the evidence")
    strength: str = Field(..., description="Strength of evidence (definitive, strong, moderate, weak)")
    selector: Optional[str] = Field(None, description="CSS selector or XPath")
    value: Optional[str] = Field(None, description="Actual value found")
    expected: Optional[str] = Field(None, description="Expected value")


class AnalyzerFindingSchema(BaseModel):
    """Schema for a single analyzer finding."""

    category: str = Field(..., description="Analysis category (seo, technical, etc.)")
    subcategory: str = Field(..., description="Issue subcategory")
    title: str = Field(..., description="Issue title")
    description: str = Field(..., description="Detailed description")
    severity: str = Field(..., description="Issue severity (critical, high, medium, low, info)")
    confidence: float = Field(..., description="Confidence score (0-100)", ge=0, le=100)
    business_impact: float = Field(..., description="Business impact score (0-100)", ge=0, le=100)
    opportunity_score: float = Field(..., description="Opportunity score (0-100)", ge=0, le=100)
    recommendation: str = Field(..., description="Recommended fix")
    fix_difficulty: str = Field(..., description="Estimated fix difficulty (easy, medium, hard)")
    estimated_effort: str = Field(..., description="Estimated effort (minutes, hours, days)")
    affected_element: Optional[str] = Field(None, description="Affected HTML element")
    affected_url: Optional[str] = Field(None, description="Affected URL")
    evidence: List[EvidenceSchema] = Field(default_factory=list, description="Supporting evidence")


class PageAnalysisSchema(BaseModel):
    """Schema for page analysis results."""

    page_url: str = Field(..., description="URL of the analyzed page")
    page_type: str = Field(..., description="Type of page (homepage, product, etc.)")
    findings: List[AnalyzerFindingSchema] = Field(default_factory=list, description="Analysis findings")
    summary: str = Field(..., description="Brief summary of page analysis")
    overall_score: float = Field(..., description="Overall page score (0-100)", ge=0, le=100)


class StoreAnalysisSchema(BaseModel):
    """Schema for complete store analysis."""

    store_url: str = Field(..., description="Store URL")
    domain: str = Field(..., description="Store domain")
    pages_analyzed: int = Field(..., description="Number of pages analyzed")
    total_pages: int = Field(..., description="Total pages found")
    findings: List[AnalyzerFindingSchema] = Field(default_factory=list, description="All findings")
    category_scores: dict[str, float] = Field(default_factory=dict, description="Scores by category")
    overall_score: float = Field(..., description="Overall store score (0-100)", ge=0, le=100)
    summary: str = Field(..., description="Executive summary of analysis")
    priority_actions: List[str] = Field(default_factory=list, description="Priority actions to take")


class ExecutiveSummarySchema(BaseModel):
    """Schema for AI-generated executive summary."""

    summary: str = Field(..., description="Executive summary text")
    key_strengths: List[str] = Field(default_factory=list, description="Key strengths identified")
    key_weaknesses: List[str] = Field(default_factory=list, description="Key weaknesses identified")
    priority_actions: List[str] = Field(default_factory=list, description="Priority actions")
    estimated_roi: str = Field(..., description="Estimated ROI of fixes")
    timeline: str = Field(..., description="Recommended timeline for fixes")


class OutreachEmailSchema(BaseModel):
    """Schema for AI-generated outreach email."""

    subject: str = Field(..., description="Email subject line")
    greeting: str = Field(..., description="Email greeting")
    body: str = Field(..., description="Email body")
    call_to_action: str = Field(..., description="Call to action")
    signature: str = Field(..., description="Email signature")


class LinkedInMessageSchema(BaseModel):
    """Schema for AI-generated LinkedIn message."""

    subject: str = Field(..., description="Message subject")
    body: str = Field(..., description="Message body")
    connection_request: Optional[str] = Field(None, description="Connection request text (if applicable)")


class AuditReportSchema(BaseModel):
    """Schema for AI-generated audit report."""

    title: str = Field(..., description="Report title")
    introduction: str = Field(..., description="Report introduction")
    methodology: str = Field(..., description="Analysis methodology")
    findings_summary: str = Field(..., description="Summary of findings")
    detailed_findings: List[AnalyzerFindingSchema] = Field(default_factory=list, description="Detailed findings")
    recommendations: List[str] = Field(default_factory=list, description="Recommendations")
    conclusion: str = Field(..., description="Report conclusion")
