import json
from hashlib import sha256
from typing import Any

from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.session import IdempotencyRecord, utc_now

MAX_KEY_LENGTH = 200


class IdempotencyError(Exception):
    def __init__(self, status_code: int, detail: str) -> None:
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail


def request_fingerprint(payload: Any) -> str:
    serialized = json.dumps(
        payload,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        default=str,
    )
    return sha256(serialized.encode("utf-8")).hexdigest()


def normalize_idempotency_key(raw_key: str | None) -> str | None:
    if raw_key is None:
        return None
    key = raw_key.strip()
    if not key:
        raise IdempotencyError(400, "Idempotency-Key 不能为空。")
    if len(key) > MAX_KEY_LENGTH:
        raise IdempotencyError(
            400,
            f"Idempotency-Key 最长 {MAX_KEY_LENGTH} 个字符。",
        )
    if any(character.isspace() for character in key):
        raise IdempotencyError(400, "Idempotency-Key 不能包含空白字符。")
    return key


async def inspect_idempotency(
    db: AsyncSession,
    *,
    operation: str,
    raw_key: str | None,
    request_hash: str,
) -> tuple[IdempotencyRecord | None, bool]:
    key = normalize_idempotency_key(raw_key)
    if key is None:
        return None, False

    record = await db.scalar(
        select(IdempotencyRecord).where(
            IdempotencyRecord.operation == operation,
            IdempotencyRecord.key == key,
        )
    )
    if record is None:
        return None, False
    if record.request_hash != request_hash:
        raise IdempotencyError(
            409,
            "这个 Idempotency-Key 已用于不同的请求内容，请更换后再试。",
        )
    if record.status == "pending":
        raise IdempotencyError(
            409,
            "相同 Idempotency-Key 的请求正在处理，请稍后用同一 Idempotency-Key 查询结果。",
        )
    if record.status == "succeeded":
        return record, True
    if record.status != "failed":
        raise IdempotencyError(409, "Idempotency-Key 状态异常，请更换后再试。")
    return record, False


async def claim_idempotency(
    db: AsyncSession,
    *,
    operation: str,
    raw_key: str,
    request_hash: str,
    existing: IdempotencyRecord | None,
) -> IdempotencyRecord:
    key = normalize_idempotency_key(raw_key)
    if key is None:
        raise RuntimeError("claim_idempotency requires a non-empty key")

    if existing is not None:
        claimed = await db.execute(
            update(IdempotencyRecord)
            .where(
                IdempotencyRecord.id == existing.id,
                IdempotencyRecord.status == "failed",
            )
            .values(
                status="pending",
                attempt_count=IdempotencyRecord.attempt_count + 1,
                result_session_id=None,
                response_json=None,
                error_message=None,
                updated_at=utc_now(),
            )
        )
        await db.commit()
        if claimed.rowcount != 1:
            raise IdempotencyError(
                409,
                "相同 Idempotency-Key 的请求正在处理或已完成，请稍后查询结果。",
            )
        await db.refresh(existing)
        return existing

    record = IdempotencyRecord(
        operation=operation,
        key=key,
        request_hash=request_hash,
        status="pending",
        attempt_count=1,
    )
    db.add(record)
    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise IdempotencyError(
            409,
            "相同 Idempotency-Key 的请求正在处理，请稍后用同一 Idempotency-Key 查询结果。",
        ) from exc
    await db.refresh(record)
    return record


def mark_idempotency_succeeded(
    record: IdempotencyRecord | None,
    *,
    result_session_id=None,
    response_json: dict[str, Any] | None = None,
) -> None:
    if record is None:
        return
    record.status = "succeeded"
    record.result_session_id = result_session_id
    record.response_json = response_json
    record.error_message = None
    record.updated_at = utc_now()


def mark_idempotency_failed(
    record: IdempotencyRecord | None,
    detail: str,
) -> None:
    if record is None:
        return
    record.status = "failed"
    record.result_session_id = None
    record.response_json = None
    record.error_message = detail[:2000]
    record.updated_at = utc_now()
