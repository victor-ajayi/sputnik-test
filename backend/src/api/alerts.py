from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from src.database import get_db
from src.schemas import AlertItem, PaginationMeta, PaginatedResponse
from src.services import AlertService

router = APIRouter(prefix="/alerts", tags=["alerts"])


async def get_alert_service(session: AsyncSession = Depends(get_db)) -> AlertService:
    return AlertService(session)


@router.get("", response_model=PaginatedResponse[AlertItem])
async def list_alerts(
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(20, ge=1, le=100, description="Items per page"),
    service: AlertService = Depends(get_alert_service),
):
    items, total = await service.list_alerts_paginated(page, per_page)
    total_pages = (total + per_page - 1) // per_page if total > 0 else 1

    return PaginatedResponse(
        data=items,
        meta=PaginationMeta(
            page=page,
            per_page=per_page,
            total=total,
            total_pages=total_pages,
            has_next=page < total_pages,
            has_prev=page > 1,
        ),
    )
