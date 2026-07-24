"""Stores router for LeadForge AI API."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy import desc, func
from sqlalchemy.orm import Session

from api.dependencies import get_database, get_current_user
from api.filters import StoreFilters, apply_sort
from api.pagination import PaginationParams, paginate
from api.responses import PaginatedResponse, SuccessResponse
from api.schemas import StoreDetail, StoreSummary
from api.versioning import VersionedAPIRoute
from database.models.store import Store

router = APIRouter(prefix="/stores", tags=["Stores"], route_class=VersionedAPIRoute)


@router.get("", response_model=PaginatedResponse[StoreSummary], summary="List stores")
async def list_stores(
    request: Request,
    db: Session = Depends(get_database),
    current_user: dict = Depends(get_current_user),
    pagination: PaginationParams = Depends(),
    filters: StoreFilters = Depends(),
    sort: str | None = Query(None, description="Sort fields (prefix with - for descending)"),
) -> PaginatedResponse[StoreSummary]:
    """List all stores with filtering, sorting, and pagination.

    Args:
        request: FastAPI request.
        db: Database session.
        current_user: Current authenticated user.
        pagination: Pagination parameters.
        filters: Filter parameters.
        sort: Sort parameter.

    Returns:
        Paginated list of store summaries.
    """
    query = db.query(Store)

    # Apply filters
    if filters.status:
        query = query.filter(Store.crawl_status == filters.status)
    if filters.min_score is not None:
        query = query.filter(Store.overall_score >= filters.min_score)
    if filters.max_score is not None:
        query = query.filter(Store.overall_score <= filters.max_score)
    if filters.platform:
        query = query.filter(Store.platform == filters.platform)
    if filters.shopify_detected is not None:
        query = query.filter(Store.shopify_shop_name.isnot(None) if filters.shopify_detected else Store.shopify_shop_name.is_(None))
    if filters.created_after:
        query = query.filter(Store.created_at >= filters.created_after)
    if filters.created_before:
        query = query.filter(Store.created_at <= filters.created_before)

    # Apply sorting
    query = apply_sort(Store, query, sort)

    # Get all results for pagination
    all_stores = query.all()

    # Paginate
    stores, meta = paginate(all_stores, pagination.limit, pagination.cursor)

    return PaginatedResponse(
        data=[StoreSummary.model_validate(store) for store in stores],
        pagination=meta,
    )


@router.get("/{store_id}", response_model=StoreDetail, summary="Get store details")
async def get_store(
    request: Request,
    store_id: str,
    db: Session = Depends(get_database),
    current_user: dict = Depends(get_current_user),
) -> StoreDetail:
    """Get store details by ID.

    Args:
        request: FastAPI request.
        store_id: Store ID.
        db: Database session.
        current_user: Current authenticated user.

    Returns:
        Store details.

    Raises:
        HTTPException: If store not found.
    """
    from uuid import UUID

    try:
        store_uuid = UUID(store_id)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid store ID: {store_id}")

    store = db.query(Store).filter(Store.id == store_uuid).first()
    if not store:
        raise HTTPException(status_code=404, detail=f"Store not found: {store_id}")

    return StoreDetail.model_validate(store)


@router.delete("/{store_id}", summary="Delete store")
async def delete_store(
    request: Request,
    store_id: str,
    db: Session = Depends(get_database),
    current_user: dict = Depends(get_current_user),
) -> SuccessResponse[dict]:
    """Delete store by ID.

    Args:
        request: FastAPI request.
        store_id: Store ID.
        db: Database session.
        current_user: Current authenticated user.

    Returns:
        Success response.

    Raises:
        HTTPException: If store not found.
    """
    from uuid import UUID

    try:
        store_uuid = UUID(store_id)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid store ID: {store_id}")

    store = db.query(Store).filter(Store.id == store_uuid).first()
    if not store:
        raise HTTPException(status_code=404, detail=f"Store not found: {store_id}")

    db.delete(store)
    db.commit()

    return SuccessResponse(data={"message": f"Store {store_id} deleted successfully"})
