import asyncio
from decimal import Decimal
from uuid import UUID

from fastapi.testclient import TestClient

from app.db.session import get_db_session
from app.models.session import ModelUsage
from app.services.model_usage import estimate_tokens

RAW_TEXT = (
    "用户\n我们采用模块化单体，优先保证本地事务一致性。\n\n"
    "AI 评审\n为什么没有采用微服务？\n\n"
    "用户\n团队规模小，先控制部署和排障成本。\n\n"
    "AI 评审\n你们如何验证延迟目标？\n\n"
    "用户\n先用脱敏样本做本地回归，记录每次耗时。"
)
MISSING_ID = "00000000-0000-0000-0000-000000000000"


def _import_session(client: TestClient) -> str:
    response = client.post(
        "/api/v1/sessions/import",
        json={
            "title": "调用记录测试",
            "session_type": "defense",
            "raw_text": RAW_TEXT,
            "language": "zh-CN",
        },
    )
    assert response.status_code == 201
    return response.json()["id"]


def _get_usage(client: TestClient, session_id: str) -> dict:
    response = client.get(f"/api/v1/sessions/{session_id}/usage")
    assert response.status_code == 200
    return response.json()


def _add_failed_usage(client: TestClient, session_id: str) -> None:
    async def add_record() -> None:
        override = client.app.dependency_overrides[get_db_session]
        async for database in override():
            database.add(
                ModelUsage(
                    session_id=UUID(session_id),
                    task_type="comparison",
                    provider="mock",
                    model_name="mock-rule-v1",
                    input_tokens=120,
                    output_tokens=30,
                    estimated_cost=Decimal("0.000000"),
                    latency_ms=17,
                    status="failed",
                    error_message="测试失败（脱敏）",
                )
            )
            await database.commit()

    asyncio.run(add_record())


def test_usage_records_mock_call_and_aggregates_failed_records(
    client: TestClient,
) -> None:
    session_id = _import_session(client)
    usage = _get_usage(client, session_id)

    assert usage["session_id"] == session_id
    assert usage["call_count"] == 1
    assert usage["success_count"] == 1
    assert usage["failed_count"] == 0
    assert usage["input_tokens"] > 0
    assert usage["output_tokens"] > 0
    assert Decimal(str(usage["estimated_cost"])) == Decimal("0.000000")
    assert usage["total_latency_ms"] >= 0
    assert usage["budget_limit"] is None
    assert usage["budget_exceeded"] is None
    assert len(usage["calls"]) == 1

    first = usage["calls"][0]
    assert first["task_type"] == "extraction"
    assert first["provider"] == "mock"
    assert first["model_name"] == "mock-rule-v1"
    assert first["status"] == "success"
    assert first["error_message"] is None
    assert first["input_tokens"] == usage["input_tokens"]
    assert first["output_tokens"] == usage["output_tokens"]
    assert first["latency_ms"] == usage["total_latency_ms"]
    assert {
        "task_type",
        "provider",
        "model_name",
        "input_tokens",
        "output_tokens",
        "estimated_cost",
        "latency_ms",
        "status",
        "error_message",
    } <= first.keys()
    assert not {"raw_text", "prompt", "question_text", "answer_text"} & first.keys()

    _add_failed_usage(client, session_id)
    aggregated = _get_usage(client, session_id)

    assert aggregated["call_count"] == 2
    assert aggregated["success_count"] == 1
    assert aggregated["failed_count"] == 1
    assert aggregated["input_tokens"] == first["input_tokens"] + 120
    assert aggregated["output_tokens"] == first["output_tokens"] + 30
    assert aggregated["total_latency_ms"] == first["latency_ms"] + 17
    assert Decimal(str(aggregated["estimated_cost"])) == Decimal("0.000000")
    failed = next(
        call for call in aggregated["calls"] if call["task_type"] == "comparison"
    )
    assert failed["status"] == "failed"
    assert failed["error_message"] == "测试失败（脱敏）"


def test_usage_requires_an_active_session(client: TestClient) -> None:
    assert (
        client.get(f"/api/v1/sessions/{MISSING_ID}/usage").status_code == 404
    )
    session_id = _import_session(client)

    assert client.delete(f"/api/v1/sessions/{session_id}").status_code == 200
    assert (
        client.get(f"/api/v1/sessions/{session_id}/usage").status_code == 404
    )
    assert (
        client.post(f"/api/v1/sessions/{session_id}/restore").status_code == 200
    )
    restored = _get_usage(client, session_id)
    assert restored["call_count"] == 1


def test_token_estimator_is_deterministic_and_handles_cjk() -> None:
    assert estimate_tokens("") == 0
    assert estimate_tokens(" \n\t ") == 0
    assert estimate_tokens("abcd") == 1
    assert estimate_tokens("abcde") == 2
    assert estimate_tokens("中文") == 2
    assert estimate_tokens("同一份文本。") == estimate_tokens("同一份文本。")
