import asyncio
from datetime import UTC, datetime
from decimal import Decimal

from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.db.session import get_db_session
from app.models.session import DefenseSession, ModelUsage


def _seed_usage(client: TestClient) -> str:
    async def seed() -> str:
        override = client.app.dependency_overrides[get_db_session]
        async for database in override():
            active = DefenseSession(title="活跃场次", raw_text="测试文本")
            deleted = DefenseSession(
                title="已删除场次",
                raw_text="测试文本",
                deleted_at=datetime.now(UTC),
            )
            database.add_all([active, deleted])
            await database.flush()
            database.add_all(
                [
                    ModelUsage(
                        session_id=active.id,
                        task_type="extraction",
                        provider="mock",
                        model_name="mock-rule-v1",
                        input_tokens=1000,
                        output_tokens=500,
                        estimated_cost=Decimal("0.123456"),
                        latency_ms=100,
                        status="success",
                    ),
                    ModelUsage(
                        session_id=deleted.id,
                        task_type="asr_transcription",
                        provider="bailian",
                        model_name="qwen3-asr-flash",
                        input_tokens=120,
                        output_tokens=30,
                        estimated_cost=Decimal("0"),
                        latency_ms=50,
                        status="success",
                    ),
                    ModelUsage(
                        session_id=deleted.id,
                        task_type="extraction",
                        provider="bailian",
                        model_name="deepseek-v4.1-flash-1214",
                        input_tokens=0,
                        output_tokens=0,
                        estimated_cost=Decimal("0"),
                        latency_ms=20,
                        status="failed",
                        error_message="测试失败",
                    ),
                    ModelUsage(
                        session_id=None,
                        task_type="extraction",
                        provider="bailian",
                        model_name="deepseek-v4.1-flash-1214",
                        input_tokens=0,
                        output_tokens=0,
                        estimated_cost=Decimal("0"),
                        latency_ms=30,
                        status="failed",
                        error_message="测试失败",
                    ),
                ]
            )
            await database.commit()
            return str(active.id)

    return asyncio.run(seed())


def _decimal(value: object) -> Decimal:
    return Decimal(str(value))


def test_usage_summary_is_empty_before_calls(client: TestClient) -> None:
    response = client.get("/api/v1/model-usage/summary")

    assert response.status_code == 200
    body = response.json()
    assert body["call_count"] == 0
    assert body["success_count"] == 0
    assert body["failed_count"] == 0
    assert body["session_count"] == 0
    assert body["input_tokens"] == 0
    assert body["output_tokens"] == 0
    assert _decimal(body["estimated_cost"]) == Decimal("0")
    assert body["total_latency_ms"] == 0
    assert _decimal(body["total_demo_budget"]) == Decimal("20")
    assert _decimal(body["remaining_demo_budget"]) == Decimal("20")
    assert body["demo_budget_reached"] is False
    assert body["by_task_type"] == []


def test_usage_summary_includes_deleted_and_unassigned_failures(
    client: TestClient,
) -> None:
    active_session_id = _seed_usage(client)

    first = client.get("/api/v1/model-usage/summary")
    assert first.status_code == 200
    summary = first.json()
    assert summary["call_count"] == 4
    assert summary["success_count"] == 2
    assert summary["failed_count"] == 2
    assert summary["session_count"] == 2
    assert summary["input_tokens"] == 1120
    assert summary["output_tokens"] == 530
    assert _decimal(summary["estimated_cost"]) == Decimal("0.123456")
    assert summary["total_latency_ms"] == 200
    assert _decimal(summary["remaining_demo_budget"]) == Decimal("19.876544")
    assert summary["demo_budget_reached"] is False

    groups = {row["task_type"]: row for row in summary["by_task_type"]}
    assert list(groups) == ["asr_transcription", "extraction"]
    assert groups["asr_transcription"]["call_count"] == 1
    assert groups["asr_transcription"]["success_count"] == 1
    assert groups["asr_transcription"]["input_tokens"] == 120
    assert groups["asr_transcription"]["output_tokens"] == 30
    assert groups["asr_transcription"]["total_latency_ms"] == 50
    assert groups["extraction"]["call_count"] == 3
    assert groups["extraction"]["success_count"] == 1
    assert groups["extraction"]["failed_count"] == 2
    assert groups["extraction"]["input_tokens"] == 1000
    assert groups["extraction"]["output_tokens"] == 500
    assert _decimal(groups["extraction"]["estimated_cost"]) == Decimal("0.123456")
    assert groups["extraction"]["total_latency_ms"] == 150

    deleted = client.delete(f"/api/v1/sessions/{active_session_id}")
    assert deleted.status_code == 200
    after_delete = client.get("/api/v1/model-usage/summary").json()
    assert after_delete == summary


def test_usage_summary_reports_when_total_demo_budget_is_reached(
    client: TestClient,
    monkeypatch,
) -> None:
    _seed_usage(client)
    monkeypatch.setenv("TOTAL_DEMO_BUDGET", "0.123456")
    get_settings.cache_clear()

    response = client.get("/api/v1/model-usage/summary")

    assert response.status_code == 200
    summary = response.json()
    assert _decimal(summary["total_demo_budget"]) == Decimal("0.123456")
    assert _decimal(summary["remaining_demo_budget"]) == Decimal("0")
    assert summary["demo_budget_reached"] is True

    monkeypatch.setenv("TOTAL_DEMO_BUDGET", "0.123455")
    get_settings.cache_clear()
    exceeded = client.get("/api/v1/model-usage/summary").json()
    assert _decimal(exceeded["remaining_demo_budget"]) == Decimal("0")
    assert exceeded["demo_budget_reached"] is True
