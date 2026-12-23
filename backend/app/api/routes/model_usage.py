from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db_session
from app.models.session import ModelUsage
from app.schemas.session import ModelUsageFailureListResponse

router = APIRouter()
DbSession = Annotated[AsyncSession, Depends(get_db_session)]


@router.get(
    "/model-usage/failures",
    response_model=ModelUsageFailureListResponse,
)
async def list_model_usage_failures(
    db: DbSession,
    limit: Annotated[int, Query(ge=1, le=20)] = 5,
) -> ModelUsageFailureListResponse:
    failed = ModelUsage.status == "failed"
    total = await db.scalar(select(func.count()).select_from(ModelUsage).where(failed))
    result = await db.execute(
        select(ModelUsage)
        .where(failed)
        .order_by(ModelUsage.created_at.desc(), ModelUsage.id.desc())
        .limit(limit)
    )
    return ModelUsageFailureListResponse(
        total=total or 0,
        failures=list(result.scalars().all()),
    )
