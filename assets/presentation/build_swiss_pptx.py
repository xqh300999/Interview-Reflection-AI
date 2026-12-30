"""Build the editable, 23-slide PowerPoint from the Swiss deck-v2 outline.

Source of truth for wording and speaker notes: ``deck-v2/build_swiss_deck.py``.
The deck deliberately uses editable shapes and text instead of screenshot
slides, so the same material can be changed in PowerPoint before submission.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt


HERE = Path(__file__).resolve().parent
OUT = HERE / "defense-notebook-presentation-v1.0.pptx"

PAPER = "FAFAF8"
INK = "0A0A0A"
ACCENT = "002FA7"
GREY = "F0F0EE"
TEXT2 = "525252"
LINE = "D4D4D2"
ALERT = "FF5C00"
WHITE = "FFFFFF"
LIGHT_ON_BLUE = "E7EDFF"
MUTED_ON_BLUE = "C7D2FF"
SOFT_BLUE = "E9EEFA"

CN = "Microsoft YaHei"
LATIN = "Arial"
MONO = "Consolas"

W = 13.333
H = 7.5
X0 = 0.62
CW = 12.1
BODY_Y = 2.03
TOTAL = 23


def load_source_notes() -> list[dict]:
    spec = importlib.util.spec_from_file_location(
        "swiss_deck_v2_source", HERE / "deck-v2" / "build_swiss_deck.py"
    )
    if spec is None or spec.loader is None:
        raise SystemExit("Cannot load deck-v2/build_swiss_deck.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.NOTES


def rgb(value: str) -> RGBColor:
    return RGBColor.from_string(value)


def set_run_font(run, size: float, color: str, bold: bool = False,
                 italic: bool = False, font: str = LATIN) -> None:
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = rgb(color)
    rpr = run._r.get_or_add_rPr()
    rpr.set("lang", "zh-CN")
    ea = rpr.find(qn("a:ea"))
    if ea is None:
        ea = rpr.makeelement(qn("a:ea"), {})
        rpr.append(ea)
    ea.set("typeface", CN)


def add_text(slide, x, y, w, h, text, *, size=16, color=INK, bold=False,
             align="left", valign="top", font=LATIN, line=1.08,
             italic=False, margin=0, space_after=0, name=None):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        box.name = name
    tf = box.text_frame
    tf.clear()
    tf.margin_left = Inches(margin)
    tf.margin_right = Inches(margin)
    tf.margin_top = Inches(0)
    tf.margin_bottom = Inches(0)
    tf.word_wrap = True
    tf.vertical_anchor = {
        "top": MSO_ANCHOR.TOP,
        "middle": MSO_ANCHOR.MIDDLE,
        "bottom": MSO_ANCHOR.BOTTOM,
    }[valign]
    align_map = {
        "left": PP_ALIGN.LEFT,
        "center": PP_ALIGN.CENTER,
        "right": PP_ALIGN.RIGHT,
    }
    for idx, part in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align_map[align]
        p.line_spacing = line
        p.space_after = Pt(space_after)
        run = p.add_run()
        run.text = part
        set_run_font(run, size, color, bold=bold, italic=italic, font=font)
    return box


def add_rect(slide, x, y, w, h, fill=None, line=None, line_width=0.8,
             shape=MSO_SHAPE.RECTANGLE, name=None):
    box = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    # python-pptx's default autoshape carries a theme style whose effectRef
    # renders as a drop shadow in some viewers. We set every visual property
    # explicitly, so drop that style reference altogether.
    style = box._element.find(qn("p:style"))
    if style is not None:
        box._element.remove(style)
    if name:
        box.name = name
    if fill is None:
        box.fill.background()
    else:
        box.fill.solid()
        box.fill.fore_color.rgb = rgb(fill)
    if line is None:
        box.line.fill.background()
    else:
        box.line.color.rgb = rgb(line)
        box.line.width = Pt(line_width)
    box.shadow.inherit = False
    box.text_frame.text = ""
    return box


def add_line(slide, x, y, w, color=LINE, thickness=0.015):
    return add_rect(slide, x, y, w, thickness, fill=color)


def add_chrome(slide, n, section, left="答辩错题本 / 软件工程项目汇报",
               right=None, color="707070"):
    if right is None:
        right = f"{n:02d} / {TOTAL:02d} · {section}"
    add_text(slide, X0, 0.25, 6.1, 0.22, left, size=7.5, color=color)
    add_text(slide, 8.0, 0.25, 4.72, 0.22, right, size=7.5, color=color,
             align="right")


def add_footer(slide, note, meta="把问题留下来，把下一次讲清楚", light=False):
    line_color = "5175EE" if light else LINE
    text_color = MUTED_ON_BLUE if light else "6B6B6B"
    add_line(slide, X0, 6.88, CW, color=line_color)
    add_text(slide, X0, 6.96, 8.85, 0.28, note, size=7.6, color=text_color)
    add_text(slide, 9.35, 6.96, 3.37, 0.28, meta, size=7.6,
             color=text_color, align="right")


def add_header(slide, n, section, kicker, title, lead):
    add_chrome(slide, n, section)
    add_text(slide, X0, 0.50, CW, 0.24, kicker, size=8.4, color=ACCENT, bold=True,
             font=MONO)
    title_size = 30 if len(title) <= 34 else 27
    add_text(slide, X0, 0.79, CW, 0.58, title, size=title_size, color=INK,
             bold=True, line=1.02)
    add_text(slide, X0, 1.43, CW, 0.44, lead, size=14.2, color=TEXT2, line=1.13)


def add_image(slide, path, x, y, w=None, h=None, alt=""):
    kwargs = {}
    if w is not None:
        kwargs["width"] = Inches(w)
    elif h is not None:
        kwargs["height"] = Inches(h)
    pic = slide.shapes.add_picture(str(path), Inches(x), Inches(y), **kwargs)
    if alt:
        pic._element.nvPicPr.cNvPr.set("descr", alt)
        pic._element.nvPicPr.cNvPr.set("title", alt)
    return pic


def add_notes(slide, note: dict):
    lines = ["【本页时间】约 %.1f 分钟" % note["minutes"],
             "【这一页只记住】" + note["purpose"],
             "【讲稿】"]
    lines.extend(note["talk"])
    if note.get("transition"):
        lines.extend(["", "【过渡到下一页】" + note["transition"]])
    tf = slide.notes_slide.notes_text_frame
    tf.text = "\n".join(lines)


def build() -> None:
    notes = load_source_notes()
    if len(notes) != TOTAL:
        raise SystemExit(f"Expected {TOTAL} speaker-note entries, got {len(notes)}")

    prs = Presentation()
    prs.slide_width = Inches(W)
    prs.slide_height = Inches(H)
    blank = prs.slide_layouts[6]
    slides = [prs.slides.add_slide(blank) for _ in range(TOTAL)]
    image_dir = HERE / "deck-v2" / "images"

    # 01 — Cover
    s = slides[0]
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = rgb(ACCENT)
    add_chrome(s, 1, "封面", left="软件工程课程项目 / 项目汇报",
               right="2026.12.30 · 01 / 23", color=MUTED_ON_BLUE)
    add_rect(s, 11.25, 1.18, 1.45, 1.45, fill="0A3DC0", line="5B7AF0", line_width=0.8)
    add_rect(s, 11.33, 1.26, 1.29, 1.29, fill=None, line="8FA9FF", line_width=0.8)
    add_text(s, 11.32, 1.73, 1.32, 0.5, "23", size=46, color=WHITE, bold=True,
             align="center", font=MONO)
    add_text(s, X0, 1.62, 9.8, 0.3, "INTERVIEW REFLECTION AI · v0.1.0",
             size=9.3, color=MUTED_ON_BLUE, bold=True, font=MONO)
    add_text(s, X0, 1.89, 7.2, 2.7, "答辩\n错题本", size=76, color=WHITE, bold=True,
             line=0.87)
    add_text(s, X0, 4.87, 6.9, 1.1,
             "一个把面试和答辩里的问题留下来，再陪你重新回答一次的复盘工具。",
             size=18, color=LIGHT_ON_BLUE, line=1.25)
    add_text(s, X0, 6.72, 11.5, 0.3,
             "软件工程 · 课程两周 MVP     GitHub：Interview-Reflection-AI / v0.1.0",
             size=8.0, color=MUTED_ON_BLUE, font=MONO)
    add_notes(s, notes[0])

    # 02 — Agenda
    s = slides[1]
    add_header(s, 2, "汇报顺序", "汇报顺序", "先看清问题、方案、工程与证据",
               "四个部分各回答一个问题：为什么做、做成什么、怎么做、怎么证明。")
    items = [
        ("01", "WHY", "为什么做", "把被追问的瞬间留下来。", "从真实答辩样本出发，确定用户、场景和边界。"),
        ("02", "WHAT", "做成什么", "从导入，到复习。", "把原始记录变成问题卡，再变成一次更好的回答。"),
        ("03", "HOW", "怎么做", "每一层都有职责。", "Next.js、FastAPI、数据库和 AI 约束。"),
        ("04", "PROOF", "怎么证明", "拿出可复核的证据。", "测试、隔离环境、发布包，也说明还没验证什么。"),
    ]
    for i, (no, en, zh, line_txt, desc) in enumerate(items):
        x = X0 + i * 3.07
        add_line(s, x, 2.0, 2.83, color=ACCENT, thickness=0.025)
        add_text(s, x, 2.17, 0.8, 0.5, no, size=30, color=ACCENT, bold=True, font=MONO)
        add_text(s, x, 2.76, 2.78, 0.25, en, size=8.5, color=TEXT2, font=MONO, bold=True)
        add_text(s, x, 3.05, 2.78, 0.42, zh, size=20, bold=True)
        add_text(s, x, 3.52, 2.78, 0.4, line_txt, size=15, color=ACCENT, bold=True)
        add_text(s, x, 3.98, 2.72, 1.1, desc, size=12.3, color=TEXT2, line=1.35)
    add_footer(s, "一次汇报只讲一条主线：真实答辩记录 → 可复习的问题卡 → 可验证的工程交付。")
    add_notes(s, notes[1])

    # 03 — Problem statement
    s = slides[2]
    add_chrome(s, 3, "用户问题")
    add_text(s, X0, 0.92, 8.0, 0.28, "01 / 被问住之后", size=9.5,
             color=ACCENT, bold=True, font=MONO)
    add_text(s, X0, 1.43, CW, 1.85, "被问住的瞬间，\n两天后只剩一句「没答好」。",
             size=42, bold=True, line=0.98)
    add_text(s, X0, 4.48, 10.6, 1.05,
             "复盘需要留下当时的问题、回答和追问。没有这些证据，下一次只能凭印象重写记忆。",
             size=18.5, color=TEXT2, line=1.3)
    add_footer(s, "面试复盘不是再写一篇总结；它要把下一次能说清楚的动作留下来。")
    add_notes(s, notes[2])

    # 04 — Real sample
    s = slides[3]
    add_header(s, 4, "真实样本", "真实样本", "一份 54 分 49 秒的答辩，拆出 20 个问题组",
               "我把一段脱敏后的课程答辩记录按发言顺序整理。问题反复落在证据、取舍、个人贡献和边界四类方向上。")
    stats = [("54:49", "一段脱敏课程答辩记录"), ("约50", "条发言"), ("39", "个提问"),
             ("20", "个问题组"), ("19", "条追问")]
    for i, (num, label) in enumerate(stats):
        x = X0 + i * 2.42
        add_line(s, x, 1.98, 2.23, color=ACCENT, thickness=0.02)
        add_text(s, x, 2.12, 2.3, 0.7, num, size=42 if i == 0 else 40,
                 color=ACCENT, bold=True, font=MONO)
        add_text(s, x, 2.79, 2.27, 0.5, label, size=10.4, color=TEXT2)
    insights = [("证据", "“你怎么证明它更快？”"), ("取舍", "“为什么不选另一个方案？”"),
                ("个人贡献", "“哪一部分是你做的？”"), ("边界", "“失败和异常怎么处理？”")]
    for i, (name, sample) in enumerate(insights):
        x = X0 + i * 3.07
        add_line(s, x, 4.06, 2.8, color="AEB8CB", thickness=0.012)
        add_text(s, x, 4.20, 2.75, 0.35, name, size=17.5, bold=True, color=ACCENT)
        add_text(s, x, 4.67, 2.75, 0.85, sample, size=13.7, color=INK, italic=True, line=1.25)
    add_footer(s, "样本只保留统计摘要，不把原始个人答辩内容复制进产品或公开仓库。")
    add_notes(s, notes[3])

    # 05 — Three missing pieces
    s = slides[4]
    add_header(s, 5, "问题", "问题", "复盘常停在原地，因为三样信息没有留下来",
               "用户缺的不是一份漂亮的总结，而是能回看、能修改、能比较的原始材料。")
    add_rect(s, X0, BODY_Y, 4.1, 4.32, fill=ACCENT)
    add_text(s, 0.86, 2.24, 3.55, 0.25, "WHY THE LOOP BREAKS", size=8.2,
             color=MUTED_ON_BLUE, bold=True, font=MONO)
    add_text(s, 0.86, 2.68, 3.45, 1.9, "复盘没有\n可回看的\n证据", size=31,
             color=WHITE, bold=True, line=0.96)
    add_text(s, 0.86, 5.05, 3.45, 1.05,
             "如果原话、追问和重答都没有留下，复盘只能靠印象重写。下一次遇到同一问题，也未必答得更清楚。",
             size=12.0, color=LIGHT_ON_BLUE, line=1.35)
    forces = [
        ("01", "原话记不清", "只剩“当时没答好”的印象，想不起自己具体怎么回答。"),
        ("02", "追问链断了", "问题被压成一问一答的摘要，看不出老师沿着哪条论证继续追问。"),
        ("03", "变化没留下", "重写一遍就覆盖旧版本，之后看不见自己到底补了什么。"),
    ]
    for i, (no, title, desc) in enumerate(forces):
        y = 2.02 + i * 1.46
        add_line(s, 5.06, y, 7.66, color=LINE)
        add_text(s, 5.07, y + 0.16, 0.6, 0.42, no, size=15, color=ACCENT, bold=True, font=MONO)
        add_text(s, 5.78, y + 0.12, 6.9, 0.4, title, size=22, bold=True)
        add_text(s, 5.78, y + 0.58, 6.72, 0.65, desc, size=12.8, color=TEXT2, line=1.3)
    add_footer(s, "目标用户：正在准备保研、考研、求职或课程答辩的在校生与应届生。")
    add_notes(s, notes[4])

    # 06 — Three actions
    s = slides[5]
    add_header(s, 6, "产品思路", "产品思路", "三个动作，组成一条可持续的复盘闭环",
               "产品不追求替你答得更漂亮；它负责把材料留下来，把练习安排清楚。")
    cards = [
        ("01", "留下", "CAPTURE", "导入文字或音频，保留原始问答、说话人和来源。", "先有原话，再谈分析。"),
        ("02", "看清", "UNDERSTAND", "拆成问题组、主问题和追问，再标出薄弱点。", "把“没答好”变成具体问题。"),
        ("03", "练会", "REHEARSE", "文字重答、自评、待复习队列，安排下一次练习。", "下一次开口时有新答案。"),
    ]
    for i, (no, zh, en, desc, end) in enumerate(cards):
        x = X0 + i * 4.04
        primary = i == 0
        add_rect(s, x, BODY_Y, 3.82, 4.32, fill=ACCENT if primary else GREY)
        fg = WHITE if primary else INK
        fg2 = LIGHT_ON_BLUE if primary else TEXT2
        add_text(s, x + 0.25, 2.21, 3.3, 0.25, no, size=9, color=fg2, bold=True, font=MONO)
        add_text(s, x + 0.25, 2.52, 3.3, 0.65, zh, size=32, color=fg, bold=True)
        add_text(s, x + 0.25, 3.24, 3.3, 0.25, en, size=8.5, color=fg2, font=MONO)
        add_text(s, x + 0.25, 3.70, 3.18, 1.15, desc, size=14, color=fg, line=1.32)
        add_line(s, x + 0.25, 5.23, 3.18, color="6D89DF" if primary else LINE)
        add_text(s, x + 0.25, 5.44, 3.22, 0.55, end, size=12.1, color=fg2, italic=True, line=1.2)
    add_footer(s, "首版只围着“文字或音频复盘”展开，不做实时面试提示，也不生成隐藏式标准答案。")
    add_notes(s, notes[5])

    # 07 — Two input paths
    s = slides[6]
    add_header(s, 7, "输入", "输入", "两种输入，共用同一套数据结构",
               "文字可以直接提取；音频先转写，再经过一次用户确认。两条路最终都落到问题组、问题和追问。")
    panels = [(X0, "INPUT A / TEXT", "文字记录", GREY, False,
               [("01", "粘贴或整理问答文本"), ("02", "按说话人标签分段"), ("03", "结构化提取问题与追问")],
               "支持“用户 / AI 评审 / 教授 / 专家”等说话人标签。提取前还可以补一段背景信息。"),
              (6.73, "INPUT B / AUDIO", "复盘音频", ACCENT, True,
               [("01", "上传文件或浏览器录音"), ("02", "后台分段转写"),
                ("03", "编辑清洗稿并主动审核"), ("04", "点击“应用”才写入问题卡")],
               "转写是可编辑文本。AI 审核只生成草稿；只有用户点击“应用”后才进入正式数据。")]
    for x, label, title, fill, light, steps, note_txt in panels:
        add_rect(s, x, BODY_Y, 5.95, 3.48, fill=fill)
        fg = WHITE if light else INK
        fg2 = LIGHT_ON_BLUE if light else TEXT2
        add_text(s, x + 0.24, 2.20, 5.4, 0.25, label, size=8.1, color=fg2,
                 bold=True, font=MONO)
        add_text(s, x + 0.24, 2.49, 5.4, 0.5, title, size=24, color=fg, bold=True)
        for i, (no, st) in enumerate(steps):
            yy = 3.12 + i * 0.45
            add_text(s, x + 0.24, yy, 0.36, 0.3, no, size=12.5, color=fg2, bold=True, font=MONO)
            add_text(s, x + 0.71, yy - 0.01, 4.95, 0.3, st, size=12.7, color=fg)
        add_text(s, x + 0.24, 5.00 if light else 4.67, 5.38, 0.65, note_txt,
                 size=10.0, color=fg2, line=1.3)
    add_line(s, X0, 5.70, CW, color=ACCENT, thickness=0.018)
    add_text(s, X0, 5.80, CW, 0.35,
             "共同产物：问题组 / 问题 / 追问 / 来源 / 原回答",
             size=12.5, color=ACCENT, bold=True)
    add_footer(s, "默认不自动触发 AI 审核；转写和清洗稿保存在对应的音频记录下，随音频删除。")
    add_notes(s, notes[6])

    # 08 — Five-step loop
    s = slides[7]
    add_header(s, 8, "完整闭环", "完整闭环", "一条记录，要走完五个学习动作",
               "每一步都有可见的产物，后一步才能接着走。问题卡不是终点，复习和下一轮重答才是。")
    loop = [("01", "导入", "留下原始问答和音频转写。"), ("02", "提取", "草稿写问题组、主问题与追问。"),
            ("03", "确认", "编辑或应用后，才成为正式卡片。"), ("04", "重答", "原答保留，新回答单独成版本。"),
            ("05", "复习", "进入待复习队列，记录掌握与跳过。")]
    for i, (no, title, desc) in enumerate(loop):
        x = X0 + i * 2.42
        add_line(s, x, 2.0, 2.15, color=ACCENT, thickness=0.022)
        add_text(s, x, 2.18, 1.2, 0.5, no, size=29, color=ACCENT, bold=True, font=MONO)
        add_text(s, x, 2.79, 2.18, 0.4, title, size=21, bold=True)
        add_text(s, x, 3.31, 2.18, 0.75, desc, size=12.8, color=TEXT2, line=1.3)
        if i < 4:
            add_text(s, x + 2.16, 2.12, 0.22, 0.4, "→", size=18, color="A8B0C0", bold=True, align="center")
    add_rect(s, X0, 4.65, CW, 0.78, fill=GREY)
    add_text(s, 0.87, 4.82, 0.55, 0.32, "产物", size=10.5, color=ACCENT, bold=True)
    add_text(s, 1.53, 4.82, 8.85, 0.32,
             "场次 → 问题组 → 问题卡 → 重答版本 → 复习任务与历史", size=11.0, color=INK)
    add_text(s, 10.52, 4.82, 1.9, 0.32, "再次复盘", size=10.5, color=ACCENT, bold=True, align="right")
    add_footer(s, "跨场次的高频主题与复习重点，只在这些记录之上汇总；不是能力评分。")
    add_notes(s, notes[7])

    # 09 — Capability map
    s = slides[8]
    add_header(s, 9, "功能", "功能", "六项能力，对应流程里的六个节点",
               "阅读顺序很简单：从原始问答，到问题卡、重答、复习，再到跨场次的重复问题。")
    caps = [
        ("01", "文字 / 音频导入", "文字直接提取；音频分段转写，保留可编辑的清洗稿。"),
        ("02", "问题组与追问链", "主问题、追问和原回答分开保存，能沿追问继续回看。"),
        ("03", "AI 审核草稿", "清洗稿和问题组草稿先存；用户确认并应用后才写正式数据。"),
        ("04", "重答与自评", "每次重答独立版本；对照结论、证据和边界补充。"),
        ("05", "待复习与历史", "待复习、已掌握、跳过；保留复习操作历史。"),
        ("06", "跨场次汇总", "高频主题至少出现在两个场次；复习重点按未掌握和严重度排序。"),
    ]
    for i, (no, title, desc) in enumerate(caps):
        col = i % 3
        row = i // 3
        x = X0 + col * 4.07
        y = 2.03 + row * 2.16
        add_line(s, x, y, 3.8, color=ACCENT if row == 0 else "9BA9CC", thickness=0.018)
        add_text(s, x, y + 0.14, 0.5, 0.3, no, size=10.5, color=ACCENT, bold=True, font=MONO)
        add_text(s, x, y + 0.46, 3.8, 0.4, title, size=19, bold=True)
        add_text(s, x, y + 0.95, 3.67, 0.8, desc, size=12.3, color=TEXT2, line=1.32)
    add_footer(s, "问题类型、考察方向和严重度都可人工修改；主动 AI 诊断只补缺失的复习任务，不覆盖人工修改。")
    add_notes(s, notes[8])

    # 10 — Home screen
    s = slides[9]
    add_header(s, 10, "界面", "界面", "打开首页，先看见下一步要练什么",
               "首页把待复习问题、本周掌握和模型用量放在前面。截图里的数字来自隔离测试，不来自真实用户。")
    pic = add_image(s, image_dir / "home.png", X0, BODY_Y + 0.03, w=7.02,
                    alt="答辩错题本首页：待复习、掌握和模型调用概览截图")
    add_line(s, X0, 6.03, 7.02, color=LINE)
    add_text(s, X0, 6.10, 7.02, 0.25,
             "首页截图｜隔离环境的浏览器 E2E，数据为合成记录", size=8.2, color=TEXT2)
    for i, (num, label) in enumerate([("4", "待复习问题"), ("4", "本周已掌握"), ("7", "累计模型调用")]):
        x = 7.92 + i * 1.61
        add_text(s, x, 2.02, 1.55, 0.7, num, size=34, color=ACCENT, bold=True, font=MONO)
        add_text(s, x, 2.67, 1.55, 0.3, label, size=9.6, color=TEXT2)
    add_text(s, 7.92, 3.29, 4.74, 1.6,
             "首页先回答“今天练什么”，再把成本、调用和复习入口放在同一张工作台上。",
             size=15.0, color=INK, line=1.33)
    add_line(s, 7.92, 5.18, 4.62, color=LINE)
    add_text(s, 7.92, 5.34, 4.7, 0.9,
             "待复习、本周已掌握、模型调用都在同一页；数字只是测试环境里的合成记录。",
             size=11.2, color=TEXT2, line=1.35)
    add_footer(s, "开发环境默认 SQLite，容器验证使用 PostgreSQL；数据都保存在本机配置的数据库。")
    add_notes(s, notes[9])

    # 11 — Question card
    s = slides[10]
    add_header(s, 11, "问题卡", "问题卡", "一张问题卡，把当时的回答和追问放在一起",
               "卡片以问题为中心组织材料：原回答、追问、考察方向、反思和重答都能从这里回到原场次。")
    add_image(s, image_dir / "question-card.png", X0, BODY_Y + 0.04, h=3.96,
              alt="问题卡与语音反思界面截图，显示主问题、追问、原回答和语音反思入口")
    add_rect(s, X0, BODY_Y + 0.04, 5.12, 3.96, fill=None, line=LINE, line_width=0.8)
    details = [
        ("01", "原回答", "保留当时的说法，并标出“已人工修改”。"),
        ("02", "追问链", "主问题、追问和来源放在同一处，不用在聊天记录里翻找。"),
        ("03", "类型 / 考察方向 / 严重度", "AI 可以建议，用户可以改；卡片会显示修改标记。"),
        ("04", "语音反思", "浏览器可以录音或上传音频；转写后仍可人工修改。"),
        ("05", "AI 审核草稿", "清洗稿与问题组草稿先以待确认状态出现，应用后才写问题卡。"),
    ]
    for i, (no, title, desc) in enumerate(details):
        y = 2.03 + i * 0.88
        add_line(s, 5.98, y, 6.73, color=LINE if i else ACCENT, thickness=0.014 if i else 0.018)
        add_text(s, 5.99, y + 0.10, 0.35, 0.3, no, size=9.6, color=ACCENT, bold=True, font=MONO)
        add_text(s, 6.37, y + 0.08, 6.2, 0.3, title, size=16.1, bold=True)
        add_text(s, 6.37, y + 0.42, 6.24, 0.35, desc, size=11.2, color=TEXT2)
    add_footer(s, "录音只用于当前问题的语音反思；复盘音频走另一条流程，保存在本机私有目录。")
    add_notes(s, notes[10])

    # 12 — Data model
    s = slides[11]
    add_header(s, 12, "数据模型", "数据模型", "四个核心实体，让复盘能回看也能继续",
               "场次保存原始材料；问题组和问题组织学习内容；历史记录保留变化。")
    entities = [
        ("01 / SESSION", "场次", "一次面试或答辩。", ["标题、时间、来源", "原始文本 / 音频记录", "状态与删除标记"]),
        ("02 / GROUP", "问题组", "围绕同一个问题的讨论集合。", ["标题、状态、优先级", "主问题与追问", "人工修改标记"]),
        ("03 / QUESTION", "问题", "可以单独练习的一张卡。", ["原回答与问题类型", "考察方向、严重度", "来源、反思、重答"]),
        ("04 / HISTORY", "记录", "每次复盘留下新的版本。", ["复习任务与修改历史", "重答版本与自评", "调用与导航路径"]),
    ]
    for i, (key, title, desc, bullets) in enumerate(entities):
        x = X0 + i * 3.07
        add_line(s, x, 2.0, 2.8, color=ACCENT, thickness=0.022)
        add_text(s, x, 2.18, 2.78, 0.25, key, size=8.1, color=ACCENT, bold=True, font=MONO)
        add_text(s, x, 2.47, 2.78, 0.4, title, size=24, bold=True)
        add_text(s, x, 2.95, 2.72, 0.55, desc, size=12.6, color=TEXT2)
        add_text(s, x, 3.66, 2.76, 1.35, "\n".join("• " + b for b in bullets),
                 size=11.8, color=INK, line=1.45)
    add_line(s, X0, 5.55, CW, color=LINE)
    add_text(s, X0, 5.66, CW, 0.35,
             "场次 1 : N 问题组 · 问题组 1 : N 问题 · 问题 1 : N 记录",
             size=13.4, color=ACCENT, bold=True, font=MONO)
    add_text(s, X0, 6.06, CW, 0.35,
             "追问也是一个问题，指向它的主问题。历史、版本和人工修改都附着在问题之下。",
             size=12.0, color=TEXT2)
    add_footer(s, "删除分两种：软删除可恢复；永久擦除会移除场次及其关联数据。")
    add_notes(s, notes[11])

    # 13 — Re-answer history
    s = slides[12]
    add_header(s, 13, "重答", "重答", "重答保留原答，对比才有依据",
               "用户重新写一遍，系统把每次回答存成单独版本；进步由自己对照证据来记录。")
    add_rect(s, X0, BODY_Y, 5.25, 2.3, fill=GREY)
    add_text(s, 0.86, 2.21, 4.7, 0.25, "ORIGINAL / 原回答", size=8.1, color=TEXT2, bold=True, font=MONO)
    add_text(s, 0.86, 2.51, 4.7, 1.0, "保留当时\n说过的话", size=24, bold=True, line=1.0)
    add_text(s, 0.86, 3.57, 4.7, 0.65,
             "从哪里开始回答、举了什么例子、漏掉了哪条边界，都留在原版本里。",
             size=11.7, color=TEXT2, line=1.25)
    add_rect(s, 6.66, BODY_Y, 6.06, 2.3, fill=ACCENT)
    add_text(s, 6.90, 2.21, 5.5, 0.25, "REHEARSE / 新回答", size=8.1, color=MUTED_ON_BLUE,
             bold=True, font=MONO)
    add_text(s, 6.90, 2.51, 5.5, 1.0, "重新组织\n一次答案", size=24, color=WHITE, bold=True, line=1.0)
    add_text(s, 6.90, 3.57, 5.45, 0.65,
             "新回答独立保存。可以修改结论、补充证据、重写边界，也可以只补一句话。",
             size=11.7, color=LIGHT_ON_BLUE, line=1.25)
    add_text(s, 5.98, 2.81, 0.55, 0.5, "→", size=26, color=ACCENT, bold=True, align="center")
    for i, (name, desc) in enumerate([
        ("结论", "这次先说什么？有没有把主张说完整？"),
        ("证据", "举了什么案例、数字或实现细节来支撑？"),
        ("边界", "有没有说明限制、取舍和失败时的处理？"),
    ]):
        x = X0 + i * 4.07
        add_line(s, x, 4.70, 3.8, color="AEB8CB", thickness=0.014)
        add_text(s, x, 4.85, 3.8, 0.35, name, size=21, color=ACCENT, bold=True)
        add_text(s, x, 5.34, 3.75, 0.85, desc, size=12.9, color=TEXT2, line=1.32)
    add_footer(s, "没有 AI 打分。系统保存版本和展示对比，是否进步由用户自己记录。")
    add_notes(s, notes[12])

    # 14 — Review center
    s = slides[13]
    add_header(s, 14, "复习", "复习", "复习中心把需要练的问题排在前面",
               "跨场次看重复出现的主题；复习重点把未掌握的问题放在前面。这里显示的是学习优先级，不是 AI 能力评分。")
    add_image(s, image_dir / "review-center.png", X0, BODY_Y + 0.03, w=7.02,
              alt="复习中心：跨场次高频主题、复习重点和待复习队列截图")
    add_line(s, X0, 6.03, 7.02, color=LINE)
    add_text(s, X0, 6.10, 7.02, 0.25,
             "复习中心｜只统计未删除的场次、问题组和问题", size=8.2, color=TEXT2)
    for i, (num, label) in enumerate([("4", "待复习问题"), ("4", "活跃场次"), ("3", "高频主题")]):
        x = 7.92 + i * 1.61
        add_text(s, x, 2.02, 1.55, 0.7, num, size=34, color=ACCENT, bold=True, font=MONO)
        add_text(s, x, 2.67, 1.55, 0.3, label, size=9.6, color=TEXT2)
    add_text(s, 7.92, 3.29, 4.74, 1.8,
             "高频主题展示重复出现的问题；复习重点按“未掌握”和“严重度”排序，表示学习优先级。",
             size=14.7, color=INK, line=1.34)
    add_line(s, 7.92, 5.18, 4.62, color=LINE)
    add_text(s, 7.92, 5.34, 4.7, 0.9,
             "至少出现在两个场次才算高频；同一题的重复标签只计一次。",
             size=11.2, color=TEXT2, line=1.35)
    add_footer(s, "高频主题要求至少出现在两个场次；同一题的重复标签只计一次。待复习与先跳过合为未掌握，已掌握不计。")
    add_notes(s, notes[13])

    # 15 — AI guardrails
    s = slides[14]
    add_header(s, 15, "AI 约束", "AI 约束", "模型输出先进入草稿区，正式数据要用户确认",
               "AI 可以拆分、清洗和生成候选草稿；不能绕过校验，也不能自动覆盖人工修改。")
    guards = [
        ("01", "手动触发", "导入、审核、诊断、复习重点刷新都需要用户点击。没有后台自动改数据。"),
        ("02", "结构化校验", "问题、引用字段和来源要对得上；不合法输出不会写成正式记录。"),
        ("03", "用户确认", "审核草稿可编辑；通过后仍需“应用草稿”才写入场次与问题卡。"),
        ("04", "失败可查", "记录任务、模型、token、耗时和估算费用；失败调用也会保留。"),
    ]
    for i, (no, title, desc) in enumerate(guards):
        x = X0 + i * 3.07
        add_line(s, x, 2.0, 2.82, color=ACCENT, thickness=0.022)
        add_text(s, x, 2.16, 0.4, 0.25, no, size=10.5, color=ACCENT, bold=True, font=MONO)
        add_text(s, x, 2.52, 2.79, 0.55, title, size=20.2, bold=True)
        add_text(s, x, 3.30, 2.77, 1.75, desc, size=12.8, color=TEXT2, line=1.38)
    add_footer(s, "默认 LLM_PROVIDER=mock 时，文字类任务走本地规则；复盘音频转写仍调用百炼 ASR，需要本地密钥。")
    add_notes(s, notes[14])

    # 16 — Architecture
    s = slides[15]
    add_header(s, 16, "架构", "架构", "浏览器、服务端、存储和模型，各有职责",
               "前端不直接接触密钥；模型通过服务端配置选择，业务规则集中在 API。")
    boxes = [
        ("CLIENT / 7 PAGES", "Next.js 16.4", "首页、新建、问题卡、反思，\n重答、复习与详情入口。", None, INK),
        ("API / SERVER", "FastAPI · Python 3.13", "接口校验、事务、状态机、配额与调用前估算。", ACCENT, WHITE),
        ("MODEL / PROVIDER", "可替换的模型接入", "文字任务默认 Mock，可选百炼；复盘音频走 Qwen3-ASR-Flash。", None, INK),
    ]
    for i, (tag, title, desc, fill, fg) in enumerate(boxes):
        x = X0 + i * 4.13
        add_rect(s, x, BODY_Y, 3.67, 1.72, fill=fill, line=None if fill else LINE)
        fg2 = LIGHT_ON_BLUE if fill else TEXT2
        add_text(s, x + 0.18, 2.20, 3.3, 0.22, tag, size=7.6, color=fg2, bold=True, font=MONO)
        add_text(s, x + 0.18, 2.58, 3.32, 0.45, title, size=18.0, color=fg, bold=True)
        add_text(s, x + 0.18, 3.11, 3.28, 0.46, desc, size=10.7, color=fg if fill is None else LIGHT_ON_BLUE, line=1.25)
        if i < 2:
            add_text(s, x + 3.71, 2.60, 0.38, 0.5, "→", size=24, color=ACCENT, bold=True, align="center")
    lower = [
        ("DATA", "SQLite / PostgreSQL", "SQLAlchemy 2 + Alembic，17 个迁移；两种数据库都实测。"),
        ("PRIVATE", "本机音频目录", "复盘音频按场次私有保存，不进入 JSON 导出或备份。"),
    ]
    for i, (tag, title, desc) in enumerate(lower):
        x = X0 + i * 6.15
        add_rect(s, x, 4.02, 5.95, 1.45, fill=GREY)
        add_text(s, x + 0.20, 4.17, 5.5, 0.22, tag, size=7.6, color=ACCENT, bold=True, font=MONO)
        add_text(s, x + 0.20, 4.46, 5.55, 0.38, title, size=18, bold=True)
        add_text(s, x + 0.20, 4.90, 5.55, 0.45, desc, size=11.2, color=TEXT2, line=1.25)
    add_footer(s, "开发测试默认 SQLite（隔离数据库），发布验证使用 Docker Compose 与 PostgreSQL 16 容器。")
    add_notes(s, notes[15])

    # 17 — Monolith decision
    s = slides[16]
    add_header(s, 17, "技术取舍", "技术取舍", "现在用模块化单体，不引入微服务",
               "这是一个课程两周 MVP，关键是把数据一致性和交付成本控制住，不是把部署图做得更大。")
    why = [
        ("01", "事务简单", "场次、问题组、重答和复习记录在一个数据库里。一次操作需要一起成功或一起回滚。"),
        ("02", "交付成本低", "离线包只需要 API、Web、PostgreSQL 三枚镜像，启动就是一条 Compose 命令。"),
        ("03", "有证据再加", "当前没有多团队并行、独立扩缩容或明确的队列瓶颈。先保留一个可测的系统。"),
    ]
    for i, (no, title, desc) in enumerate(why):
        x = X0 + i * 4.07
        add_text(s, x, 1.99, 2.0, 0.85, no, size=55, color=ACCENT, bold=True, font=MONO)
        add_text(s, x, 2.97, 3.70, 0.5, title, size=24, bold=True)
        add_text(s, x, 3.64, 3.68, 1.75, desc, size=13.3, color=TEXT2, line=1.38)
        add_line(s, x, 5.45, 3.65, color="AEB8CB", thickness=0.014)
    add_text(s, X0, 5.62, CW, 0.4,
             "等有了明确的容量边界或多团队边界，再从瓶颈处拆出去。",
             size=15.5, color=ACCENT, bold=True)
    add_footer(s, "已做的验证：隔离 PostgreSQL 下 20 并发、30 分钟混合负载、重启持久化，以及迁移失败后的事务回滚。")
    add_notes(s, notes[16])

    # 18 — Cost and privacy
    s = slides[17]
    add_header(s, 18, "成本与隐私", "成本与隐私", "成本和隐私，都落在具体的限制上",
               "不把“以后可能会贵”留给供应商账单。调用前检查配额和估算费用，音频和密钥留在本地。")
    ledger = [
        ("5 次", "单场调用上限", "一场最多调用五次模型，超过后拒绝新的调用。"),
        ("1 元", "单场估算费用上限", "按调用前估算校验；一次请求超限就不发起。"),
        ("20 元", "全库演示预算", "跨场次累计估算；到达上限后拒绝新的调用。"),
        ("0 次", "发布验证付费调用", "离线包验证全程没有调用真实 LLM 或付费 ASR。"),
    ]
    for i, (num, label, desc) in enumerate(ledger):
        y = 1.98 + i * 0.67
        add_line(s, X0, y, CW, color=LINE if i else ACCENT, thickness=0.014 if i else 0.018)
        add_text(s, X0, y + 0.15, 1.4, 0.42, num, size=27.0, color=ACCENT, bold=True, font=MONO)
        add_text(s, 2.0, y + 0.20, 3.11, 0.3, label, size=15.2, bold=True)
        add_text(s, 5.53, y + 0.22, 7.05, 0.3, desc, size=11.8, color=TEXT2)
    priv = [
        ("密钥", "只在本地 .env；不进仓库、日志或镜像。"),
        ("复盘音频", "保存在本机私有目录；不进 JSON 导出或备份。"),
        ("用户控制", "Markdown / JSON 可导出；整场永久擦除需要输入标题确认。"),
    ]
    for i, (title, desc) in enumerate(priv):
        x = X0 + i * 4.08
        add_line(s, x, 4.90, 3.78, color="AEB8CB", thickness=0.012)
        add_text(s, x, 5.02, 3.76, 0.32, title, size=14.0, bold=True, color=ACCENT)
        add_text(s, x, 5.43, 3.74, 0.8, desc, size=11.6, color=TEXT2, line=1.28)
    add_footer(s, "显示的是调用前估算，不是供应商账单；失败的调用也计数，但不记估算费用。")
    add_notes(s, notes[17])

    # 19 — Verification
    s = slides[18]
    add_header(s, 19, "验证", "验证", "把“能运行”拆成可以复核的数字",
               "测试、端到端流程和发布包分别验证。它们覆盖不同层，不能互相替代。")
    kpis = [
        ("160", "后端测试通过", "pytest，3 条非阻断警告"),
        ("27/27", "浏览器 E2E 通过", "隔离 SQLite / Mock / 本地 ASR stub"),
        ("17", "数据库迁移", "head f8c2d4e6a1b3"),
        ("3/3", "发布容器健康", "API / Web / PostgreSQL 16"),
    ]
    for i, (num, name, note) in enumerate(kpis):
        x = X0 + i * 3.07
        add_line(s, x, 1.98, 2.82, color=ACCENT, thickness=0.02)
        add_text(s, x, 2.13, 2.86, 0.72, num, size=45, color=ACCENT, bold=True, font=MONO)
        add_text(s, x, 2.91, 2.8, 0.3, name, size=14.0, bold=True)
        add_text(s, x, 3.30, 2.8, 0.33, note, size=10.3, color=TEXT2)
    checks = [
        ("ruff check backend", "通过；ESLint 通过。"),
        ("离线包", "解压后加载三枚镜像；清空容器与卷可重新启动，17 个迁移自动应用。"),
        ("发布包冒烟", "Mock 导入生成 1 个问题组，场次进入 ready；重启后数据仍在。"),
    ]
    for i, (label, desc) in enumerate(checks):
        y = 3.93 + i * 0.67
        add_line(s, X0, y, CW, color=LINE)
        add_text(s, X0, y + 0.14, 2.55, 0.3, label, size=12.0, color=ACCENT, bold=True)
        add_text(s, 3.20, y + 0.14, 9.5, 0.45, desc, size=12.1, color=INK)
    add_footer(s, "口径：160 passed / ruff 通过（12-29）；E2E 27/27（12-28，隔离套件）。发布包冒烟未重跑容器内浏览器 E2E。")
    add_notes(s, notes[18])

    # 20 — Boundaries
    s = slides[19]
    add_header(s, 20, "边界", "边界", "已经验证的，和还没有验证的",
               "把通过项和边界分开写，答辩时才不会被追问打破。")
    add_rect(s, X0, BODY_Y, 5.98, 3.95, fill=GREY)
    add_rect(s, 6.73, BODY_Y, 5.99, 3.95, fill=None, line=ALERT, line_width=1.2)
    add_text(s, 0.86, 2.21, 5.4, 0.25, "VERIFIED / 已验证", size=8.1, color=ACCENT,
             bold=True, font=MONO)
    add_text(s, 0.86, 2.55, 5.4, 0.45, "能拿出来复核的", size=22, bold=True)
    add_text(s, 0.86, 3.22, 5.38, 2.45,
             "• 课程两周 MVP 九条验收：9/9 通过（D046）。\n"
             "• 离线包解压、校验、加载镜像、启动三容器并健康检查。\n"
             "• 空卷自动迁移 17 步；重启后场次与音频哨兵文件仍在。\n"
             "• 隔离 PostgreSQL 16：20 并发、30 分钟混合负载、迁移失败回滚。",
             size=12.5, color=INK, line=1.38, space_after=6)
    add_text(s, 6.97, 2.21, 5.4, 0.25, "OPEN / 边界", size=8.1, color=ALERT,
             bold=True, font=MONO)
    add_text(s, 6.97, 2.55, 5.4, 0.45, "还没有证明的", size=22, bold=True)
    add_text(s, 6.97, 3.22, 5.38, 1.75,
             "• 真实 LLM 与 ASR 的语义质量、速度分布和成本偏差。\n"
             "• 多实例并发、长期运行、生产备份与监控。",
             size=12.5, color=INK, line=1.38, space_after=8)
    add_footer(s, "课程 MVP 验收通过不等于生产级 SaaS；未验证项也是下一步的边界。")
    add_notes(s, notes[19])

    # 21 — Timeline
    s = slides[20]
    add_header(s, 21, "交付过程", "交付过程", "从 11 月 15 日到 12 月 29 日，一条可追溯的交付线",
               "不是等到最后一天才“整体测试”：每个阶段都有可运行产物、测试和文档。")
    timeline = [
        ("2026.11.15", "立项：先确定事后复盘", "记录需求、范围与验收标准；把“实时面试辅助”排除在首版外。"),
        ("2026.12.24", "课程两周 MVP 9/9", "D046 逐条核对九条验收标准，演示视频和 Docker 链路已交付。"),
        ("2026.12.25", "隔离 PostgreSQL 验证", "20 并发、重启持久化、迁移失败回滚与 30 分钟混合负载。"),
        ("2026.12.29", "自测、许可与 v0.1.0", "160 tests、27/27 E2E；MIT、AI 使用说明与离线部署包公开发布。"),
    ]
    for i, (date, title, desc) in enumerate(timeline):
        y = 1.99 + i * 0.97
        add_line(s, X0, y, CW, color=ACCENT if i == 0 else LINE, thickness=0.014 if i else 0.018)
        add_text(s, X0, y + 0.17, 1.8, 0.35, date, size=14.6, color=ACCENT, bold=True, font=MONO)
        add_text(s, 2.50, y + 0.10, 9.9, 0.36, title, size=18.0, bold=True)
        add_text(s, 2.50, y + 0.50, 10.0, 0.33, desc, size=12.1, color=TEXT2)
    add_footer(s, "公开仓库：github.com/xqh300999/Interview-Reflection-AI；v0.1.0 同时提供 MIT 许可与离线部署包。")
    add_notes(s, notes[20])

    # 22 — AI use
    s = slides[21]
    add_header(s, 22, "AI 使用说明", "AI 使用说明", "AI 参与实现，验收和责任由项目负责人承担",
               "对外需要说清楚谁做了什么，以及哪些内容经过人工审查。这里只写能核实的事实。")
    roles = [
        (X0, GREY, False, "AI / ASSISTANCE", "AI 参与实现与草稿", [
            "主要使用 DeepSeek Harness 编程代理做需求梳理、方案草稿与代码实现。",
            "测试与 E2E 脚本、文档初稿、PPT 版式与文字草稿。",
            "演示视频旁白由本地 TTS 生成；不是真人录音。",
            "使用的工具、素材来源和生成方式在 docs/16 留档。",
        ], "AI 产出经过测试、人工检查与筛选后才进入交付。"),
        (6.73, ACCENT, True, "OWNER / RESPONSIBILITY", "项目负责人负责范围和验收", [
            "确定做什么、不做什么，以及验收标准和成本边界。",
            "运行、查看界面与文档，决定哪一版可以发布。",
            "决定是否公开仓库、是否调用真实模型与第三方服务。",
            "对最终交付负责；不把 AI 草稿直接当作完成结果。",
        ], "提交记录只对应 GitHub 账号，不能据此推定真实署名。"),
    ]
    for x, fill, light, label, title, bullets, foot in roles:
        add_rect(s, x, BODY_Y, 5.96, 3.95, fill=fill)
        fg = WHITE if light else INK
        fg2 = LIGHT_ON_BLUE if light else TEXT2
        add_text(s, x + 0.24, 2.19, 5.45, 0.24, label, size=8.0, color=fg2, bold=True, font=MONO)
        add_text(s, x + 0.24, 2.48, 5.46, 0.43, title, size=20, color=fg, bold=True)
        add_text(s, x + 0.24, 3.07, 5.45, 2.2,
                 "\n".join("• " + b for b in bullets),
                 size=11.6, color=fg, line=1.34, space_after=5)
        add_text(s, x + 0.24, 5.38, 5.45, 0.42, foot, size=10.4, color=fg2, italic=True)
    add_footer(s, "完整说明见 docs/16-project-summary.md；协助者的姓名与分工由负责人按实际情况补充。")
    add_notes(s, notes[21])

    # 23 — Closing
    s = slides[22]
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = rgb(ACCENT)
    add_chrome(s, 23, "谢谢", left="答辩错题本 / v0.1.0", right="23 / 23 · 谢谢",
               color=MUTED_ON_BLUE)
    add_text(s, X0, 1.24, 6.0, 0.28, "CLOSING / 2026.12.30", size=8.3,
             color=MUTED_ON_BLUE, bold=True, font=MONO)
    add_text(s, X0, 1.68, 7.0, 1.85, "把没答好的问题，\n留到下一次讲清楚。",
             size=39, color=WHITE, bold=True, line=1.02)
    add_text(s, X0, 4.22, 6.4, 1.15,
             "我做完了课程 MVP 的一条完整闭环。下一步，是找更多真实使用者，观察它是否真的有用。",
             size=15.0, color=LIGHT_ON_BLUE, line=1.35)
    add_text(s, X0, 6.09, 6.7, 0.28,
             "答辩错题本 · Interview Reflection AI · MIT", size=8.5,
             color=MUTED_ON_BLUE, font=MONO)
    close_points = [
        ("01 / TODAY", "v0.1.0 已经可以拿到", "公开仓库、MIT 许可、离线部署包、演示视频。"),
        ("02 / PROOF", "160 tests · 27/27 E2E", "9/9 条课程 MVP 验收；发布包三容器健康。"),
        ("03 / NEXT", "真实使用，再决定下一步", "真实模型效果、录音质量、长期运行与真实用户反馈。"),
    ]
    for i, (label, title, desc) in enumerate(close_points):
        y = 1.28 + i * 1.42
        add_line(s, 7.78, y, 4.94, color="5175EE")
        add_text(s, 7.78, y + 0.10, 4.6, 0.22, label, size=8.0, color=MUTED_ON_BLUE,
                 bold=True, font=MONO)
        add_text(s, 7.78, y + 0.40, 4.85, 0.35, title, size=18.5, color=WHITE, bold=True)
        add_text(s, 7.78, y + 0.81, 4.85, 0.4, desc, size=11.4, color=LIGHT_ON_BLUE, line=1.3)
    add_text(s, 7.78, 5.92, 4.9, 0.5, "谢谢，欢迎提问。", size=21.5, color=WHITE, bold=True)
    add_footer(s, "公开仓库 github.com/xqh300999/Interview-Reflection-AI · 工程文档、离线包与演示视频见 GitHub Releases",
               meta="答辩错题本 · 2026.12.30", light=True)
    add_notes(s, notes[22])

    # Document properties are useful when the file is uploaded as coursework.
    prs.core_properties.title = "答辩错题本｜软件工程项目汇报"
    prs.core_properties.subject = "课程两周 MVP 交付汇报 · v0.1.0"
    prs.core_properties.author = "答辩错题本项目"
    prs.core_properties.keywords = "答辩错题本, 面试复盘, 软件工程, v0.1.0"
    prs.core_properties.comments = "23 页；每页含讲稿备注。"

    prs.save(OUT)
    print(f"Saved {OUT.name}: {OUT.stat().st_size:,} bytes, {len(prs.slides)} slides")


if __name__ == "__main__":
    build()
