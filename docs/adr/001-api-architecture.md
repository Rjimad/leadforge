# ADR-001: Production FastAPI Backend Architecture

## Status

**Accepted** — 2026-07-24

## Context

LeadForge AI has a mature backend engine with all core systems implemented:
Discovery Engine, Shopify Detection, Firecrawl Crawler, Analysis Orchestrator,
all Base & Shopify Analyzers, Evidence Engine, Scoring Engine, Qualification
Engine, Reporting Engine, Outreach Generation, Automation Pipeline, and
Database Models.

The system currently operates as a CLI application (Typer). To enable
multi-tenant SaaS deployment, programmatic access, and integration with
frontend clients, a production-grade REST API layer is required.

The API must:
- Expose every major LeadForge capability through REST endpoints
- Contain NO business logic — only orchestrate existing services
- Support asynchronous long-running jobs (discovery, crawling, auditing, reporting)
- Implement JWT authentication with refresh tokens
- Prepare for role-based permissions and multi-tenant SaaS
- Generate automatic OpenAPI/Swagger/ReDoc documentation
- Maintain 95%+ API test coverage

## Decision

### 1. Framework: FastAPI

**Chosen:** FastAPI

**Rationale:**
- Native async/await support matches the existing async architecture
  (crawlers, analyzers, AI clients all use async)
- Automatic OpenAPI (Swagger UI and ReDoc) generation eliminates
  documentation drift
- Pydantic v2 integration provides runtime validation and serialization
- Dependency Injection system enables clean service orchestration
- High performance (on par with NodeJS and Go) suitable for production
- Strong typing with Python type hints improves maintainability
- Large ecosystem and active community

**Alternatives considered:**
- Django REST Framework: Too heavy, synchronous by default, requires
  significant boilerplate for async support
- Flask: No native async, no built-in validation, requires many extensions
- Starlette (raw): Too low-level, would need to build too much from scratch

### 2. API Versioning Strategy

**Chosen:** URL path versioning (`/api/v1/`)

**Rationale:**
- Explicit and visible in every request
- Easy to route and cache at the infrastructure level
- Allows running multiple versions simultaneously during migrations
- Industry standard for public APIs

**Implementation:**
- All routes prefixed with `/api/v1`
- Version included in OpenAPI tags
- Future versions (`/api/v2`) can coexist during transition periods

### 3. Authentication Strategy

**Chosen:** JWT (JSON Web Tokens) with refresh tokens

**Rationale:**
- Stateless — no server-side session storage required
- Scalable across multiple API instances
- Standard for modern REST APIs
- Refresh tokens enable long-lived sessions without frequent re-authentication

**Implementation:**
- Access tokens: Short-lived (15 minutes), contain user ID and roles
- Refresh tokens: Long-lived (7 days), stored securely (httpOnly cookies
  or secure storage)
- Tokens signed with RS256 (asymmetric) for key rotation support
- Secrets loaded exclusively from environment variables

**Endpoints:**
- `POST /api/v1/auth/login` — Issue access + refresh tokens
- `POST /api/v1/auth/refresh` — Rotate refresh token, issue new access token
- `POST /api/v1/auth/logout` — Invalidate refresh token
- `GET /api/v1/auth/me` — Return current user profile

### 4. Authorization Strategy

**Chosen:** Role-Based Access Control (RBAC) with future multi-tenant support

**Rationale:**
- Prepares for SaaS multi-tenancy without redesign
- Fine-grained permission control per endpoint
- Extensible to organization-level permissions

**Implementation:**
- Roles: `admin`, `user`, `readonly`
- Permissions checked via FastAPI dependencies
- User ID and tenant ID extracted from JWT claims
- Future: tenant isolation via row-level security in database queries

### 5. Dependency Injection Approach

**Chosen:** FastAPI's built-in `Depends()` system

**Rationale:**
- Native to FastAPI, no external DI framework needed
- Enables clean separation of concerns
- Supports async dependencies
- Easy to mock in tests

**Implementation:**
- Database sessions injected via `Depends(get_db)`
- Current user injected via `Depends(get_current_user)`
- Service instances created per-request or as singletons where appropriate
- All business logic delegated to existing service classes

### 6. Error Response Format

**Chosen:** RFC 7807 Problem Details for HTTP APIs (adapted)

**Rationale:**
- Standardized error format improves client integration
- Machine-readable error codes enable programmatic handling
- Human-readable messages aid debugging

**Format:**
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Request validation failed",
    "details": [
      {"field": "store_url", "issue": "Invalid URL format"}
    ],
    "request_id": "abc-123-def",
    "timestamp": "2026-07-24T04:00:00Z"
  }
}
```

**HTTP Status Codes:**
- 400: Validation errors, bad request
- 401: Authentication required
- 403: Authorization failed
- 404: Resource not found
- 409: Conflict (duplicate resource)
- 422: Unprocessable entity (semantic errors)
- 429: Rate limit exceeded
- 500: Internal server error
- 503: Service unavailable

### 7. Pagination Strategy

**Chosen:** Cursor-based pagination with limit/offset fallback

**Rationale:**
- Cursor-based is more efficient for large datasets and prevents
  consistency issues during concurrent modifications
- Limit/offset provided as a simpler alternative for small result sets

**Implementation:**
- Query parameters: `limit` (default 20, max 100), `cursor` (opaque token)
- Response includes `next_cursor` and `has_more` fields
- Consistent ordering by `created_at` descending

**Response format:**
```json
{
  "data": [...],
  "pagination": {
    "limit": 20,
    "count": 20,
    "has_more": true,
    "next_cursor": "eyJpZCI6MTIz..."
  }
}
```

### 8. Filtering Strategy

**Chosen:** Query parameter-based filtering with a Filter Engine

**Rationale:**
- RESTful and intuitive for clients
- Reuses existing `FilterEngine` from discovery module
- Supports complex filter expressions

**Implementation:**
- Filters passed as query parameters: `?status=completed&min_score=50`
- Multiple values: `?category=seo,technical`
- Range filters: `?created_after=2026-01-01&created_before=2026-12-31`
- Boolean filters: `?shopify_detected=true`
- Filter definitions exposed in OpenAPI schema

### 9. Sorting Strategy

**Chosen:** Query parameter-based sorting with whitelist

**Rationale:**
- Simple and RESTful
- Prevents SQL injection via column whitelist
- Supports multiple sort fields

**Implementation:**
- Query parameter: `?sort=-created_at,priority_score`
- Prefix `-` for descending, no prefix for ascending
- Whitelist of allowed sort columns per endpoint
- Default sort defined per endpoint

### 10. Long-Running Job Handling

**Chosen:** Asynchronous background jobs with polling

**Rationale:**
- Discovery, crawling, auditing, and report generation can take minutes
- HTTP request/response cycle is not suitable for long operations
- Background jobs enable non-blocking API responses
- Polling is simpler than WebSockets for this use case

**Implementation:**
- Client submits job request → API returns `job_id` immediately
- Job executes in background via FastAPI `BackgroundTasks` or
  dedicated task queue (Celery/ARQ for production)
- Client polls `GET /api/v1/jobs/{job_id}` for status
- Job states: `queued`, `running`, `completed`, `failed`, `cancelled`

**Job Response:**
```json
{
  "job_id": "job-abc-123",
  "status": "running",
  "progress": 45,
  "message": "Crawling pages...",
  "created_at": "2026-07-24T04:00:00Z",
  "result_url": "/api/v1/discover/results?job_id=job-abc-123"
}
```

### 11. Background Task Handling

**Chosen:** FastAPI `BackgroundTasks` for simple jobs, ARQ for production

**Rationale:**
- FastAPI `BackgroundTasks` sufficient for MVP and development
- ARQ (async Redis Queue) provides production-grade reliability,
  retries, and monitoring
- Both integrate cleanly with existing async code

**Implementation:**
- Simple jobs: FastAPI `BackgroundTasks`
- Production: ARQ workers with Redis backend
- Job results stored in database for persistence
- Webhook notifications for job completion (future)

### 12. State Transitions

**Chosen:** Explicit state machine for jobs and leads

**Rationale:**
- Prevents invalid state transitions
- Reuses existing `LeadStateMachine` and `TaskStatus` enums
- Enables audit logging of state changes

**Job State Transitions:**
```
queued → running → completed
              → failed → (retry) → running
              → cancelled
```

**Lead State Transitions:**
```
new → discovered → verified → audited → qualified → report_generated → outreach_ready → completed
```

### 13. Idempotency Rules

**Chosen:** Idempotency keys for write operations

**Rationale:**
- Prevents duplicate submissions on network retry
- Critical for financial/reporting operations
- Industry standard (Stripe, AWS)

**Implementation:**
- Client sends `Idempotency-Key` header with POST/PUT requests
- Server stores key + response for 24 hours
- Duplicate requests return cached response
- Keys scoped to user + endpoint combination

### 14. Logging Strategy

**Chosen:** Structured JSON logging with correlation IDs

**Rationale:**
- Enables distributed tracing across services
- Machine-parseable for log aggregation (ELK, Datadog)
- Reuses existing Loguru configuration

**Implementation:**
- Every request gets a unique `X-Request-ID` (correlation ID)
- Logs include: timestamp, level, service, request_id, user_id, message
- Sensitive data (tokens, passwords) never logged
- Log levels configurable via environment

### 15. API Security Considerations

**Chosen:** Defense-in-depth approach

**Measures:**
- **CORS:** Configurable allowed origins, credentials support
- **Security Headers:** CSP, HSTS, X-Frame-Options, X-Content-Type-Options
- **Input Validation:** Pydantic models + explicit validation
- **Request Size Limits:** Max 10MB payload, configurable
- **Rate Limiting:** Token bucket algorithm per user/IP
- **SQL Injection Protection:** SQLAlchemy ORM (no raw SQL)
- **XSS Protection:** JSON responses (no HTML rendering), content-type enforcement
- **CSRF:** Not applicable for JWT APIs (no cookies for auth by default)
- **Secrets:** Loaded exclusively from environment variables, never in code

### 16. Rate Limiting Strategy

**Chosen:** Token bucket algorithm with per-user and per-IP limits

**Rationale:**
- Prevents abuse while allowing burst traffic
- Different limits for authenticated vs anonymous users
- Standard headers (`X-RateLimit-*`) for client awareness

**Implementation:**
- Authenticated users: 100 requests/minute
- Anonymous users: 20 requests/minute
- Burst allowance: 2x normal rate
- Headers: `X-RateLimit-Limit`, `X-RateLimit-Remaining`, `X-RateLimit-Reset`
- 429 response includes `Retry-After` header

### 17. Future Scalability Considerations

**Horizontal Scaling:**
- Stateless API design enables load balancing
- Database connection pooling via SQLAlchemy
- Redis for session storage, caching, and rate limiting
- Background job workers scale independently

**Data Layer:**
- Current: SQLite (development) / PostgreSQL (production)
- Future: Read replicas for reporting queries
- Connection pooling via SQLAlchemy + pgbouncer

**Caching:**
- Redis for frequently accessed data (store scores, reports)
- HTTP cache headers for static responses
- CDN for generated report files

**Monitoring:**
- Prometheus metrics for API performance
- Health checks (`/health`, `/ready`) for orchestration
- Distributed tracing with correlation IDs

**Multi-Tenancy:**
- Tenant ID in JWT claims
- Row-level security in database queries
- Tenant-scoped rate limits and quotas

## Consequences

### Positive
- Clean separation between API layer and business logic
- Reusable existing services without modification
- Production-ready security and observability
- Automatic API documentation reduces maintenance burden
- Async architecture matches existing codebase
- Prepared for multi-tenant SaaS deployment

### Negative
- Additional layer of complexity to maintain
- Requires Redis for production background jobs
- JWT token management adds authentication overhead
- Rate limiting requires shared state (Redis) in multi-instance deployments

### Risks
- Background job reliability depends on Redis availability
- JWT secret rotation requires careful coordination
- Rate limiting may need tuning based on actual usage patterns

## References

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [RFC 7807: Problem Details for HTTP APIs](https://datatracker.ietf.org/doc/html/rfc7807)
- [JWT Best Practices](https://datatracker.ietf.org/doc/html/draft-ietf-oauth-jwt-bcp-06)
- [Rate Limiting Algorithms](https://en.wikipedia.org/wiki/Token_bucket)
