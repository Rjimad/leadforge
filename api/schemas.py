"""Pydantic schemas for LeadForge AI API requests and responses."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field, HttpUrl, field_validator

from discovery.models import LeadStatus
from qualification.models import PainLevel, PriorityRank


# ============================================================================
# Authentication Schemas
# ============================================================================


class LoginRequest(BaseModel):
    """Login request schema."""

    email: str = Field(..., description="User email")
    password: str = Field(..., description="User password")


class LoginResponse(BaseModel):
    """Login response schema."""

    access_token: str = Field(..., description="JWT access token")
    refresh_token: str = Field(..., description="JWT refresh token")
    token_type: str = Field(default="bearer", description="Token type")
    expires_in: int = Field(..., description="Access token expiration in seconds")
    user: dict[str, Any] = Field(..., description="User profile")


class RefreshTokenRequest(BaseModel):
    """Refresh token request schema."""

    refresh_token: str = Field(..., description="Refresh token")


class RefreshTokenResponse(BaseModel):
    """Refresh token response schema."""

    access_token: str = Field(..., description="New JWT access token")
    token_type: str = Field(default="bearer", description="Token type")
    expires_in: int = Field(..., description="Access token expiration in seconds")


class UserProfile(BaseModel):
    """User profile schema."""

    id: str = Field(..., description="User ID")
    email: str = Field(..., description="User email")
    role: str = Field(..., description="User role")
    tenant_id: str | None = Field(None, description="Tenant ID")
    created_at: datetime = Field(..., description="Account creation timestamp")


# ============================================================================
# Discovery Schemas
# ============================================================================


class DiscoverRequest(BaseModel):
    """Discovery request schema."""

    provider: str = Field(..., description="Discovery provider name")
    query: str | None = Field(None, description="Search query")
    limit: int = Field(default=50, ge=1, le=500, description="Maximum results")
    apply_filters: bool = Field(default=True, description="Apply discovery filters")
    apply_deduplication: bool = Field(default=True, description="Remove duplicates")
    score_leads: bool = Field(default=True, description="Score discovered leads")


class DiscoverResponse(BaseModel):
    """Discovery response schema."""

    job_id: str = Field(..., description="Job ID for polling")
    status: str = Field(..., description="Job status")
    message: str = Field(..., description="Status message")


class LeadSummary(BaseModel):
    """Lead summary schema."""

    id: str = Field(..., description="Lead ID")
    store_name: str = Field(..., description="Store name")
    website: str = Field(..., description="Store website")
    domain: str = Field(..., description="Store domain")
    shopify_detected: bool = Field(..., description="Shopify detection status")
    shopify_confidence: float = Field(..., description="Shopify detection confidence")
    priority_score: float | None = Field(None, description="Priority score")
    status: str = Field(..., description="Lead status")
    discovered_at: datetime = Field(..., description="Discovery timestamp")


class LeadDetail(LeadSummary):
    """Lead detail schema."""

    country: str | None = Field(None, description="Country code")
    language: str | None = Field(None, description="Language")
    niche: str | None = Field(None, description="Business niche")
    currency: str | None = Field(None, description="Currency")
    contact_page: str | None = Field(None, description="Contact page URL")
    contact_email: str | None = Field(None, description="Contact email")
    contact_phone: str | None = Field(None, description="Contact phone")
    qualification_score: float | None = Field(None, description="Qualification score")
    pain_score: str | None = Field(None, description="Pain score level")
    priority_rank: str | None = Field(None, description="Priority rank (A-D)")
    buying_signals: list[dict[str, Any]] | None = Field(None, description="Detected buying signals")
    contact_readiness: float | None = Field(None, description="Contact readiness score")
    outreach_context: dict[str, Any] | None = Field(None, description="Outreach context")
    audit_summary: str | None = Field(None, description="Audit summary")
    qualified_at: datetime | None = Field(None, description="Qualification timestamp")
    raw_data: dict[str, Any] | None = Field(None, description="Raw discovery data")


# ============================================================================
# Store Schemas
# ============================================================================


class StoreSummary(BaseModel):
    """Store summary schema."""

    id: str = Field(..., description="Store ID")
    url: str = Field(..., description="Store URL")
    domain: str = Field(..., description="Store domain")
    platform: str = Field(..., description="Platform (shopify)")
    crawl_status: str = Field(..., description="Crawl status")
    analysis_status: str = Field(..., description="Analysis status")
    overall_score: float | None = Field(None, description="Overall score")
    seo_score: float | None = Field(None, description="SEO score")
    technical_score: float | None = Field(None, description="Technical score")
    performance_score: float | None = Field(None, description="Performance score")
    accessibility_score: float | None = Field(None, description="Accessibility score")
    pages_crawled: int = Field(..., description="Pages crawled")
    total_pages: int | None = Field(None, description="Total pages")
    created_at: datetime = Field(..., description="Creation timestamp")
    last_crawled_at: datetime | None = Field(None, description="Last crawl timestamp")
    last_analyzed_at: datetime | None = Field(None, description="Last analysis timestamp")


class StoreDetail(StoreSummary):
    """Store detail schema."""

    title: str | None = Field(None, description="Store title")
    description: str | None = Field(None, description="Store description")
    currency: str | None = Field(None, description="Currency")
    language: str | None = Field(None, description="Language")
    shopify_shop_name: str | None = Field(None, description="Shopify shop name")
    raw_metadata: dict[str, Any] | None = Field(None, description="Raw metadata")


# ============================================================================
# Audit Schemas
# ============================================================================


class AuditRequest(BaseModel):
    """Audit request schema."""

    store_url: str = Field(..., description="Store URL to audit")
    formats: list[str] | None = Field(None, description="Report formats to generate")
    skip_ai: bool = Field(default=False, description="Skip AI-generated content")


class AuditResponse(BaseModel):
    """Audit response schema."""

    job_id: str = Field(..., description="Job ID for polling")
    status: str = Field(..., description="Job status")
    message: str = Field(..., description="Status message")


class IssueSummary(BaseModel):
    """Issue summary schema."""

    id: str = Field(..., description="Issue ID")
    category: str = Field(..., description="Issue category")
    subcategory: str | None = Field(None, description="Issue subcategory")
    title: str = Field(..., description="Issue title")
    severity: str = Field(..., description="Issue severity")
    confidence: float = Field(..., description="Confidence score")
    opportunity_score: float = Field(..., description="Opportunity score")
    recommendation: str = Field(..., description="Recommendation")
    fix_difficulty: str | None = Field(None, description="Fix difficulty")
    estimated_effort: str | None = Field(None, description="Estimated effort")


class IssueDetail(IssueSummary):
    """Issue detail schema."""

    description: str = Field(..., description="Issue description")
    affected_element: str | None = Field(None, description="Affected element")
    affected_url: str | None = Field(None, description="Affected URL")
    evidence: str | None = Field(None, description="Evidence")
    business_impact: float = Field(..., description="Business impact score")
    is_resolved: bool = Field(..., description="Resolution status")
    created_at: datetime = Field(..., description="Creation timestamp")


class AuditSummary(BaseModel):
    """Audit summary schema."""

    store_id: str = Field(..., description="Store ID")
    total_issues: int = Field(..., description="Total issues found")
    critical_issues: int = Field(..., description="Critical issues count")
    high_issues: int = Field(..., description="High issues count")
    medium_issues: int = Field(..., description="Medium issues count")
    low_issues: int = Field(..., description="Low issues count")
    info_issues: int = Field(..., description="Info issues count")
    overall_score: float | None = Field(None, description="Overall score")
    seo_score: float | None = Field(None, description="SEO score")
    technical_score: float | None = Field(None, description="Technical score")
    performance_score: float | None = Field(None, description="Performance score")
    accessibility_score: float | None = Field(None, description="Accessibility score")


# ============================================================================
# Qualification Schemas
# ============================================================================


class QualificationRequest(BaseModel):
    """Qualification request schema."""

    store_id: str = Field(..., description="Store ID to qualify")


class QualificationResponse(BaseModel):
    """Qualification response schema."""

    lead_id: str = Field(..., description="Lead ID")
    domain: str = Field(..., description="Store domain")
    store_name: str = Field(..., description="Store name")
    qualification_score: dict[str, Any] = Field(..., description="Qualification score")
    pain_score: dict[str, Any] = Field(..., description="Pain score")
    priority: dict[str, Any] = Field(..., description="Priority assessment")
    buying_signals: list[dict[str, Any]] = Field(..., description="Buying signals")
    contact_readiness: dict[str, Any] = Field(..., description="Contact readiness")
    outreach_context: dict[str, Any] = Field(..., description="Outreach context")
    audit_summary: str = Field(..., description="Audit summary")
    qualified_at: datetime = Field(..., description="Qualification timestamp")


# ============================================================================
# Report Schemas
# ============================================================================


class ReportRequest(BaseModel):
    """Report generation request schema."""

    store_id: str = Field(..., description="Store ID")
    formats: list[str] = Field(default_factory=lambda: ["json", "markdown"], description="Report formats")


class ReportResponse(BaseModel):
    """Report response schema."""

    job_id: str = Field(..., description="Job ID for polling")
    status: str = Field(..., description="Job status")
    message: str = Field(..., description="Status message")


class ReportSummary(BaseModel):
    """Report summary schema."""

    id: str = Field(..., description="Report ID")
    store_id: str = Field(..., description="Store ID")
    title: str = Field(..., description="Report title")
    report_type: str = Field(..., description="Report type")
    format: str = Field(..., description="Report format")
    overall_score: float | None = Field(None, description="Overall score")
    total_issues: int = Field(..., description="Total issues")
    is_generated: bool = Field(..., description="Generation status")
    file_path: str | None = Field(None, description="File path")
    file_size_bytes: int | None = Field(None, description="File size")
    created_at: datetime = Field(..., description="Creation timestamp")
    generated_at: datetime | None = Field(None, description="Generation timestamp")


class ReportDetail(ReportSummary):
    """Report detail schema."""

    executive_summary: str | None = Field(None, description="Executive summary")
    business_impact: str | None = Field(None, description="Business impact")
    prioritized_recommendations: list[dict[str, Any]] | None = Field(None, description="Recommendations")
    full_audit: str | None = Field(None, description="Full audit report")
    seo_score: float | None = Field(None, description="SEO score")
    technical_score: float | None = Field(None, description="Technical score")
    performance_score: float | None = Field(None, description="Performance score")
    accessibility_score: float | None = Field(None, description="Accessibility score")
    critical_issues: int = Field(..., description="Critical issues")
    high_issues: int = Field(..., description="High issues")
    medium_issues: int = Field(..., description="Medium issues")
    low_issues: int = Field(..., description="Low issues")
    info_issues: int = Field(..., description="Info issues")
    generation_error: str | None = Field(None, description="Generation error")


# ============================================================================
# Outreach Schemas
# ============================================================================


class OutreachRequest(BaseModel):
    """Outreach generation request schema."""

    lead_id: str = Field(..., description="Lead ID")
    type: str = Field(default="email", description="Outreach type (email, linkedin)")
    recipient_name: str | None = Field(None, description="Recipient name")


class OutreachResponse(BaseModel):
    """Outreach response schema."""

    lead_id: str = Field(..., description="Lead ID")
    type: str = Field(..., description="Outreach type")
    subject: str = Field(..., description="Email subject")
    body: str = Field(..., description="Message body")
    generated_at: datetime = Field(..., description="Generation timestamp")


class OutreachUpdateRequest(BaseModel):
    """Outreach update request schema."""

    subject: str | None = Field(None, description="Updated subject")
    body: str | None = Field(None, description="Updated body")
    status: str | None = Field(None, description="Outreach status")


# ============================================================================
# Automation Schemas
# ============================================================================


class PipelineRunRequest(BaseModel):
    """Pipeline run request schema."""

    lead_ids: list[str] = Field(..., description="List of lead IDs to process")
    workflow_name: str = Field(default="default", description="Workflow name")
    resume: bool = Field(default=False, description="Resume from last checkpoint")


class PipelineRunResponse(BaseModel):
    """Pipeline run response schema."""

    job_id: str = Field(..., description="Job ID for polling")
    status: str = Field(..., description="Job status")
    message: str = Field(..., description="Status message")


class PipelineStatusResponse(BaseModel):
    """Pipeline status response schema."""

    run_id: str = Field(..., description="Run ID")
    workflow_name: str = Field(..., description="Workflow name")
    lead_id: str | None = Field(None, description="Lead ID")
    status: str = Field(..., description="Run status")
    current_step: str | None = Field(None, description="Current step")
    started_at: datetime | None = Field(None, description="Start timestamp")
    completed_at: datetime | None = Field(None, description="Completion timestamp")
    step_results: list[dict[str, Any]] = Field(default_factory=list, description="Step results")
    error: str | None = Field(None, description="Error message")
    duration_seconds: float = Field(..., description="Duration in seconds")


# ============================================================================
# Metrics Schemas
# ============================================================================


class MetricsResponse(BaseModel):
    """Metrics response schema."""

    total_stores: int = Field(..., description="Total stores analyzed")
    total_leads: int = Field(..., description="Total leads discovered")
    total_reports: int = Field(..., description="Total reports generated")
    total_issues: int = Field(..., description="Total issues found")
    avg_overall_score: float | None = Field(None, description="Average overall score")
    avg_qualification_score: float | None = Field(None, description="Average qualification score")
    stores_by_status: dict[str, int] = Field(default_factory=dict, description="Stores by status")
    leads_by_status: dict[str, int] = Field(default_factory=dict, description="Leads by status")
    issues_by_severity: dict[str, int] = Field(default_factory=dict, description="Issues by severity")
    issues_by_category: dict[str, int] = Field(default_factory=dict, description="Issues by category")
