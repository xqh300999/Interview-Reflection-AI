import re
from difflib import SequenceMatcher

from app.schemas.transcript import TranscriptTurnPreview

SPEAKER_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"^用户$"), "user"),
    (re.compile(r"^AI\s*评审$"), "reviewer"),
    (re.compile(r"^教授$"), "professor"),
    (re.compile(r"^专家$"), "expert"),
    (re.compile(r"^评审$"), "reviewer"),
    (re.compile(r"^面试官$"), "reviewer"),
]

STRUCTURED_ROLE_PATTERN = re.compile(
    r"^(教授|专家|评审|面试官)\s*·\s*第\s*(\d+)\s*题$"
)
QUESTION_ROLES = {"reviewer", "professor", "expert"}


def _display_role(label: str) -> str:
    return {
        "教授": "教授",
        "专家": "专家",
        "评审": "评审",
        "面试官": "面试官",
    }.get(label, label)


def _structured_role(label: str) -> str:
    return {
        "教授": "professor",
        "专家": "expert",
        "评审": "reviewer",
        "面试官": "reviewer",
    }[label]


def _speaker_role(line: str) -> str | None:
    normalized = line.strip()
    for pattern, role in SPEAKER_PATTERNS:
        if pattern.match(normalized):
            return role
    return None


def parse_speaker_blocks(raw_text: str) -> list[TranscriptTurnPreview]:
    lines = raw_text.replace("\r\n", "\n").split("\n")
    turns: list[TranscriptTurnPreview] = []

    current_label: str | None = None
    current_role: str | None = None
    current_lines: list[str] = []

    def flush_turn() -> None:
        nonlocal current_label, current_role, current_lines
        text = "\n".join(current_lines).strip()
        if current_label and current_role and text:
            turns.append(
                TranscriptTurnPreview(
                    sequence_no=len(turns) + 1,
                    speaker_label=current_label,
                    speaker_role=current_role,
                    text=text,
                )
            )
        current_label = None
        current_role = None
        current_lines = []

    for line in lines:
        role = _speaker_role(line)
        if role:
            flush_turn()
            current_label = line.strip()
            current_role = role
            current_lines = []
            continue

        if current_role:
            current_lines.append(line)

    flush_turn()
    return turns


def parse_structured_qa(raw_text: str) -> list[TranscriptTurnPreview]:
    normalized = raw_text.replace("\r\n", "\n")
    marker_index = normalized.rfind("\n问答记录\n")
    if marker_index < 0 and not normalized.startswith("问答记录\n"):
        return []

    section = (
        normalized[marker_index + 1 :]
        if marker_index >= 0
        else normalized
    )
    lines = section.split("\n")[1:]
    turns: list[TranscriptTurnPreview] = []
    mode: str | None = None
    buffer: list[str] = []
    role_label = "评审"
    role = "reviewer"
    group_no: int | None = None
    pending_group_no: int | None = None

    def flush(mode_to_flush: str) -> None:
        nonlocal buffer, role_label, role, group_no, pending_group_no
        text = "\n".join(buffer).strip()
        if mode_to_flush == "question" and text:
            turns.append(
                TranscriptTurnPreview(
                    sequence_no=len(turns) + 1,
                    speaker_label=_display_role(role_label),
                    speaker_role=role,
                    text=text,
                    group_no=group_no,
                )
            )
        elif mode_to_flush == "answer" and text:
            turns.append(
                TranscriptTurnPreview(
                    sequence_no=len(turns) + 1,
                    speaker_label="用户",
                    speaker_role="user",
                    text=text,
                    group_no=group_no,
                )
            )
        buffer = []
        pending_group_no = None

    for line in lines:
        stripped = line.strip()
        if stripped == "Q":
            if mode:
                flush(mode)
            mode = "question"
            buffer = []
            role_label = "评审"
            role = "reviewer"
            group_no = pending_group_no
            continue

        if stripped == "A":
            if mode == "question":
                flush("question")
            mode = "answer"
            buffer = []
            continue

        role_match = STRUCTURED_ROLE_PATTERN.match(stripped)
        if role_match and mode == "question":
            role_label = role_match.group(1)
            role = _structured_role(role_label)
            group_no = int(role_match.group(2))
            continue

        if stripped == "追问":
            continue

        if mode:
            buffer.append(line)

    if mode:
        flush(mode)

    return turns


def _normalize_for_similarity(text: str) -> str:
    return re.sub(r"[\s，。！？、,.!?;；:：\"'“”‘’（）()]+", "", text).lower()


def deduplicate_turns(
    turns: list[TranscriptTurnPreview],
) -> list[TranscriptTurnPreview]:
    unique: list[TranscriptTurnPreview] = []
    seen: list[tuple[str, str]] = []

    for turn in turns:
        normalized = _normalize_for_similarity(turn.text)
        duplicate = False

        for existing_role, existing_text in seen:
            if existing_role != turn.speaker_role:
                continue
            if normalized == existing_text:
                duplicate = True
                break
            if (
                len(normalized) >= 30
                and len(existing_text) >= 30
                and SequenceMatcher(None, normalized, existing_text).ratio() >= 0.96
            ):
                duplicate = True
                break

        if duplicate:
            continue

        seen.append((turn.speaker_role, normalized))
        unique.append(
            turn.model_copy(update={"sequence_no": len(unique) + 1})
        )

    return unique


def parse_transcript(raw_text: str) -> list[TranscriptTurnPreview]:
    structured = parse_structured_qa(raw_text)
    if structured:
        return structured
    return deduplicate_turns(parse_speaker_blocks(raw_text))


def count_question_turns(turns: list[TranscriptTurnPreview]) -> int:
    return sum(
        1
        for turn in turns
        if turn.speaker_role in QUESTION_ROLES
        and ("?" in turn.text or "？" in turn.text)
    )
