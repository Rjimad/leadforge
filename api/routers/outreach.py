"""Outreach router for LeadForge AI API."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy import and_, desc
from sqlalchemy.orm import Session

from api.dependencies import get_database, get_current_user, get_gemini_client
from api.responses import SuccessResponse
from api.schemas import OutreachRequest, OutreachResponse, OutreachUpdateRequest
from api.versioning import VersionedAPIRoute
from database.models.email import Email
from database.models.lead import Lead

router = APIRouter(prefix="/outreach", tags=["Outreach"], route_class=VersionedAPIRoute)


@router.post("", response_model=OutreachResponse, summary="Generate outreach content")
async def generate_outreach(
    request: Request,
    background_tasks: BackgroundTasks,
    outreach_request: OutreachRequest,
    current_user: dict = Depends(get_current_user),
) -> OutreachResponse:
    """Generate outreach content for a lead.

    Args:
        request: FastAPI request.
        outreach_request: Outreach request parameters.
        current_user: Current authenticated user.

    Returns:
        Generated outreach content.

    Raises:
        HTTPException: If generation fails.
    """
    # Get Gemini client
    gemini_client = get_gemini_client()
    if not gemini_client:
        raise HTTPException(
            status_code=503,
            detail="AI service not available. Please configure GEMINI_API_KEY.",
        )

    try:
        # Get store data (simplified for demo)
        store_data = {
            "url": f"https://store-{outreach_request.lead_id}.myshopify.com",
            "domain": f"store-{outreach_request.lead_id}.myshopify.com",
            "overall_score": 75.0,
        }

        # Get issues (simplified for demo)
        issues = [
            {
                "title": "Missing meta description",
                "description": "Page lacks meta description",
                "severity": "medium",
                "opportunity_score": 45.0,
            },
        ]

        # Generate content
        if outreach_request.type == "email":
            content = await gemini_client.generate_outreach_email(
                store_data=store_data,
                issues=issues,
                recipient_name=outreach_request.recipient_name,
            )
        elif outreach_request.type == "linkedin":
            content = await gemini_client.generate_linkedin_message(
                store_data=store_data,
                issues=issues,
                recipient_name=outreach_request.recipient_name,
            )
        else:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported outreach type: {outreach_request.type}",
            )

        # Extract subject from content
        lines = content.strip().split("\n")
        subject = lines[0].replace("Subject:", "").strip() if lines else f"Opportunity for {store_data['domain']}"
        body = "\n".join(lines[1:]).strip() if len(lines) > 1 else content

        # Save to database
        db = get_database()
        try:
            email_record = Email(
                store_id=outreach_request.lead_id,
                subject=subject,
                email_type=outreach_request.type,
                recipient_name=outreach_request.recipient_name,
                body=body,
                is_sent=False,
            )
            db.add(email_record)
            db.commit()
            db.refresh(email_record)
        finally:
            db.close()

        return OutreachResponse(
            lead_id=outreach_request.lead_id,
            type=outreach_request.type,
            subject=subject,
            body=body,
            generated_at=datetime.utcnow(),
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate outreach: {str(e)}",
        )


@router.get("/{lead_id}", response_model=OutreachResponse, summary="Get outreach for lead")
async def get_outreach(
    request: Request,
    lead_id: str,
    db: Session = Depends(get_database),
    current_user: dict = Depends(get_current_user),
) -> OutreachResponse:
    """Get outreach content for a lead.

    Args:
        request: FastAPI request.
        lead_id: Lead ID.
        db: Database session.
        current_user: Current authenticated user.

    Returns:
        Outreach content.
    """
    email = (
        db.query(Email)
        .filter(Email.store_id == lead_id)
        .order_by(desc(Email.created_at))
        .first()
    )

    if not email:
        raise HTTPException(
            status_code=404,
            detail=f"Outreach not found for lead: {lead_id}",
        )

    return OutreachResponse(
        lead_id=lead_id,
        type=email.email_type,
        subject=email.subject,
        body=email.body,
        generated_at=email.created_at,
    )


@router.put("/{lead_id}", response_model=OutreachResponse, summary="Update outreach content")
async def update_outreach(
    request: Request,
    lead_id: str,
    update_data: OutreachUpdateRequest,
    db: Session = Depends(get_database),
    current_user: dict = Depends(get_current_user),
) -> OutreachResponse:
    """Update outreach content for a lead.

    Args:
        request: FastAPI request.
        lead_id: Lead ID.
        update_data: Update data.
        db: Database session.
        current_user: Current authenticated user.

    Returns:
        Updated outreach content.
    """
    email = (
        db.query(Email)
        .filter(Email.store_id == lead_id)
        .order_by(desc(Email.created_at))
        .first()
    )

    if not email:
        raise HTTPException(
            status_code=404,
            detail=f"Outreach not found for lead: {lead_id}",
        )

    if update_data.subject is not None:
        email.subject = update_data.subject
    if update_data.body is not None:
        email.body = update_data.body
    if update_data.status is not None:
        email.is_sent = update_data.status == "sent"

    db.commit()
    db.refresh(email)

    return OutreachResponse(
        lead_id=lead_id,
        type=email.email_type,
        subject=email.subject,
        body=email.body,
        generated_at=email.created_at,
    )


@router.get("", response_model=list[OutreachResponse], summary="List all outreach")
async def list_outreach(
    request: Request,
    db: Session = Depends(get_database),
    current_user: dict = Depends(get_current_user),
) -> list[OutreachResponse]:
    """List all outreach messages.

    Args:
        request: FastAPI request.
        db: Database session.
        current_user: Current authenticated user.

    Returns:
        List of outreach responses.
    """
    emails = (
        db.query(Email)
        .order_by(desc(Email.created_at))
        .limit(50)
        .all()
    )

    return [
        OutreachResponse(
            lead_id=email.store_id,
            type=email.email_type,
            subject=email.subject,
            body=email.body,
            generated_at=email.created_at,
        )
        for email in emails
    ]
