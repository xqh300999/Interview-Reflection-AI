from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.routes.sessions import _session_full_export_load_options
from app.db.session import get_db_session
from app.models.session import DefenseSession
from app.services.session_export import render_library_json

router = APIRouter(prefix="/export")
DbSession = Annotated[AsyncSession, Depends(get_db_session)]


@router.get("")
async def export_library(db: DbSession, include_deleted: bool = True) -> Response:
    statement = (
        select(DefenseSession)
        .options(*_session_full_export_load_options())
        .order_by(DefenseSession.created_at.desc(), DefenseSession.id.desc())
    )
    if not include_deleted:
        statement = statement.where(DefenseSession.deleted_at.is_(None))

    sessions = list((await db.execute(statement)).scalars().all())
    exported_at = datetime.now(UTC)
    return Response(
        content=render_library_json(
            sessions,
            includes_deleted_sessions=include_deleted,
            exported_at=exported_at,
        ),
        media_type="application/json; charset=utf-8",
        headers={
            "Content-Disposition": (
                "attachment; filename="
                f'"interview-reflection-export-{exported_at:%Y%m%dT%H%M%SZ}.json"'
            )
        },
    )
