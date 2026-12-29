"""Convert a saved external review-history record into a local session backup.

The converter is a pure function over already-read JSON: it does not access the
network, the database, or any model provider. The source record and converted
backup contain private text, so callers must keep both under a Git-ignored
directory.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any
from uuid import NAMESPACE_URL, UUID, uuid5

from pydantic import ValidationError

from app.schemas.session_backup import SessionBackupImport

_SUPPORTED_SESSION_TYPES = frozenset({"defense", "interview", "mock", "presentation"})
_ASKER_ROLES = frozenset({"professor", "expert", "reviewer"})
_SUPPORTED_DEPTHS = frozenset({0, 1})
_SPEECH_SPEAKERS = {"student": "user", "ai": "reviewer"}
_SPEECH_LABELS = {"student": "用户", "ai": "AI 评审"}
_NAMESPACE = uuid5(NAMESPACE_URL, "https://local.invalid/review-history-import/v1")


class ReviewHistoryImportError(ValueError):
    """A record cannot be converted; messages never include source text."""


@dataclass(frozen=True)
class _SourceSpeech:
    id: UUID
    segment_order: int
    speaker: str
    content: str


@dataclass(frozen=True)
class _SourceQuestion:
    id: UUID
    question_order: int
    depth: int
    root_question_id: UUID | None
    text: str
    answer_text: str | None
    asker_role: str
    question_at: datetime
    answered_at: datetime | None


def _field(value: Mapping[str, Any], key: str, path: str) -> Any:
    if key not in value:
        raise ReviewHistoryImportError(f"缺少字段 {path}。")
    return value[key]


def _mapping(value: Any, path: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise ReviewHistoryImportError(f"{path} 必须是对象。")
    return value


def _list(value: Any, path: str) -> list[Any]:
    if not isinstance(value, list):
        raise ReviewHistoryImportError(f"{path} 必须是数组。")
    return value


def _text(value: Any, path: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ReviewHistoryImportError(f"{path} 必须是非空字符串。")
    return value


def _integer(value: Any, path: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ReviewHistoryImportError(f"{path} 必须是整数。")
    return value


def _uuid(value: Any, path: str) -> UUID:
    if isinstance(value, UUID):
        return value
    if not isinstance(value, str):
        raise ReviewHistoryImportError(f"{path} 必须是 UUID 字符串。")
    try:
        return UUID(value)
    except ValueError:
        raise ReviewHistoryImportError(f"{path} 必须是 UUID 字符串。") from None


def _datetime(value: Any, path: str) -> datetime:
    if isinstance(value, datetime):
        return value
    if not isinstance(value, str) or not value.strip():
        raise ReviewHistoryImportError(f"{path} 必须是 ISO 8601 时间字符串。")
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        raise ReviewHistoryImportError(f"{path} 必须是 ISO 8601 时间字符串。") from None


def _extract_data(payload: Mapping[str, Any]) -> Mapping[str, Any]:
    if not isinstance(payload, Mapping):
        raise ReviewHistoryImportError("输入必须是 JSON 对象。")
    if "success" in payload and payload["success"] is not True:
        raise ReviewHistoryImportError("接口响应 success 不为 true，不能转换该记录。")
    data = payload.get("data", payload)
    return _mapping(data, "data")


def _parse_speeches(
    raw_speeches: list[Any],
    source_session_code: str,
) -> list[_SourceSpeech]:
    speeches: list[_SourceSpeech] = []
    seen_ids: set[UUID] = set()
    seen_orders: set[int] = set()
    for index, raw in enumerate(raw_speeches):
        path = f"data.speeches[{index}]"
        item = _mapping(raw, path)
        speech_id = _uuid(_field(item, "id", f"{path}.id"), f"{path}.id")
        if speech_id in seen_ids:
            raise ReviewHistoryImportError(f"{path}.id 重复。")
        seen_ids.add(speech_id)
        if (
            _text(_field(item, "session_id", f"{path}.session_id"), f"{path}.session_id")
            != source_session_code
        ):
            raise ReviewHistoryImportError(f"{path}.session_id 与待转换场次不一致。")
        order = _integer(
            _field(item, "segment_order", f"{path}.segment_order"),
            f"{path}.segment_order",
        )
        if order < 0:
            raise ReviewHistoryImportError(f"{path}.segment_order 不能为负数。")
        if order in seen_orders:
            raise ReviewHistoryImportError(f"{path}.segment_order 重复。")
        seen_orders.add(order)
        speaker = _text(_field(item, "speaker", f"{path}.speaker"), f"{path}.speaker")
        if speaker not in _SPEECH_SPEAKERS:
            raise ReviewHistoryImportError(f"{path}.speaker 不是受支持的发言方。")
        content = _text(_field(item, "content", f"{path}.content"), f"{path}.content")
        speeches.append(
            _SourceSpeech(
                id=speech_id,
                segment_order=order,
                speaker=speaker,
                content=content,
            )
        )
    speeches.sort(key=lambda speech: speech.segment_order)
    return speeches


def _parse_questions(raw_questions: list[Any], source_session_code: str) -> list[_SourceQuestion]:
    questions: list[_SourceQuestion] = []
    seen_ids: set[UUID] = set()
    seen_orders: set[int] = set()
    for index, raw in enumerate(raw_questions):
        path = f"data.qaRecords[{index}]"
        item = _mapping(raw, path)
        question_id = _uuid(_field(item, "id", f"{path}.id"), f"{path}.id")
        if question_id in seen_ids:
            raise ReviewHistoryImportError(f"{path}.id 重复。")
        seen_ids.add(question_id)
        if (
            _text(_field(item, "session_id", f"{path}.session_id"), f"{path}.session_id")
            != source_session_code
        ):
            raise ReviewHistoryImportError(f"{path}.session_id 与待转换场次不一致。")
        question_order = _integer(
            _field(item, "question_order", f"{path}.question_order"),
            f"{path}.question_order",
        )
        if question_order < 0:
            raise ReviewHistoryImportError(f"{path}.question_order 不能为负数。")
        if question_order in seen_orders:
            raise ReviewHistoryImportError(f"{path}.question_order 重复。")
        seen_orders.add(question_order)
        depth = _integer(_field(item, "depth", f"{path}.depth"), f"{path}.depth")
        if depth not in _SUPPORTED_DEPTHS:
            raise ReviewHistoryImportError(f"{path}.depth 只支持 0 或 1。")
        raw_root = item.get("root_question_id")
        root_id = None if raw_root is None else _uuid(raw_root, f"{path}.root_question_id")
        asker_role = _text(
            _field(item, "question_source", f"{path}.question_source"),
            f"{path}.question_source",
        )
        if asker_role not in _ASKER_ROLES:
            raise ReviewHistoryImportError(f"{path}.question_source 不是受支持的提问方。")
        raw_answer_text = _field(item, "answer_text", f"{path}.answer_text")
        raw_answered_at = _field(item, "answered_at", f"{path}.answered_at")
        if raw_answer_text is None and raw_answered_at is None:
            answer_text = None
            answered_at = None
        else:
            answer_text = _text(raw_answer_text, f"{path}.answer_text")
            answered_at = _datetime(raw_answered_at, f"{path}.answered_at")
        questions.append(
            _SourceQuestion(
                id=question_id,
                question_order=question_order,
                depth=depth,
                root_question_id=root_id,
                text=_text(
                    _field(item, "question_text", f"{path}.question_text"),
                    f"{path}.question_text",
                ),
                answer_text=answer_text,
                asker_role=asker_role,
                question_at=_datetime(
                    _field(item, "question_at", f"{path}.question_at"),
                    f"{path}.question_at",
                ),
                answered_at=answered_at,
            )
        )

    questions.sort(key=lambda question: question.question_order)
    by_id = {question.id: question for question in questions}
    for index, question in enumerate(questions):
        if question.depth == 0:
            if question.root_question_id is not None:
                raise ReviewHistoryImportError(
                    f"data.qaRecords[{index}].root_question_id 在深度 0 时必须为空。"
                )
            continue
        root = by_id.get(question.root_question_id) if question.root_question_id else None
        if root is None or root.depth != 0:
            raise ReviewHistoryImportError(
                f"data.qaRecords[{index}].root_question_id 未指向同一场次的根问题。"
            )
    return questions


def _derived_id(kind: str, source_id: UUID) -> UUID:
    return uuid5(_NAMESPACE, f"{kind}:{source_id}")


def _match_speech(
    speech_index: Mapping[tuple[str, str], list[tuple[int, UUID]]],
    role: str,
    text: str,
) -> tuple[int | None, UUID | None, str]:
    matches = speech_index.get((role, text.strip()), [])
    if len(matches) == 1:
        sequence_no, speech_id = matches[0]
        return sequence_no, speech_id, "unique"
    if matches:
        return None, None, "ambiguous"
    return None, None, "missing"


def _turn_type(role: str, text: str) -> str:
    if role == "reviewer" and ("?" in text or "？" in text):
        return "question"
    if role == "user":
        return "answer"
    return "statement"


def _describe_validation_error(exc: ValidationError) -> str:
    details: list[str] = []
    for error in exc.errors(include_url=False, include_context=False, include_input=False):
        location = ".".join(str(part) for part in error.get("loc", ()))
        message = str(error.get("msg", "校验失败"))
        details.append(f"{location}: {message}" if location else message)
        if len(details) == 3:
            break
    return "；".join(details) or "校验失败"


def convert_review_history_record(
    payload: Mapping[str, Any],
    *,
    title: str | None = None,
    session_type: str = "presentation",
) -> dict[str, Any]:
    """Convert one saved history detail response into a single-session backup."""

    if session_type not in _SUPPORTED_SESSION_TYPES:
        raise ReviewHistoryImportError("session_type 不是本项目支持的场次类型。")
    data = _extract_data(payload)
    session = _mapping(_field(data, "session", "data.session"), "data.session")
    session_id = _uuid(_field(session, "id", "data.session.id"), "data.session.id")
    source_code = _text(
        _field(session, "session_id", "data.session.session_id"),
        "data.session.session_id",
    )
    source_status = _text(
        _field(session, "status", "data.session.status"),
        "data.session.status",
    )
    if source_status != "completed":
        raise ReviewHistoryImportError("只转换状态为 completed 的历史记录。")
    created_at = _datetime(
        _field(session, "created_at", "data.session.created_at"),
        "data.session.created_at",
    )
    updated_at = _datetime(
        _field(session, "updated_at", "data.session.updated_at"),
        "data.session.updated_at",
    )
    started_at = _datetime(
        _field(session, "started_at", "data.session.started_at"),
        "data.session.started_at",
    )
    if title is None:
        resolved_title = f"智能评审历史记录 · {started_at.strftime('%Y-%m-%d %H:%M')}"
    else:
        resolved_title = title.strip()
    if not resolved_title or len(resolved_title) > 200:
        raise ReviewHistoryImportError("title 必须是 1 到 200 个字符的文本。")

    speeches = _parse_speeches(
        _list(_field(data, "speeches", "data.speeches"), "data.speeches"),
        source_code,
    )
    questions = _parse_questions(
        _list(_field(data, "qaRecords", "data.qaRecords"), "data.qaRecords"),
        source_code,
    )

    turns: list[dict[str, Any]] = []
    speech_index: dict[tuple[str, str], list[tuple[int, UUID]]] = {}
    blocks: list[str] = []
    for sequence_no, speech in enumerate(speeches, start=1):
        role = _SPEECH_SPEAKERS[speech.speaker]
        label = _SPEECH_LABELS[speech.speaker]
        turns.append(
            {
                "id": str(speech.id),
                "session_id": str(session_id),
                "sequence_no": sequence_no,
                "speaker_role": role,
                "speaker_label": label,
                "text": speech.content,
                "turn_type": _turn_type(role, speech.content),
            }
        )
        speech_index.setdefault((role, speech.content.strip()), []).append((sequence_no, speech.id))
        blocks.append(f"{label}\n{speech.content}")

    groups: list[dict[str, Any]] = []
    for group_no, root in enumerate(
        (question for question in questions if question.depth == 0),
        start=1,
    ):
        group_id = _derived_id("question-group", root.id)
        members = [root]
        members.extend(
            question
            for question in questions
            if question.root_question_id == root.id and question.depth != 0
        )
        members.sort(key=lambda question: question.question_order)
        group_questions: list[dict[str, Any]] = []
        for question in members:
            question_sequence, question_speech_id, question_match = _match_speech(
                speech_index,
                "reviewer",
                question.text,
            )
            answer_sequence: int | None = None
            answer_speech_id: UUID | None = None
            answer_match: str | None = None
            if question.answer_text is not None:
                answer_sequence, answer_speech_id, answer_match = _match_speech(
                    speech_index,
                    "user",
                    question.answer_text,
                )
            metadata = {
                "source": "external-review-history",
                "source_record_id": str(session_id),
                "source_session_code": source_code,
                "source_question_id": str(question.id),
                "source_question_order": question.question_order,
                "source_depth": question.depth,
                "source_root_question_id": (
                    str(question.root_question_id)
                    if question.root_question_id is not None
                    else None
                ),
                "source_asker_role": question.asker_role,
                "source_question_at": question.question_at.isoformat(),
                "source_answered_at": (
                    question.answered_at.isoformat() if question.answered_at is not None else None
                ),
                "source_question_speech_id": (
                    str(question_speech_id) if question_speech_id is not None else None
                ),
                "source_answer_speech_id": (
                    str(answer_speech_id) if answer_speech_id is not None else None
                ),
                "question_speech_match": question_match,
                "answer_speech_match": answer_match,
            }
            answer_payload: dict[str, Any] | None = None
            if question.answer_text is not None and question.answered_at is not None:
                answer_payload = {
                    "id": str(_derived_id("answer", question.id)),
                    "question_id": str(question.id),
                    "source_turn_no": answer_sequence,
                    "answer_text": question.answer_text,
                    "summary": None,
                    "metadata_json": metadata,
                    "is_user_edited": False,
                    "updated_at": question.answered_at.isoformat(),
                }
            group_questions.append(
                {
                    "id": str(question.id),
                    "group_id": str(group_id),
                    "parent_question_id": (
                        str(question.root_question_id) if question.depth != 0 else None
                    ),
                    "source_turn_no": question_sequence or 0,
                    "depth": question.depth,
                    "question_text": question.text,
                    "asker_role": question.asker_role,
                    "question_type": "main" if question.depth == 0 else "follow_up",
                    "intent_codes": [],
                    "severity": 3,
                    "is_user_edited": False,
                    "updated_at": question.question_at.isoformat(),
                    "deleted_at": None,
                    "answer": answer_payload,
                    "review_task": None,
                    "retry_answers": [],
                    "reflection": None,
                    "review_events": [],
                }
            )
        groups.append(
            {
                "id": str(group_id),
                "session_id": str(session_id),
                "group_no": group_no,
                "title": root.text.strip()[:300],
                "severity": 3,
                "status": "open",
                "is_user_edited": False,
                "updated_at": updated_at.isoformat(),
                "deleted_at": None,
                "questions": group_questions,
            }
        )

    backup = {
        "session": {
            "id": str(session_id),
            "title": resolved_title,
            "session_type": session_type,
            "status": "ready",
            "budget_limit": None,
            "raw_text": "\n\n".join(blocks),
            "created_at": created_at.isoformat(),
            "updated_at": updated_at.isoformat(),
            "deleted_at": None,
        },
        "transcript_turns": turns,
        "question_groups": groups,
        "model_usages": [],
        "export_version": 2,
        "exported_at": None,
        "includes_deleted": False,
    }
    try:
        validated = SessionBackupImport.model_validate(backup)
    except ValidationError as exc:
        raise ReviewHistoryImportError(
            "转换结果未通过导入格式校验：" + _describe_validation_error(exc)
        ) from None
    return validated.model_dump(mode="json")


def summarize_backup(backup: Mapping[str, Any]) -> dict[str, Any]:
    """Return content-free counts for CLI output and verification records."""

    groups = backup.get("question_groups", [])
    questions = [
        question
        for group in groups
        if isinstance(group, Mapping)
        for question in group.get("questions", [])
        if isinstance(question, Mapping)
    ]
    answers = [
        question["answer"] for question in questions if isinstance(question.get("answer"), Mapping)
    ]
    return {
        "session_id": backup["session"]["id"],
        "title": backup["session"]["title"],
        "session_type": backup["session"]["session_type"],
        "transcript_turns": len(backup.get("transcript_turns", [])),
        "question_groups": len(groups),
        "questions": len(questions),
        "follow_up_questions": sum(
            1 for question in questions if question.get("question_type") == "follow_up"
        ),
        "answered_questions": len(answers),
        "unmatched_question_speech": sum(
            1 for question in questions if question.get("source_turn_no") == 0
        ),
        "unmatched_answer_speech": sum(
            1 for answer in answers if answer.get("source_turn_no") is None
        ),
    }


def _build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="把已保存的智能评审历史详情 JSON 转换为本地可导入的单场备份。",
        epilog="输入与输出都含隐私正文，只能保存到 Git 忽略的私有目录。",
    )
    parser.add_argument("input", type=Path, help="历史详情响应 JSON 文件")
    parser.add_argument("output", type=Path, help="转换后的单场备份 JSON 文件")
    parser.add_argument("--title", default=None, help="可选：覆盖默认场次标题")
    parser.add_argument(
        "--session-type",
        choices=sorted(_SUPPORTED_SESSION_TYPES),
        default="presentation",
        help="本项目场次类型（默认 presentation）",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = _build_argument_parser().parse_args(argv)
    if args.input.resolve() == args.output.resolve():
        print("转换失败：输入和输出不能是同一个文件。", file=sys.stderr)
        return 2
    try:
        payload = json.loads(args.input.read_text(encoding="utf-8"))
        backup = convert_review_history_record(
            payload,
            title=args.title,
            session_type=args.session_type,
        )
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            json.dumps(backup, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    except json.JSONDecodeError:
        print("转换失败：输入不是合法 JSON。", file=sys.stderr)
        return 1
    except ReviewHistoryImportError as exc:
        print(f"转换失败：{exc}", file=sys.stderr)
        return 1
    except OSError:
        print("转换失败：输入或输出文件无法读写。", file=sys.stderr)
        return 1
    print(json.dumps(summarize_backup(backup), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
