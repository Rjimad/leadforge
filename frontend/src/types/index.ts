// User types
export interface User {
  id: string
  email: string
  role: string
  tenant_id: string | null
  created_at: string
}

export interface LoginRequest {
  email: string
  password: string
}

export interface LoginResponse {
  access_token: string
  refresh_token: string
  token_type: string
  expires_in: number
  user: User
}

export interface RefreshTokenRequest {
  refresh_token: string
}

export interface RefreshTokenResponse {
  access_token: string
  token_type: string
  expires_in: number
}

// Lead types
export interface Lead {
  id: string
  store_name: string
  website: string
  domain: string
  shopify_detected: boolean
  shopify_confidence: number
  priority_score: number | null
  status: string
  discovered_at: string
  country: string | null
  language: string | null
  niche: string | null
  currency: string | null
  contact_page: string | null
  contact_email: string | null
  contact_phone: string | null
  qualification_score: number | null
  pain_score: string | null
  priority_rank: string | null
  buying_signals: any[] | null
  contact_readiness: number | null
  outreach_context: any | null
  audit_summary: string | null
  qualified_at: string | null
  raw_data: any | null
}

export interface LeadSummary {
  id: string
  store_name: string
  website: string
  domain: string
  shopify_detected: boolean
  shopify_confidence: number
  priority_score: number | null
  status: string
  discovered_at: string
}

export interface LeadDetail extends LeadSummary {
  country: string | null
  language: string | null
  niche: string | null
  currency: string | null
  contact_page: string | null
  contact_email: string | null
  contact_phone: string | null
  qualification_score: number | null
  pain_score: string | null
  priority_rank: string | null
  buying_signals: any[] | null
  contact_readiness: number | null
  outreach_context: any | null
  audit_summary: string | null
  qualified_at: string | null
  raw_data: any | null
}

// Store types
export interface Store {
  id: string
  url: string
  domain: string
  platform: string
  crawl_status: string
  analysis_status: string
  overall_score: number | null
  seo_score: number | null
  technical_score: number | null
  performance_score: number | null
  accessibility_score: number | null
  pages_crawled: number
  total_pages: number | null
  created_at: string
  last_crawled_at: string | null
  last_analyzed_at: string | null
  title: string | null
  description: string | null
  currency: string | null
  language: string | null
  shopify_shop_name: string | null
  raw_metadata: any | null
}

export interface StoreSummary {
  id: string
  url: string
  domain: string
  platform: string
  crawl_status: string
  analysis_status: string
  overall_score: number | null
  seo_score: number | null
  technical_score: number | null
  performance_score: number | null
  accessibility_score: number | null
  pages_crawled: number
  total_pages: number | null
  created_at: string
  last_crawled_at: string | null
  last_analyzed_at: string | null
}

export interface StoreDetail extends StoreSummary {
  title: string | null
  description: string | null
  currency: string | null
  language: string | null
  shopify_shop_name: string | null
  raw_metadata: any | null
}

// Audit types
export interface Issue {
  id: string
  category: string
  subcategory: string | null
  title: string
  severity: string
  confidence: number
  opportunity_score: number
  recommendation: string
  fix_difficulty: string | null
  estimated_effort: string | null
  description: string
  affected_element: string | null
  affected_url: string | null
  evidence: string | null
  business_impact: number
  is_resolved: boolean
  created_at: string
}

export interface IssueSummary {
  id: string
  category: string
  subcategory: string | null
  title: string
  severity: string
  confidence: number
  opportunity_score: number
  recommendation: string
  fix_difficulty: string | null
  estimated_effort: string | null
}

export interface IssueDetail extends IssueSummary {
  description: string
  affected_element: string | null
  affected_url: string | null
  evidence: string | null
  business_impact: number
  is_resolved: boolean
  created_at: string
}

export interface AuditSummary {
  store_id: string
  total_issues: number
  critical_issues: number
  high_issues: number
  medium_issues: number
  low_issues: number
  info_issues: number
  overall_score: number | null
  seo_score: number | null
  technical_score: number | null
  performance_score: number | null
  accessibility_score: number | null
}

export interface Evidence {
  id: string
  title: string
  source: string
  content: string
  type: string
  category: string
  url: string | null
}

export interface BuyingSignal {
  title: string
  type: string
  description: string
  confidence: number
}

export interface PainPoint {
  title: string
  severity: string
  description: string
}

// Report types
export interface Report {
  id: string
  store_id: string
  title: string
  report_type: string
  format: string
  overall_score: number | null
  total_issues: number
  is_generated: boolean
  file_path: string | null
  file_size_bytes: number | null
  created_at: string
  generated_at: string | null
  executive_summary: string | null
  business_impact: string | null
  prioritized_recommendations: any[] | null
  full_audit: string | null
  seo_score: number | null
  technical_score: number | null
  performance_score: number | null
  accessibility_score: number | null
  critical_issues: number
  high_issues: number
  medium_issues: number
  low_issues: number
  info_issues: number
  generation_error: string | null
}

export interface ReportSummary {
  id: string
  store_id: string
  title: string
  report_type: string
  format: string
  overall_score: number | null
  total_issues: number
  is_generated: boolean
  file_path: string | null
  file_size_bytes: number | null
  created_at: string
  generated_at: string | null
}

export interface ReportDetail extends ReportSummary {
  executive_summary: string | null
  business_impact: string | null
  prioritized_recommendations: any[] | null
  full_audit: string | null
  seo_score: number | null
  technical_score: number | null
  performance_score: number | null
  accessibility_score: number | null
  critical_issues: number
  high_issues: number
  medium_issues: number
  low_issues: number
  info_issues: number
  generation_error: string | null
}

// Outreach types
export interface Outreach {
  lead_id: string
  type: string
  subject: string
  body: string
  generated_at: string
}

export interface OutreachRequest {
  lead_id: string
  type: string
  recipient_name: string | null
}

export interface OutreachUpdateRequest {
  subject: string | null
  body: string | null
  status: string | null
}

// Qualification types
export interface QualificationResponse {
  lead_id: string
  domain: string
  store_name: string
  qualification_score: any
  pain_score: any
  priority: any
  buying_signals: any[]
  contact_readiness: any
  outreach_context: any
  audit_summary: string
  qualified_at: string
}

// Job types
export interface Job {
  job_id: string
  type: string
  status: string
  progress: number
  message: string | null
  params: any
  result: any
  error: string | null
  created_at: string
  completed_at: string | null
}

// Pipeline types
export interface PipelineRun {
  run_id: string
  workflow_name: string
  lead_id: string | null
  status: string
  current_step: string | null
  started_at: string | null
  completed_at: string | null
  step_results: any[]
  error: string | null
  duration_seconds: number
}

export interface PipelineStatusResponse {
  run_id: string
  workflow_name: string
  lead_id: string | null
  status: string
  current_step: string | null
  started_at: string | null
  completed_at: string | null
  step_results: any[]
  error: string | null
  duration_seconds: number
}

// Metrics types
export interface MetricsResponse {
  total_stores: number
  total_leads: number
  total_reports: number
  total_issues: number
  avg_overall_score: number | null
  avg_qualification_score: number | null
  stores_by_status: Record<string, number>
  leads_by_status: Record<string, number>
  issues_by_severity: Record<string, number>
  issues_by_category: Record<string, number>
}

// Health types
export interface HealthResponse {
  status: string
  version: string
  timestamp: string
  checks: Record<string, string>
}

export interface ReadinessResponse {
  ready: boolean
  checks: Record<string, string>
}

// Pagination types
export interface PaginationMeta {
  limit: number
  count: number
  has_more: boolean
  next_cursor: string | null
}

export interface PaginatedResponse<T> {
  data: T[]
  pagination: PaginationMeta
}

// API Response types
export interface ErrorResponse {
  error: {
    code: string
    message: string
    details: any[]
    request_id?: string
    timestamp?: string
  }
}

export interface SuccessResponse<T> {
  data: T
  message?: string
}

export interface JobResponse {
  job_id: string
  status: string
  progress: number | null
  message: string | null
  result_url: string | null
  created_at: string
  completed_at: string | null
}

// Filter types
export interface StoreFilters {
  status?: string
  min_score?: number
  max_score?: number
  platform?: string
  shopify_detected?: boolean
  created_after?: string
  created_before?: string
}

export interface LeadFilters {
  status?: string
  min_priority_score?: number
  max_priority_score?: number
  shopify_detected?: boolean
  audited?: boolean
  contacted?: boolean
  country?: string
  niche?: string
  created_after?: string
  created_before?: string
}

export interface IssueFilters {
  category?: string
  severity?: string
  min_opportunity_score?: number
  max_opportunity_score?: number
  analyzer?: string
  is_resolved?: boolean
  created_after?: string
  created_before?: string
}

export interface ReportFilters {
  report_type?: string
  format?: string
  is_generated?: boolean
  created_after?: string
  created_before?: string
}

// Discovery types
export interface DiscoverRequest {
  provider: string
  query?: string
  limit: number
  apply_filters: boolean
  apply_deduplication: boolean
  score_leads: boolean
}

export interface DiscoverResponse {
  job_id: string
  status: string
  message: string
}

export interface DiscoveryJob {
  job_id: string
  type: string
  status: string
  progress: number
  message: string | null
  result: any
  error: string | null
  created_at: string
  completed_at: string | null
}

export interface DiscoveryResult {
  leads: LeadSummary[]
  total: number
  provider: string
}

// Audit types
export interface AuditRequest {
  store_url: string
  formats?: string[]
  skip_ai: boolean
}

export interface AuditResponse {
  job_id: string
  status: string
  message: string
}

export interface AuditJob {
  job_id: string
  type: string
  status: string
  progress: number
  message: string | null
  result: any
  error: string | null
  created_at: string
  completed_at: string | null
}

// Report types
export interface ReportRequest {
  store_id: string
  formats: string[]
}

export interface ReportResponse {
  job_id: string
  status: string
  message: string
}

export interface ReportJob {
  job_id: string
  type: string
  status: string
  progress: number
  message: string | null
  result: any
  error: string | null
  created_at: string
  completed_at: string | null
}

// Qualification types
export interface QualificationRequest {
  store_id: string
}

export interface Qualification {
  lead_id: string
  domain: string
  store_name: string
  qualification_score: any
  pain_score: any
  priority: any
  buying_signals: any[]
  contact_readiness: any
  outreach_context: any
  audit_summary: string
  qualified_at: string
}

// Notification types
export interface Notification {
  id: string
  type: string
  title: string
  message: string
  read: boolean
  created_at: string
}

// Campaign types
export interface Campaign {
  id: string
  name: string
  status: string
  created_at: string
}

export interface Workflow {
  id: string
  name: string
  steps: any[]
}

// Log types
export interface LogEntry {
  id: string
  level: string
  message: string
  source: string
  created_at: string
}

// Automation types
export interface PipelineRunRequest {
  lead_ids: string[]
  workflow_name: string
  resume: boolean
}

export interface PipelineRunResponse {
  job_id: string
  status: string
  message: string
}
