from decimal import ROUND_HALF_UP, Decimal
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy import case, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.db.session import get_db_session
from app.models.session import ModelUsage
from app.schemas.session import (
    ModelUsageFailureListResponse,
    ModelUsageSummaryResponse,
    ModelUsageTaskSummary,
)

router = APIRouter()
DbSession = Annotated[AsyncSession, Depends(get_db_session)]
COST_QUANTUM = Decimal("0.000001")


def _as_cost(value: Decimal | int | None) -> Decimal:
    return Decimal(str(value or 0)).quantize(COST_QUANTUM, rounding=ROUND_HALF_UP)


def _usage_aggregates():
    return (
        func.count(ModelUsage.id),
        func.count(func.distinct(ModelUsage.session_id)),
        func.coalesce(
            func.sum(case((ModelUsage.status == "success", 1), else_=0)),
            0,
        ),
        func.coalesce(
            func.sum(case((ModelUsage.status == "failed", 1), else_=0)),
            0,
        ),
        func.coalesce(func.sum(ModelUsage.input_tokens), 0),
        func.coalesce(func.sum(ModelUsage.output_tokens), 0),
        func.coalesce(func.sum(ModelUsage.estimated_cost), Decimal("0")),
        func.coalesce(func.sum(ModelUsage.latency_ms), 0),
    )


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


@router.get(
    "/model-usage/summary",
    response_model=ModelUsageSummaryResponse,
)
async def get_model_usage_summary(
    db: DbSession,
) -> ModelUsageSummaryResponse:
    totals = (await db.execute(select(*_usage_aggregates()))).one()
    call_count, session_count, success_count, failed_count = (int(value) for value in totals[:4])
    input_tokens, output_tokens = (int(value) for value in totals[4:6])
    estimated_cost = _as_cost(totals[6])
    total_latency_ms = int(totals[7])

    rows = (
        await db.execute(
            select(ModelUsage.task_type, *_usage_aggregates())
            .group_by(ModelUsage.task_type)
            .order_by(ModelUsage.task_type)
        )
    ).all()
    by_task_type: list[ModelUsageTaskSummary] = []
    for (
        task_type,
        group_call_count,
        _group_session_count,
        group_success_count,
        group_failed_count,
        group_input_tokens,
        group_output_tokens,
        group_cost,
        group_latency_ms,
    ) in rows:
        by_task_type.append(
            ModelUsageTaskSummary(
                task_type=task_type,
                call_count=int(group_call_count),
                success_count=int(group_success_count),
                failed_count=int(group_failed_count),
                input_tokens=int(group_input_tokens),
                output_tokens=int(group_output_tokens),
                estimated_cost=_as_cost(group_cost),
                total_latency_ms=int(group_latency_ms),
            )
        )

    settings = get_settings()
    remaining_demo_budget = settings.total_demo_budget - estimated_cost
    if remaining_demo_budget < 0:
        remaining_demo_budget = Decimal("0")
    return ModelUsageSummaryResponse(
        call_count=call_count,
        success_count=success_count,
        failed_count=failed_count,
        session_count=session_count,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        estimated_cost=estimated_cost,
        total_latency_ms=total_latency_ms,
        total_demo_budget=settings.total_demo_budget,
        remaining_demo_budget=remaining_demo_budget,
        demo_budget_reached=estimated_cost >= settings.total_demo_budget,
        by_task_type=by_task_type,
    )
