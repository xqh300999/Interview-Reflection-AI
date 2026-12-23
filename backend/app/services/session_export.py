from collections.abc import Iterable

from app.models.session import DefenseSession, Question, QuestionGroup


def _inline(text: str) -> str:
    """Keep user-entered text on one Markdown heading line."""
    return " ".join(text.split())


def _question_heading(group_no: int, index: int, question: Question) -> str:
    label = "主问题" if question.depth == 0 else f"追问（第 {question.depth} 层）"
    edited = "（人工修订）" if question.is_user_edited else ""
    return f"### {group_no}.{index} {label}{edited}"


def _render_question(group_no: int, index: int, question: Question) -> list[str]:
    lines = [
        _question_heading(group_no, index, question),
        "",
        question.question_text.strip(),
        "",
        "**回答**",
        "",
    ]
    answer_text = question.answer.answer_text if question.answer else None
    if answer_text and answer_text.strip():
        lines.append(answer_text.strip())
    else:
        lines.append("_（暂无回答）_")
    lines.append("")
    return lines


def _render_group(group: QuestionGroup) -> Iterable[str]:
    edited = "是" if group.is_user_edited else "否"
    lines = [
        f"## {group.group_no}. {_inline(group.title)}",
        "",
        f"- 严重度：{group.severity}",
        f"- 状态：{group.status}",
        f"- 人工修订：{edited}",
        "",
    ]
    if group.questions:
        for index, question in enumerate(group.questions, start=1):
            lines.extend(_render_question(group.group_no, index, question))
    else:
        lines.extend(["_这个活动问题组没有活动问题。_", ""])
    return lines


def render_session_markdown(session: DefenseSession) -> str:
    """Render the active question cards as a self-contained Markdown report."""
    groups = session.question_groups
    question_count = sum(len(group.questions) for group in groups)
    lines = [
        f"# {_inline(session.title)}",
        "",
        "> 答辩错题本 · 复盘问题卡导出",
        "",
        f"- 创建时间：{session.created_at.isoformat()}",
        f"- 场次类型：{session.session_type}",
        f"- 场次状态：{session.status}",
        f"- 活动问题组：{len(groups)}",
        f"- 活动问题：{question_count}",
        "",
        "> 本文件只包含当前活动的问题组与问题。已删除内容、原始转写和内部标识不在导出范围内。",
        "",
    ]
    if not groups:
        lines.extend(["没有可导出的活动问题组。", ""])
    else:
        for group in groups:
            lines.extend(_render_group(group))
    return "\n".join(lines).rstrip() + "\n"
