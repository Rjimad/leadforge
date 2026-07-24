"""Qualification router for LeadForge AI API."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy import desc
from sqlalchemy.orm import Session

from api.dependencies import get_database, get_current_user, get_qualification_engine
from api.responses import SuccessResponse
from api.schemas import QualificationRequest, QualificationResponse
from api.versioning import VersionedAPIRoute
from database.models.lead import Lead

router = APIRouter(prefix="/qualify", tags=["Qualification"], route_class=VersionedAPIRoute)


def _run_qualification_job(job_id: str, engine: Any, request: QualificationRequest) -> None:
    """Run qualification job in background.

    Args:
        job_id: Job ID.
        engine: Qualification engine instance.
        request: Qualification request.
    """
    import asyncio

    job = _JOBS.get(job_id)
    if not job:
        return

    try:
        job["status"] = "running"
        job["message"] = "Starting qualification..."
        job["progress"] = 10

        # Get store data (simplified for demo)
        store_data = {
            "id": request.store_id,
            "url": f"https://store-{request.store_id}.myshopify.com",
            "domain": f"store-{request.store_id}.myshopify.com",
            "overall_score": 75.0,
            "seo_score": 70.0,
            "technical_score": 80.0,
            "performance_score": 65.0,
            "accessibility_score": 85.0,
        }

        # Get issues (simplified for demo)
        issues = [
            {
                "title": "Missing meta description",
                "description": "Page lacks meta description",
                "severity": "medium",
                "opportunity_score": 45.0,
                "category": "seo",
            },
            {
                "title": "Slow page load",
                "description": "Page load time exceeds 3 seconds",
                "severity": "high",
                "opportunity_score": 65.0,
                "category": "performance",
            },
        ]

        # Run qualification
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            qualified_lead = loop.run_until_complete(
                engine.qualify_lead(
                    lead_id=request.store_id,
                    domain=store_data["domain"],
                    store_name=store_data["domain"],
                    store_data=store_data,
                    issues=issues,
                )
            )
        finally:
            loop.close()

        job["status"] = "completed"
        job["progress"] = 100
        job["message"] = f"Qualification completed for {store_data['domain']}"
        job["result"] = qualified_lead.to_dict()
        job["completed_at"] = datetime.utcnow().isoformat()

    except Exception as e:
        job["status"] = "failed"
        job["message"] = f"Qualification failed: {str(e)}"
        job["error"] = str(e)
        job["completed_at"] = datetime.utcnow().isoformat()


@router.post("", response_model=QualificationResponse, summary="Qualify a lead")
async def qualify(
    request: Request,
    qualification_request: QualificationRequest,
    current_user: dict = Depends(get_current_user),
) -> QualificationResponse:
    """Qualify a lead by store ID.

    Args:
        request: FastAPI request.
        qualification_request: Qualification request parameters.
        current_user: Current authenticated user.

    Returns:
        Qualification response.
    """
    # Get qualification engine
    engine = get_qualification_engine()

    # Simplified qualification (in production, fetch from database)
    store_data = {
        "id": qualification_request.store_id,
        "url": f"https://store-{qualification_request.store_id}.myshopify.com",
        "domain": f"store-{qualification_request.store_id}.myshopify.com",
        "overall_score": 75.0,
        "seo_score": 70.0,
        "technical_score": 80.0,
        "performance_score": 65.0,
        "accessibility_score": 85.0,
    }

    issues = [
        {
            "title": "Missing meta description",
            "description": "Page lacks meta description",
            "severity": "medium",
            "opportunity_score": 45.0,
            "category": "seo",
        },
    ]

    # Run qualification
    qualified_lead = engine.qualify_lead(
        lead_id=qualification_request.store_id,
        domain=store_data["domain"],
        store_name=store_data["domain"],
        store_data=store_data,
        issues=issues,
    )

    return QualificationResponse(
        lead_id=qualified_lead.lead_id,
        domain=qualified_lead.domain,
        store_name=qualified_lead.store_name,
        qualification_score=qualified_lead.qualification_score.to_dict(),
        pain_score=qualified_lead.pain_score.to_dict(),
        priority=qualified_lead.priority.to_dict(),
        buying_signals=[s.to_dict() for s in qualified_lead.buying_signals],
        contact_readiness=qualified_lead.contact_readiness.to_dict(),
        outreach_context=qualified_lead.outreach_context.to_dict(),
        audit_summary=qualified_lead.audit_summary,
        qualified_at=datetime.fromisoformat(qualified_lead.qualified_at) if qualified_lead.qualified_at else datetime.utcnow(),
    )


@router.get("/{store_id}", response_model=QualificationResponse, summary="Get qualification for store")
async def get_qualification(
    request: Request,
    store_id: str,
    db: Session = Depends(get_database),
    current_user: dict = Depends(get_current_user),
) -> QualificationResponse:
    """Get qualification results for a store.

    Args:
        request: FastAPI request.
        store_id: Store ID.
        db: Database session.
        current_user: Current authenticated user.

    Returns:
        Qualification response.

    Raises:
        HTTPException: If qualification not found.
    """
    from uuid import UUID

    try:
        store_uuid = UUID(store_id)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid store ID: {store_id}")

    lead = db.query(Lead).filter(Lead.id == store_uuid).first()
    if not lead:
        raise HTTPException(
            status_code=404,
            detail=f"Qualification not found for store: {store_id}",
        )

    return QualificationResponse(
        lead_id=str(lead.id),
        domain=lead.domain,
        store_name=lead.store_name,
        qualification_score=lead.qualification_score,
        pain_score=lead.pain_score,
        priority=lead.priority_rank,
        buying_signals=lead.buying_signals or [],
        contact_readiness=lead.contact_readiness,
        outreach_context=lead.outreach_context,
        audit_summary=lead.audit_summary,
        qualified_at=lead.qualified_at,
    )


@router.get("", response_model=list[QualificationResponse], summary="List all qualifications")
async def list_qualifications(
    request: Request,
    db: Session = Depends(get_database),
    current_user: dict = Depends(get_current_user),
) -> list[QualificationResponse]:
    """List all qualification results.

    Args:
        request: FastAPI request.
        db: Database session.
        current_user: Current authenticated user.

    Returns:
        List of qualification responses.
    """
    leads = (
        db.query(Lead)
        .filter(Lead.qualification_score.isnot(None))
        .order_by(desc(Lead.created_at))
        .limit(50)
        .all()
    )

    return [
        QualificationResponse(
            lead_id=str(lead.id),
            domain=lead.domain,
            store_name=lead.store_name,
            qualification_score=lead.qualification_score,
            pain_score=lead.pain_score,
            priority=lead.priority_rank,
            buying_signals=lead.buying_signals or [],
            contact_readiness=lead.contact_readiness,
            outreach_context=lead.outreach_context,
            audit_summary=lead.audit_summary,
            qualified_at=lead.qualified_at,
        )
        for lead in leads
    ]
