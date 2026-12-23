from decimal import Decimal
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.models.session import ModelUsage

ZERO_COST = Decimal("0.000000")


class ModelBudgetExceeded(Exception):
    """A recorded model budget prevents the next provider call."""


def _as_decimal(value: object) -> Decimal:
    if value is None:
        return ZERO_COST
    if isinstance(value, Decimal):
        return value
    return Decimal(str(value))


def model_budget_block_reason(
    settings: Settings,
    *,
    session_call_count: int,
    session_estimated_cost: Decimal,
    total_estimated_cost: Decimal,
) -> str | None:
    if session_call_count >= settings.max_model_calls_per_session:
        return (
            "本场模型调用次数已达到上限"
            f"（{settings.max_model_calls_per_session} 次），未发起新的调用。"
        )
    if session_estimated_cost >= settings.max_model_cost_per_session:
        return (
            "本场估算模型费用已达到上限"
            f"（{settings.max_model_cost_per_session:.6f}），未发起新的调用。"
        )
    if total_estimated_cost >= settings.total_demo_budget:
        return (
            "演示总估算费用已达到上限"
            f"（{settings.total_demo_budget:.6f}），未发起新的调用。"
        )
    return None


async def get_session_usage_totals(
    db: AsyncSession,
    session_id: UUID,
) -> tuple[int, Decimal]:
    row = (
        await db.execute(
            select(
                func.count(ModelUsage.id),
                func.coalesce(func.sum(ModelUsage.estimated_cost), 0),
            ).where(ModelUsage.session_id == session_id)
        )
    ).one()
    return int(row[0] or 0), _as_decimal(row[1])


async def get_total_estimated_cost(db: AsyncSession) -> Decimal:
    value = await db.scalar(select(func.sum(ModelUsage.estimated_cost)))
    return _as_decimal(value)


async def ensure_model_call_allowed(
    db: AsyncSession,
    settings: Settings,
    *,
    session_id: UUID | None = None,
) -> None:
    if session_id is None:
        session_call_count = 0
        session_estimated_cost = ZERO_COST
    else:
        session_call_count, session_estimated_cost = await get_session_usage_totals(
            db,
            session_id,
        )
    total_estimated_cost = await get_total_estimated_cost(db)
    reason = model_budget_block_reason(
        settings,
        session_call_count=session_call_count,
        session_estimated_cost=session_estimated_cost,
        total_estimated_cost=total_estimated_cost,
    )
    if reason is not None:
        raise ModelBudgetExceeded(reason)
