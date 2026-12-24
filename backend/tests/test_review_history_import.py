import json
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from app.schemas.session_backup import SessionBackupImport
from app.services.review_history_import import (
    ReviewHistoryImportError,
    convert_review_history_record,
    main,
    summarize_backup,
)
from app.services.transcript_parser import parse_speaker_blocks

_TZ = timezone(timedelta(hours=8))
_START = datetime(2026, 1, 2, 10, 0, tzinfo=_TZ)
_SESSION_ID = str(UUID(int=1000))
_SESSION_CODE = "synthetic-session-code"
_SENTINEL_REVIEW_TEXT = "SENTINEL_AI_REVIEW_TEXT_SHOULD_NOT_APPEAR"
_LONG_QUESTION = "合成长问题" * 60 + "？"


def _uuid(number: int) -> str:
    return str(UUID(int=number))


def _qid(number: int) -> str:
    return _uuid(3000 + number)


def _at(seconds: int) -> str:
    return (_START + timedelta(seconds=seconds)).isoformat()


def _speech(number: int, order: int, speaker: str, content: str) -> dict[str, Any]:
    return {
        "id": _uuid(2000 + number),
        "session_id": _SESSION_CODE,
        "segment_order": order,
        "speaker": speaker,
        "content": content,
    }


def _qa(
    number: int,
    order: int,
    depth: int,
    root: int | None,
    question_text: str,
    answer_text: str | None,
    source: str,
) -> dict[str, Any]:
    return {
        "id": _qid(number),
        "session_id": _SESSION_CODE,
        "question_text": question_text,
        "answer_text": answer_text,
        "question_source": source,
        "root_question_id": None if root is None else _qid(root),
        "depth": depth,
        "question_order": order,
        "question_at": _at(order * 10 + 2),
        "answered_at": _at(order * 10 + 8),
    }


def _sample_payload() -> dict[str, Any]:
    texts = {
        "q1": "请介绍你的项目。",
        "a1": "我的项目是一个课程复习工具。",
        "q2": "为什么选择这个方案？",
        "a2": "因为实现成本低。",
        "q3": "你如何验证？",
        "a3": "我用自动化测试验证。",
        "q4": "请说明个人贡献。",
        "a4": "我负责接口和测试。",
        "q5": "有哪些改进方向？",
        "a5": "我会补充真实用户反馈。",
        "q6": "只存在于问答的问题？",
        "a6": "这个回答出现在转写里。",
        "q7": "这是重复的问题？",
        "a7": "重复问题的唯一回答。",
        "q8": _LONG_QUESTION,
        "a8": "长问题的回答。",
        "q9": "需要重复回答的问题。",
        "a9": "相同的回答。",
    }
    qa_records = [
        _qa(1, 0, 0, None, texts["q1"], texts["a1"], "professor"),
        _qa(2, 1, 1, 1, texts["q2"], texts["a2"], "expert"),
        _qa(3, 2, 1, 1, texts["q3"], texts["a3"], "professor"),
        _qa(4, 3, 0, None, texts["q4"], texts["a4"], "expert"),
        _qa(5, 4, 1, 4, texts["q5"], texts["a5"], "professor"),
        _qa(6, 5, 0, None, texts["q6"], texts["a6"], "professor"),
        _qa(7, 6, 0, None, texts["q7"], texts["a7"], "expert"),
        _qa(8, 7, 0, None, texts["q8"], texts["a8"], "professor"),
        _qa(9, 8, 0, None, texts["q9"], texts["a9"], "expert"),
    ]
    speeches = [
        _speech(1, 0, "ai", texts["q1"]),
        _speech(2, 1, "student", texts["a1"]),
        _speech(3, 2, "ai", texts["q2"]),
        _speech(4, 3, "student", texts["a2"]),
        _speech(5, 4, "ai", texts["q3"]),
        _speech(6, 5, "student", texts["a3"]),
        _speech(7, 6, "ai", texts["q4"]),
        _speech(8, 7, "student", texts["a4"]),
        _speech(9, 8, "ai", texts["q5"]),
        _speech(10, 9, "student", texts["a5"]),
        _speech(11, 10, "student", texts["a6"]),
        _speech(12, 11, "ai", texts["q7"]),
        _speech(13, 12, "student", texts["a7"]),
        _speech(14, 13, "ai", texts["q7"]),
        _speech(15, 14, "ai", texts["q8"]),
        _speech(16, 15, "student", texts["a8"]),
        _speech(17, 16, "ai", texts["q9"]),
        _speech(18, 17, "student", texts["a9"]),
        _speech(19, 18, "student", texts["a9"]),
    ]
    return {
        "success": True,
        "data": {
            "session": {
                "id": _SESSION_ID,
                "session_id": _SESSION_CODE,
                "status": "completed",
                "started_at": _at(0),
                "created_at": _at(0),
                "updated_at": _at(120),
            },
            "speeches": speeches,
            "aiReviews": [
                {
                    "id": _uuid(9001),
                    "session_id": _SESSION_ID,
                    "content": _SENTINEL_REVIEW_TEXT,
                }
            ],
            "qaRecords": qa_records,
        },
    }


def _questions(backup: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {
        question["id"]: question
        for group in backup["question_groups"]
        for question in group["questions"]
    }


def test_converts_confirmed_structure_and_round_trips_through_import_schema() -> None:
    backup = convert_review_history_record(_sample_payload())

    assert SessionBackupImport.model_validate(backup).model_dump(mode="json") == backup
    assert backup["export_version"] == 2
    assert backup["exported_at"] is None
    assert backup["includes_deleted"] is False

    session = backup["session"]
    assert session["id"] == _SESSION_ID
    assert session["title"] == "智能评审历史记录 · 2026-01-02 10:00"
    assert session["session_type"] == "presentation"
    assert session["status"] == "ready"
    assert session["budget_limit"] is None
    assert session["created_at"] == _at(0)
    assert session["updated_at"] == _at(120)
    assert session["deleted_at"] is None

    payload = _sample_payload()
    ordered_speeches = sorted(
        payload["data"]["speeches"],
        key=lambda speech: speech["segment_order"],
    )
    expected_raw_text = "\n\n".join(
        ("AI 评审" if speech["speaker"] == "ai" else "用户") + "\n" + speech["content"]
        for speech in ordered_speeches
    )
    assert session["raw_text"] == expected_raw_text
    parsed = parse_speaker_blocks(session["raw_text"])
    assert [turn.text for turn in parsed] == [speech["content"] for speech in ordered_speeches]
    assert [turn.speaker_role for turn in parsed] == [
        "reviewer" if speech["speaker"] == "ai" else "user" for speech in ordered_speeches
    ]

    turns = backup["transcript_turns"]
    assert [turn["sequence_no"] for turn in turns] == list(range(1, 20))
    assert [turn["id"] for turn in turns] == [speech["id"] for speech in ordered_speeches]
    assert all(turn["session_id"] == _SESSION_ID for turn in turns)
    assert turns[0]["speaker_label"] == "AI 评审"
    assert turns[0]["speaker_role"] == "reviewer"
    assert turns[0]["turn_type"] == "statement"
    assert turns[2]["turn_type"] == "question"
    assert turns[1]["speaker_label"] == "用户"
    assert turns[1]["speaker_role"] == "user"
    assert turns[1]["turn_type"] == "answer"
    assert backup["model_usages"] == []
    assert _SENTINEL_REVIEW_TEXT not in json.dumps(backup, ensure_ascii=False)


def test_sorts_source_arrays_before_converting() -> None:
    natural = convert_review_history_record(_sample_payload())
    payload = _sample_payload()
    payload["data"]["speeches"].reverse()
    payload["data"]["qaRecords"].reverse()

    assert convert_review_history_record(payload) == natural


def test_groups_questions_by_root_and_keeps_follow_up_links() -> None:
    backup = convert_review_history_record(_sample_payload())
    groups = backup["question_groups"]

    assert [group["group_no"] for group in groups] == [1, 2, 3, 4, 5, 6]
    assert [group["title"] for group in groups[:2]] == [
        "请介绍你的项目。",
        "请说明个人贡献。",
    ]
    assert groups[0]["questions"][0]["question_text"] == "请介绍你的项目。"
    assert [question["id"] for question in groups[0]["questions"]] == [
        _qid(1),
        _qid(2),
        _qid(3),
    ]
    assert [question["question_type"] for question in groups[0]["questions"]] == [
        "main",
        "follow_up",
        "follow_up",
    ]
    assert [question["depth"] for question in groups[0]["questions"]] == [0, 1, 1]
    assert [question["parent_question_id"] for question in groups[0]["questions"]] == [
        None,
        _qid(1),
        _qid(1),
    ]
    assert [question["id"] for question in groups[1]["questions"]] == [_qid(4), _qid(5)]
    assert groups[1]["questions"][1]["parent_question_id"] == _qid(4)
    assert all(
        question["group_id"] == group["id"] for group in groups for question in group["questions"]
    )
    assert len({group["id"] for group in groups}) == 6
    assert all(group["severity"] == 3 and group["status"] == "open" for group in groups)
    assert all(group["updated_at"] == _at(120) for group in groups)

    long_group = groups[4]
    assert long_group["title"] == _LONG_QUESTION[:300]
    assert len(long_group["title"]) == 300
    assert long_group["questions"][0]["question_text"] == _LONG_QUESTION


def test_maps_unique_speech_matches_and_marks_unmatched_fallbacks() -> None:
    questions = _questions(convert_review_history_record(_sample_payload()))

    expected = {
        1: (1, 2),
        2: (3, 4),
        3: (5, 6),
        4: (7, 8),
        5: (9, 10),
    }
    for number, (question_turn, answer_turn) in expected.items():
        question = questions[_qid(number)]
        answer = question["answer"]
        assert question["source_turn_no"] == question_turn
        assert answer["source_turn_no"] == answer_turn
        metadata = answer["metadata_json"]
        assert metadata["question_speech_match"] == "unique"
        assert metadata["answer_speech_match"] == "unique"
        assert metadata["source_question_id"] == _qid(number)
        assert metadata["source_question_order"] == number - 1
        assert metadata["source_question_speech_id"] == _uuid(2000 + question_turn)
        assert metadata["source_answer_speech_id"] == _uuid(2000 + answer_turn)
        assert metadata["source_session_code"] == _SESSION_CODE
        assert metadata["source_question_at"] == question["updated_at"]
        assert metadata["source_answered_at"] == answer["updated_at"]
        assert metadata["source_question_order"] == number - 1

    deep_follow_up = questions[_qid(2)]["answer"]["metadata_json"]
    assert deep_follow_up["source_depth"] == 1
    assert deep_follow_up["source_root_question_id"] == _qid(1)
    assert deep_follow_up["source_asker_role"] == "expert"

    missing_question = questions[_qid(6)]
    assert missing_question["source_turn_no"] == 0
    assert missing_question["answer"]["source_turn_no"] == 11
    assert missing_question["answer"]["metadata_json"]["question_speech_match"] == "missing"
    assert missing_question["answer"]["metadata_json"]["source_question_speech_id"] is None

    duplicated_question = questions[_qid(7)]
    assert duplicated_question["source_turn_no"] == 0
    assert duplicated_question["answer"]["source_turn_no"] == 13
    metadata = duplicated_question["answer"]["metadata_json"]
    assert metadata["question_speech_match"] == "ambiguous"
    assert metadata["source_question_speech_id"] is None

    duplicated_answer = questions[_qid(9)]
    assert duplicated_answer["source_turn_no"] == 17
    assert duplicated_answer["answer"]["source_turn_no"] is None
    assert duplicated_answer["answer"]["metadata_json"]["answer_speech_match"] == "ambiguous"
    assert duplicated_answer["answer"]["metadata_json"]["source_answer_speech_id"] is None


def test_title_override_and_session_type_are_applied() -> None:
    backup = convert_review_history_record(
        _sample_payload(),
        title="  我的历史评审  ",
        session_type="defense",
    )

    assert backup["session"]["title"] == "我的历史评审"
    assert backup["session"]["session_type"] == "defense"
    for title in ("   ", "标" * 201):
        with pytest.raises(ReviewHistoryImportError, match="title"):
            convert_review_history_record(_sample_payload(), title=title)
    with pytest.raises(ReviewHistoryImportError, match="session_type"):
        convert_review_history_record(_sample_payload(), session_type="unknown")


def test_unanswered_question_is_kept_without_an_answer() -> None:
    payload = _sample_payload()
    _mutate_question(payload["data"], 1, "answer_text", None)
    _mutate_question(payload["data"], 1, "answered_at", None)

    backup = convert_review_history_record(payload)

    assert SessionBackupImport.model_validate(backup).model_dump(mode="json") == backup
    question = _questions(backup)[_qid(1)]
    assert question["answer"] is None
    assert question["question_text"] == "请介绍你的项目。"
    assert question["source_turn_no"] == 1
    assert question["updated_at"] == _at(2)
    assert summarize_backup(backup)["answered_questions"] == 8


def test_accepts_bare_data_and_rejects_failed_wrapper() -> None:
    payload = _sample_payload()
    assert convert_review_history_record(payload["data"]) == convert_review_history_record(payload)
    failed = deepcopy(payload)
    failed["success"] = False
    with pytest.raises(ReviewHistoryImportError, match="success"):
        convert_review_history_record(failed)


def _find_by_id(items: list[dict[str, Any]], value: str) -> dict[str, Any]:
    return next(item for item in items if item["id"] == value)


def _mutate_question(data: dict[str, Any], number: int, key: str, value: Any) -> None:
    _find_by_id(data["qaRecords"], _qid(number))[key] = value


@pytest.mark.parametrize(
    ("mutate", "expected_message"),
    [
        (
            lambda data: data["session"].update(status="processing"),
            "只转换状态为 completed",
        ),
        (
            lambda data: data["speeches"][0].update(speaker="teacher"),
            "不是受支持的发言方",
        ),
        (
            lambda data: _mutate_question(data, 1, "answer_text", "   "),
            "answer_text",
        ),
        (
            lambda data: _mutate_question(data, 2, "depth", 2),
            "只支持 0 或 1",
        ),
        (
            lambda data: _mutate_question(data, 2, "root_question_id", _uuid(9999)),
            "未指向同一场次的根问题",
        ),
        (
            lambda data: _mutate_question(data, 2, "id", _qid(1)),
            "id 重复",
        ),
    ],
)
def test_rejects_structurally_invalid_records(mutate: Any, expected_message: str) -> None:
    payload = _sample_payload()
    mutate(payload["data"])

    with pytest.raises(ReviewHistoryImportError) as error:
        convert_review_history_record(payload)

    assert expected_message in str(error.value)


def test_error_message_does_not_echo_source_text() -> None:
    payload = _sample_payload()
    _mutate_question(payload["data"], 1, "answer_text", "")

    with pytest.raises(ReviewHistoryImportError) as error:
        convert_review_history_record(payload)

    assert "我的项目是一个课程复习工具" not in str(error.value)
    assert "请介绍你的项目" not in str(error.value)


def test_cli_writes_backup_and_prints_content_free_summary(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    input_path = tmp_path / "detail.json"
    output_path = tmp_path / "nested" / "converted.json"
    input_path.write_text(
        json.dumps(_sample_payload(), ensure_ascii=False),
        encoding="utf-8",
    )

    assert main([str(input_path), str(output_path)]) == 0

    captured = capsys.readouterr()
    assert captured.err == ""
    assert "请介绍你的项目" not in captured.out
    summary = json.loads(captured.out)
    assert summary == {
        "session_id": _SESSION_ID,
        "title": "智能评审历史记录 · 2026-01-02 10:00",
        "session_type": "presentation",
        "transcript_turns": 19,
        "question_groups": 6,
        "questions": 9,
        "follow_up_questions": 3,
        "answered_questions": 9,
        "unmatched_question_speech": 2,
        "unmatched_answer_speech": 1,
    }
    assert json.loads(output_path.read_text(encoding="utf-8")) == convert_review_history_record(
        _sample_payload()
    )


def test_cli_does_not_write_output_for_invalid_input(tmp_path: Path) -> None:
    input_path = tmp_path / "detail.json"
    output_path = tmp_path / "converted.json"
    input_path.write_text('{"success": false, "data": {}}', encoding="utf-8")

    assert main([str(input_path), str(output_path)]) == 1
    assert not output_path.exists()


def test_converted_backup_imports_through_existing_api(client: TestClient) -> None:
    backup = convert_review_history_record(_sample_payload())

    response = client.post("/api/v1/sessions/import-backup", json=backup)

    assert response.status_code == 201, response.text
    imported = response.json()
    assert imported["id"] != _SESSION_ID
    assert imported["title"] == "智能评审历史记录 · 2026-01-02 10:00"
    assert imported["session_type"] == "presentation"
    assert imported["status"] == "ready"
    groups = sorted(imported["question_groups"], key=lambda group: group["group_no"])
    assert len(groups) == 6
    assert ([question["question_text"] for question in groups[0]["questions"]]) == [
        "请介绍你的项目。",
        "为什么选择这个方案？",
        "你如何验证？",
    ]
    assert sum(len(group["questions"]) for group in groups) == 9
    assert groups[0]["questions"][1]["answer"]["answer_text"] == "因为实现成本低。"

    detail = client.get(f"/api/v1/sessions/{imported['id']}")
    assert detail.status_code == 200
    assert detail.json()["title"] == imported["title"]
