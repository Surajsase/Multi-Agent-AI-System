from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from datetime import datetime
from uuid import UUID

from database import get_db
from app.auth.models import User
from app.common.dependencies import get_current_user
from app.observability import schemas, service

router = APIRouter(prefix="/observability", tags=["Observability"])

@router.get("/metrics", response_model=schemas.MetricsResponse)
async def get_metrics(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return await service.get_metrics(db)

@router.get("/logs", response_model=schemas.PaginatedLogsResponse)
async def get_logs(
    page: int = Query(1, ge=1),
    size: int = Query(50, ge=1, le=100),
    date_from: Optional[datetime] = None,
    date_to: Optional[datetime] = None,
    agent_id: Optional[UUID] = None,
    workflow_id: Optional[UUID] = None,
    status: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return await service.get_logs(
        db=db,
        page=page,
        size=size,
        date_from=date_from,
        date_to=date_to,
        agent_id=agent_id,
        workflow_id=workflow_id,
        status=status
    )

@router.get("/token-analytics", response_model=schemas.TokenAnalyticsResponse)
async def get_token_analytics(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return await service.get_token_analytics(db)
