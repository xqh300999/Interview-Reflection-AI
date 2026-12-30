# -*- coding: utf-8 -*-
"""Build the legacy 2026-12-28 26-slide defense deck (python-pptx).

Run from the repository root with any Python environment that has
python-pptx and Pillow installed:
    python assets/presentation/build_deck.py

The current submitted PPTX is the 23-slide editable Swiss version built by
``build_swiss_pptx.py``. This older source is kept for the 26-page notes
material and writes to a separate file so it cannot overwrite the current
presentation. See README.md for the offline build and PDF-export notes.
"""
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt
from pptx.oxml.xmlchemy import OxmlElement

from deck_content import SLIDES

HERE = Path(__file__).resolve().parent
SHOTS = HERE / "screenshots"
OUT = HERE / "defense-notebook-presentation-legacy-26p.pptx"

# Palette: warm paper, dark green ink, teal/mint, one orange accent.
INK = "132F2B"
DARK = "102B29"
PANEL = "173D38"
PANEL_LINE = "315D55"
TEAL = "0C6B5F"
TEAL_DARK = "0A5148"
MINT = "D7EDE5"
MINT_2 = "EAF4EF"
PAPER = "F6F3EC"
CARD = "FFFDF7"
LINE = "DCD5C8"
MUTED = "657570"
ORANGE = "C86125"
ORANGE_LIGHT = "F8E6D6"
WHITE = "FFFFFF"

FONT = "Microsoft YaHei"
FONT_EN = "Arial"


def rgb(value: str) -> RGBColor:
    return RGBColor.from_string(value)


def style_run(run, size: float, color: str, bold: bool = False,
              font: str = FONT, italic: bool = False) -> None:
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = rgb(color)
    # East Asian text needs an explicit <a:ea> typeface; otherwise Office can
    # silently fall back to a different font.
    rpr = run._r.get_or_add_rPr()
    ea = rpr.find(qn("a:ea"))
    if ea is None:
        ea = OxmlElement("a:ea")
        rpr.append(ea)
    ea.set("typeface", font)


def para(text: str, size: float = 18, color: str = INK, bold: bool = False,
         *, align=PP_ALIGN.LEFT, line: float = 1.08, before: float = 0,
         after: float = 0, font: str = FONT, italic: bool = False) -> dict:
    return {
        "text": text, "size": size, "color": color, "bold": bold,
        "align": align, "line": line, "before": before, "after": after,
        "font": font, "italic": italic,
    }


def add_text(slide, x, y, w, h, paragraphs, *, anchor=MSO_ANCHOR.TOP,
             margins=(0.0, 0.0, 0.0, 0.0), rotation: float = 0):
    """Add a text box. All dimensions are inches."""
    if isinstance(paragraphs, dict):
        paragraphs = [paragraphs]
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Inches(margins[0])
    tf.margin_right = Inches(margins[1])
    tf.margin_top = Inches(margins[2])
    tf.margin_bottom = Inches(margins[3])
    for i, item in enumerate(paragraphs):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = item.get("align", PP_ALIGN.LEFT)
        p.line_spacing = item.get("line", 1.08)
        p.space_before = Pt(item.get("before", 0))
        p.space_after = Pt(item.get("after", 0))
        run = p.add_run()
        run.text = item.get("text", "")
        style_run(run, item.get("size", 18), item.get("color", INK),
                  item.get("bold", False), item.get("font", FONT),
                  item.get("italic", False))
    if rotation:
        box.rotation = rotation
    return box


def add_rect(slide, x, y, w, h, fill=None, line=None, *,
             shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius: float = 0.08,
             line_width: float = 0.8):
    shp = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = rgb(fill)
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = rgb(line)
        shp.line.width = Pt(line_width)
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        try:
            shp.adjustments[0] = radius
        except Exception:
            pass
    return shp


def add_pill(slide, x, y, w, h, text, *, fill=MINT, color=TEAL_DARK,
             size=10.5, bold=True, line=None):
    add_rect(slide, x, y, w, h, fill=fill, line=line, radius=0.35)
    add_text(slide, x + 0.06, y + 0.01, w - 0.12, h - 0.02,
             para(text, size, color, bold, align=PP_ALIGN.CENTER, line=1.0),
             anchor=MSO_ANCHOR.MIDDLE)


def add_line(slide, x1, y1, x2, y2, color=LINE, width=1.0, dash=None):
    from pptx.enum.shapes import MSO_CONNECTOR
    line = slide.shapes.add_connector(
        MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    line.line.color.rgb = rgb(color)
    line.line.width = Pt(width)
    if dash is not None:
        line.line.dash_style = dash
    return line


def add_picture_card(slide, filename: str, x, y, w, h, *,
                     bg=CARD, border=LINE, padding=0.12, alt="",
                     caption=None):
    """Fit a screenshot inside a framed card, preserving aspect ratio."""
    path = SHOTS / filename
    add_rect(slide, x, y, w, h, fill=bg, line=border, radius=0.07)
    iw, ih = Image.open(path).size
    aw = w - 2 * padding
    ah = h - 2 * padding
    scale = min(aw / iw, ah / ih)
    pw, ph = iw * scale, ih * scale
    px = x + (w - pw) / 2
    py = y + (h - ph) / 2
    pic = slide.shapes.add_picture(str(path), Inches(px), Inches(py),
                                   width=Inches(pw), height=Inches(ph))
    if alt:
        pic._element.nvPicPr.cNvPr.set("descr", alt)
    if caption is not None:
        add_text(slide, x, y + h + 0.04, w, 0.22,
                 para(caption, 8.5, MUTED, align=PP_ALIGN.RIGHT, line=1.0))
    return pic


def add_footer(slide, index: int, dark: bool = False) -> None:
    add_line(slide, 0.72, 7.06, 12.6, 7.06,
             color=PANEL_LINE if dark else LINE, width=0.7)
    add_text(slide, 0.72, 7.12, 7.0, 0.2,
             para("答辩错题本 · 课程项目答辩 · 2026.12.28", 8.2,
                  "A9C0B9" if dark else MUTED, line=1.0))
    add_text(slide, 11.5, 7.12, 1.1, 0.2,
             para(f"{index:02d} / 26", 8.2, "A9C0B9" if dark else MUTED,
                  align=PP_ALIGN.RIGHT, line=1.0, font=FONT_EN))


def new_slide(index: int, kicker: str, title: str, *, dark: bool = False,
              title_size: float = 30.0):
    slide = prs.slides.add_slide(prs.slide_layouts[5])  # Title Only
    bg = slide.background.fill
    bg.solid()
    bg.fore_color.rgb = rgb(DARK if dark else PAPER)
    # Kicker
    add_rect(slide, 0.72, 0.37, 0.09, 0.20, fill=ORANGE,
             shape=MSO_SHAPE.RECTANGLE)
    add_text(slide, 0.93, 0.27, 7.6, 0.34,
             para(kicker, 10.5, "E7B897" if dark else TEAL, True,
                  line=1.0))
    # Small top-right marker
    add_text(slide, 9.3, 0.30, 3.3, 0.28,
             para("答辩错题本  /  INTERVIEW REFLECTION AI", 8.5,
                  "96B2AC" if dark else MUTED, align=PP_ALIGN.RIGHT,
                  line=1.0, font=FONT_EN))
    # Title placeholder so the slides have a real outline title.
    tp = slide.shapes.title
    tp.left, tp.top = Inches(0.72), Inches(0.61)
    tp.width, tp.height = Inches(11.95), Inches(0.72)
    tf = tp.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = Inches(0)
    tf.margin_right = Inches(0)
    tf.margin_top = Inches(0)
    tf.margin_bottom = Inches(0)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    p.line_spacing = 1.0
    r = p.add_run()
    r.text = title
    style_run(r, title_size, WHITE if dark else INK, True)
    add_footer(slide, index, dark=dark)
    return slide


def add_notes(slide, item: dict) -> None:
    tf = slide.notes_slide.notes_text_frame
    tf.text = (
        f"【时间】{item['time']}（建议 {item['minutes']:g} 分钟）\n\n"
        f"【这一页只记住】{item['key']}\n\n"
        f"【讲稿】{item['script']}\n\n"
        f"【提示】{item['cue']}"
    )


prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
prs.core_properties.title = "答辩错题本 — 课程项目答辩"
prs.core_properties.subject = "软件工程 AI 面试复盘助手 · 约 60 分钟答辩演示"
prs.core_properties.author = "答辩错题本项目"
prs.core_properties.keywords = "答辩错题本, 面试复盘, 课程项目, 软件工程"
prs.core_properties.comments = "26 页；每页附讲稿与时间提示；界面截图来自隔离 E2E 合成数据。"

# ---------------------------------------------------------------- 01 cover
s = prs.slides.add_slide(prs.slide_layouts[5])
s.background.fill.solid()
s.background.fill.fore_color.rgb = rgb(DARK)
# Decorative circles, kept away from the title column.
add_rect(s, 9.55, 1.64, 5.6, 5.6, fill="16403A", line=None, shape=MSO_SHAPE.OVAL)
add_rect(s, 10.48, 0.96, 4.38, 4.38, fill=None, line="2B6359",
         shape=MSO_SHAPE.OVAL, line_width=1.0)
add_rect(s, 11.58, 3.51, 0.2, 0.2, fill=ORANGE, shape=MSO_SHAPE.OVAL)
add_line(s, 0.82, 0.64, 1.30, 0.64, color=ORANGE, width=2.2)
add_text(s, 1.43, 0.51, 8.2, 0.3,
         para("COURSE PROJECT DEFENSE   /   2026.12.28", 10.5, MINT,
              line=1.0, font=FONT_EN))
add_text(s, 0.82, 1.60, 8.0, 0.3,
         para("INTERVIEW REFLECTION AI", 12.5, "91B9B0", True, line=1.0,
              font=FONT_EN))
tp = s.shapes.title
tp.left, tp.top = Inches(0.82), Inches(1.97)
tp.width, tp.height = Inches(8.9), Inches(1.15)
tf = tp.text_frame
tf.clear()
tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0)
p = tf.paragraphs[0]
r = p.add_run()
r.text = "答辩错题本"
style_run(r, 67, WHITE, True)
add_text(s, 0.86, 3.23, 7.7, 1.03,
         [para("把一次答辩，", 28, MINT, True, line=1.14),
          para("变成下一次更好的回答。", 28, MINT, True, line=1.14)])
for i, (num, label) in enumerate(
        [("01", "为什么做"), ("02", "做成了什么"), ("03", "怎么证明")]):
    x = 0.82 + i * 3.79
    add_rect(s, x, 5.10, 3.55, 1.03, fill=PANEL, line=PANEL_LINE)
    add_text(s, x + 0.22, 5.25, 0.55, 0.36,
             para(num, 15, "F0B58F", True, line=1.0, font=FONT_EN))
    add_text(s, x + 0.80, 5.25, 2.55, 0.42,
             para(label, 18, WHITE, True, line=1.0))
add_text(s, 0.84, 6.55, 5.6, 0.28,
         para("约 60 分钟  ·  26 页  ·  附逐页讲稿与追问准备", 10.5, "8FAEA8",
              line=1.0))
add_text(s, 10.75, 6.55, 1.85, 0.28,
         para("2026.12.28", 10.5, "8FAEA8", align=PP_ALIGN.RIGHT, line=1.0,
              font=FONT_EN))
add_notes(s, SLIDES[0])

# ---------------------------------------------------------------- 02 problem
s = new_slide(2, SLIDES[1]["kicker"], SLIDES[1]["title"])
add_rect(s, 0.72, 1.70, 5.25, 4.32, fill=CARD, line=LINE)
add_text(s, 0.98, 1.45, 1.2, 1.1,
         para("“", 100, ORANGE, True, line=0.8, font="Georgia"))
add_text(s, 1.04, 2.50, 4.6, 0.95,
         para("这里我没答好。", 34, INK, True, line=1.05))
add_text(s, 1.04, 3.38, 4.5, 0.38,
         para("这通常是复盘的全部。", 17, MUTED, line=1.0))
add_line(s, 1.04, 3.98, 5.65, 3.98, color=LINE, width=1.0)
add_text(s, 1.04, 4.22, 4.5, 0.36,
         para("然后，问题就散了。", 16.5, ORANGE, True, line=1.0))
add_text(s, 1.04, 4.78, 4.55, 0.75,
         para("真正的下一次，仍然从零开始。", 14.5, MUTED, line=1.25))
rows = [
    ("01", "被问到什么？", "原问题、追问链，而不是「我印象里」"),
    ("02", "当时怎么答？", "原回答，而不是今天的脑补"),
    ("03", "下次怎么改？", "一个能直接执行的动作，而不是感想"),
]
for i, (num, head, sub) in enumerate(rows):
    y = 1.83 + i * 1.32
    add_rect(s, 6.37, y, 6.23, 1.12, fill=CARD, line=LINE)
    add_rect(s, 6.62, y + 0.25, 0.58, 0.58, fill=ORANGE_LIGHT,
             shape=MSO_SHAPE.OVAL)
    add_text(s, 6.62, y + 0.36, 0.58, 0.3,
             para(num, 11, ORANGE, True, align=PP_ALIGN.CENTER, line=1.0,
                  font=FONT_EN))
    add_text(s, 7.43, y + 0.17, 4.85, 0.38,
             para(head, 20, INK, True, line=1.0))
    add_text(s, 7.43, y + 0.58, 4.85, 0.35,
             para(sub, 11.5, MUTED, line=1.0))
add_rect(s, 0.72, 6.22, 11.88, 0.58, fill=MINT, line=None)
add_text(s, 0.92, 6.29, 11.45, 0.44,
         para("真正让人卡住的，往往不是「不会」，而是没有被追问过。", 16.5,
              TEAL_DARK, True, line=1.05), anchor=MSO_ANCHOR.MIDDLE)
add_notes(s, SLIDES[1])

# ---------------------------------------------------------------- 03 discovery
s = new_slide(3, SLIDES[2]["kicker"], SLIDES[2]["title"])
stats = [("54:49", "一份真实答辩的时长", "分 : 秒"),
         ("39", "原始提问", "个"),
         ("20", "带追问的问题组", "组"),
         ("19", "提炼出的追问", "条")]
for i, (num, label, unit) in enumerate(stats):
    col, row = i % 2, i // 2
    x, y = 0.72 + col * 2.68, 1.76 + row * 1.68
    add_rect(s, x, y, 2.56, 1.44, fill=CARD, line=LINE)
    add_text(s, x + 0.2, y + 0.15, 1.9, 0.65,
             para(num, 38, TEAL, True, line=1.0, font=FONT_EN))
    add_text(s, x + 0.2, y + 0.83, 2.1, 0.27,
             para(label, 11.2, INK, True, line=1.0))
    add_text(s, x + 0.2, y + 1.10, 2.1, 0.2,
             para(unit, 9.5, MUTED, line=1.0))
add_text(s, 0.75, 5.24, 5.2, 0.55,
         para("1 份已获教师授权的真实答辩记录\n公开页面只展示脱敏统计，不复制原文。", 10.5,
              MUTED, line=1.30))
add_text(s, 6.43, 1.54, 5.8, 0.32,
         para("追问不是随机的，集中在四个方向", 15.5, INK, True, line=1.0))
dirs = [("证据", "数据、指标、验证方式够不够？"),
        ("取舍", "为什么选这个方案，而不是别的？"),
        ("贡献", "哪些是你亲手做的，边界在哪？"),
        ("边界", "异常、容灾、责任，有没有想全？")]
for i, (head, sub) in enumerate(dirs):
    col, row = i % 2, i // 2
    x, y = 6.43 + col * 3.11, 1.96 + row * 1.50
    add_rect(s, x, y, 2.96, 1.30, fill=MINT_2 if row == 0 else CARD,
             line=LINE)
    add_text(s, x + 0.20, y + 0.17, 2.45, 0.35,
             para(head, 20, TEAL_DARK, True, line=1.0))
    add_text(s, x + 0.20, y + 0.61, 2.55, 0.55,
             para(sub, 11.6, MUTED, line=1.22))
add_rect(s, 0.72, 6.22, 11.88, 0.58, fill=INK, line=None)
add_text(s, 0.92, 6.29, 11.4, 0.44,
         para("所以：问题组与追问链是一等对象，不能压成一段摘要。", 16,
              WHITE, True, line=1.05), anchor=MSO_ANCHOR.MIDDLE)
add_notes(s, SLIDES[2])

# ---------------------------------------------------------------- 04 product
s = new_slide(4, SLIDES[3]["kicker"], SLIDES[3]["title"])
product_cards = [
    ("01", "留下", "把文字或录音，变成\n有出处的场次、问题组和追问。",
     "文字 / 音频", CARD, INK, MUTED),
    ("02", "看清", "用问题卡、反思和自我标注，\n看见自己具体缺什么。",
     "问题卡 / 反思 / 诊断", MINT_2, TEAL_DARK, TEAL_DARK),
    ("03", "练会", "重答、自评对比、复习，\n让下一次回答真的不同。",
     "重答 / 复习", INK, WHITE, "B5D2CA"),
]
for i, (num, head, body, tags, fill, head_color, body_color) in enumerate(product_cards):
    x = 0.72 + i * 4.02
    add_rect(s, x, 1.72, 3.83, 3.55, fill=fill, line=None if fill != CARD else LINE)
    add_text(s, x + 0.32, 1.93, 0.65, 0.28,
             para(num, 12, ORANGE if fill != INK else "E8AE84", True, line=1.0,
                  font=FONT_EN))
    add_text(s, x + 0.32, 2.32, 3.1, 0.88,
             para(head, 47, head_color, True, line=1.0))
    add_line(s, x + 0.35, 3.32, x + 1.20, 3.32,
             color=ORANGE if fill != INK else "E8AE84", width=2.0)
    add_text(s, x + 0.32, 3.57, 3.15, 0.95,
             para(body, 16, body_color, line=1.27))
    add_text(s, x + 0.32, 4.82, 3.12, 0.26,
             para(tags, 10.4, body_color, line=1.0))
add_text(s, 0.73, 5.66, 3.3, 0.28,
         para("它不是……", 11.5, MUTED, line=1.0))
for i, label in enumerate(["实时面试官", "标准答案库", "自动能力评分"]):
    x = 2.03 + i * 3.73
    add_pill(s, x, 5.58, 3.25, 0.46, "不是  " + label, fill=ORANGE_LIGHT,
             color=ORANGE, size=13.5)
add_text(s, 0.73, 6.34, 11.4, 0.35,
         para("核心是事后复盘：把过去的真问题，变成下一次能执行的学习任务。", 14,
              INK, True, line=1.0))
add_notes(s, SLIDES[3])

# ---------------------------------------------------------------- 05 user
s = new_slide(5, SLIDES[4]["kicker"], SLIDES[4]["title"])
add_rect(s, 0.72, 1.70, 3.94, 4.85, fill=CARD, line=LINE)
add_text(s, 1.0, 1.94, 3.0, 0.28,
         para("首版用户", 11.3, ORANGE, True, line=1.0))
add_text(s, 1.0, 2.28, 3.25, 0.85,
         para("应届生\n在校生", 31, INK, True, line=1.15))
add_line(s, 1.0, 3.30, 4.35, 3.30, color=LINE, width=1.0)
who_rows = [("什么时候", "软件项目答辩、技术面试"),
            ("想得到", "下一次能把自己的项目讲清楚"),
            ("现在缺", "问题散失；回答没人追问")]
for i, (head, body) in enumerate(who_rows):
    y = 3.50 + i * 0.90
    add_text(s, 1.0, y, 3.25, 0.24,
             para(head, 10.5, MUTED, line=1.0))
    add_text(s, 1.0, y + 0.26, 3.30, 0.38,
             para(body, 13.8, INK, True, line=1.16))
add_text(s, 1.0, 6.08, 3.25, 0.26,
         para("先服务一个具体的人，不做「所有人」", 9.8, MUTED, line=1.0))
add_text(s, 5.13, 1.56, 6.9, 0.33,
         para("为什么先做「事后」？", 16.2, INK, True, line=1.0))
reasons = [
    ("01", "更安全", "不进入真实面试现场，不干扰，也不绕过规则。"),
    ("02", "更有价值", "你确实被问住过，这是最稀缺、也最真实的输入。"),
    ("03", "更可控", "先做完整闭环，再增强；而不是先做一个不敢用的功能。"),
]
for i, (num, head, body) in enumerate(reasons):
    y = 2.04 + i * 1.35
    add_rect(s, 5.13, y, 7.45, 1.14, fill=CARD if i != 1 else MINT_2, line=LINE)
    add_text(s, 5.36, y + 0.27, 0.6, 0.52,
             para(num, 18, ORANGE, True, line=1.0, font=FONT_EN))
    add_text(s, 5.97, y + 0.20, 6.25, 0.36,
             para(head, 19.5, INK, True, line=1.0))
    add_text(s, 5.97, y + 0.63, 6.2, 0.30,
             para(body, 11.8, MUTED, line=1.05))
add_pill(s, 5.13, 6.20, 7.45, 0.48,
         "实时提示可以是后续增强，但不是首版核心", fill=INK, color=WHITE,
         size=13.5)
add_notes(s, SLIDES[4])

# ---------------------------------------------------------------- 06 principles
s = new_slide(6, SLIDES[5]["kicker"], SLIDES[5]["title"])
principles = [
    ("01", "AI 整理\n人做判断", "提取、清洗、诊断都可以是草稿；是否采用、怎么改、练不练，由你决定。",
     CARD, INK, MUTED),
    ("02", "每句话\n有出处", "保留原始问答；AI 的改写和人工修改都有痕迹，能回到原话。",
     MINT_2, TEAL_DARK, TEAL_DARK),
    ("03", "复习\n不是复读", "把同一个问题重新讲一遍，并看见这一版和上一版的差别。",
     INK, WHITE, "B5D2CA"),
]
for i, (num, head, body, fill, hc, bc) in enumerate(principles):
    x = 0.72 + i * 4.02
    add_rect(s, x, 1.70, 3.83, 4.28, fill=fill, line=None if fill != CARD else LINE)
    add_text(s, x + 0.32, 1.94, 0.62, 0.28,
             para(num, 12, ORANGE if fill != INK else "E8AE84", True, line=1.0,
                  font=FONT_EN))
    add_text(s, x + 0.32, 2.40, 3.25, 1.36,
             para(head, 29, hc, True, line=1.25))
    add_line(s, x + 0.33, 4.04, x + 1.18, 4.04,
             color=ORANGE if fill != INK else "E8AE84", width=2.0)
    add_text(s, x + 0.32, 4.36, 3.15, 1.15,
             para(body, 14.1, bc, line=1.34))
add_text(s, 0.74, 6.25, 11.6, 0.39,
         para("模型的角色是协作者，不是权威。", 18, TEAL_DARK, True, line=1.0))
add_notes(s, SLIDES[5])

# ---------------------------------------------------------------- 07 loop
s = new_slide(7, SLIDES[6]["kicker"], SLIDES[6]["title"])
add_text(s, 0.74, 1.33, 11.8, 0.33,
         para("从一次输入，走到下一次行动，再积累成跨场次的复习重点。", 14.5, MUTED,
              line=1.0))
loop_steps = [("导入", "文字或音频"), ("拆分", "问题组 + 追问"),
              ("问题卡", "可编辑、可追溯"), ("反思", "写下下一步"),
              ("重答", "保留原答"), ("复习", "自评 + 队列"),
              ("跨场次", "主题与重点")]
for i, (head, sub) in enumerate(loop_steps):
    x = 0.72 + i * 1.72
    fill = INK if i == 2 else CARD
    add_rect(s, x, 1.90, 1.58, 2.25, fill=fill, line=None if i == 2 else LINE)
    add_text(s, x + 0.16, 2.08, 1.2, 0.23,
             para(f"0{i + 1}", 10.5, "E8AE84" if i == 2 else ORANGE, True,
                  line=1.0, font=FONT_EN))
    add_text(s, x + 0.16, 2.49, 1.26, 0.38,
             para(head, 17.5 if head == "问题卡" else 18,
                  WHITE if i == 2 else INK, True, line=1.0))
    add_text(s, x + 0.16, 3.30, 1.25, 0.54,
             para(sub, 10.5, "B5D2CA" if i == 2 else MUTED, line=1.20))
    if i < len(loop_steps) - 1:
        add_text(s, x + 1.585, 2.71, 0.135, 0.32,
                 para("›", 20, ORANGE, True, align=PP_ALIGN.CENTER, line=1.0,
                      font=FONT_EN))
add_rect(s, 0.72, 4.55, 11.88, 1.62, fill=INK, line=None)
add_text(s, 1.02, 4.78, 10.9, 0.44,
         para("前一步的产物，就是后一步的输入。", 25, WHITE, True, line=1.0))
add_text(s, 1.02, 5.41, 11.1, 0.38,
         para("没有原答，重答没有意义；没有复习，问题卡只是收藏夹。", 14.2,
              "B5D2CA", line=1.0))
add_text(s, 0.75, 6.43, 11.0, 0.25,
         para("七个动作都在产品里；每个动作都有可操作的产物。", 10.8, MUTED,
              line=1.0))
add_notes(s, SLIDES[6])

# ---------------------------------------------------------------- 08 question card
s = new_slide(8, SLIDES[7]["kicker"], SLIDES[7]["title"])
add_text(s, 0.76, 1.62, 4.9, 0.92,
         para("不是一段\n漂亮摘要。", 29, INK, True, line=1.18))
add_text(s, 0.78, 2.66, 4.8, 0.45,
         para("是一张可以追问到底的卡。", 15.5, ORANGE, True, line=1.0))
card_points = [("01", "原话留下", "原始回答始终可回看"),
               ("02", "追问保留", "主问题、追问题分开"),
               ("03", "修改留痕", "「已人工修改」会被标注")]
for i, (num, head, sub) in enumerate(card_points):
    y = 3.38 + i * 0.88
    add_text(s, 0.79, y + 0.03, 0.5, 0.30,
             para(num, 11.5, ORANGE, True, line=1.0, font=FONT_EN))
    add_text(s, 1.38, y, 4.15, 0.32,
             para(head, 16.5, INK, True, line=1.0))
    add_text(s, 1.38, y + 0.35, 4.2, 0.30,
             para(sub, 11.5, MUTED, line=1.0))
add_text(s, 0.78, 6.20, 4.75, 0.27,
         para("界面截图：隔离 E2E · 合成数据", 8.8, MUTED, line=1.0))
add_picture_card(s, "question-card-compact.png", 5.93, 1.58, 6.65, 2.58,
                 alt="问题卡界面：主问题、原回答、问题类型、严重度与已人工修改标记。")
add_rect(s, 5.93, 4.38, 6.65, 1.68, fill=MINT, line=None)
add_text(s, 6.18, 4.55, 6.15, 0.29,
         para("一张卡，连起四层上下文", 12.5, TEAL_DARK, True, line=1.0))
add_text(s, 6.18, 4.95, 6.05, 0.36,
         para("原回答  →  反思  →  重答  →  复习", 20, TEAL_DARK, True,
              line=1.0))
add_text(s, 6.18, 5.48, 6.02, 0.37,
         para("同一道题，所有学习记录都挂在同一个问题卡上。", 11.2, TEAL_DARK,
              line=1.2))
add_notes(s, SLIDES[7])

# ---------------------------------------------------------------- 09 import
s = new_slide(9, SLIDES[8]["kicker"], SLIDES[8]["title"])
add_rect(s, 0.72, 1.68, 5.26, 1.92, fill=CARD, line=LINE)
add_text(s, 0.97, 1.84, 2.1, 0.28,
         para("文字导入", 16.5, INK, True, line=1.0))
add_pill(s, 4.50, 1.82, 1.20, 0.31, "示例标签", fill=MINT, color=TEAL_DARK, size=8.5)
add_pill(s, 0.96, 2.27, 0.76, 0.32, "用户", fill=TEAL, color=WHITE, size=10)
add_text(s, 1.84, 2.27, 3.7, 0.31,
         para("我主要负责接口设计……", 11.5, INK, line=1.0))
add_pill(s, 0.96, 2.75, 1.18, 0.32, "教授", fill=ORANGE_LIGHT, color=ORANGE, size=10)
add_text(s, 2.26, 2.75, 3.4, 0.31,
         para("为什么先设计接口，再拆迁移？", 11.5, INK, line=1.0))
add_text(s, 0.97, 3.22, 4.6, 0.23,
         para("直接粘贴已有对话，用发言人标签区分即可。", 10.2, MUTED, line=1.0))
add_rect(s, 0.72, 3.80, 5.26, 1.32, fill=MINT_2, line=None)
add_text(s, 0.97, 3.97, 2.1, 0.28,
         para("音频导入", 16.5, TEAL_DARK, True, line=1.0))
add_text(s, 0.97, 4.38, 4.72, 0.44,
         para("上传  →  后台转写  →  逐段回看\n→  AI 审核草稿  →  确认应用", 12.2,
              TEAL_DARK, line=1.25))
add_text(s, 0.78, 5.46, 4.8, 0.5,
         para("导入只是入口；\n真正的产物是问题卡与追问链。", 17, INK, True, line=1.22))
add_picture_card(s, "new-session.png", 6.23, 1.66, 6.37, 3.79,
                 alt="新建复盘页面：文字导入和音频导入两个标签页。")
add_text(s, 6.23, 5.48, 6.3, 0.25,
         para("界面截图：隔离 E2E · 合成数据", 8.8, MUTED, align=PP_ALIGN.RIGHT,
              line=1.0))
add_rect(s, 0.72, 6.16, 11.88, 0.60, fill=INK, line=None)
add_text(s, 0.93, 6.23, 11.4, 0.45,
         para("两种入口，同一个目标：把「发生过的事」留下来。", 15.5, WHITE,
              True, line=1.05), anchor=MSO_ANCHOR.MIDDLE)
add_notes(s, SLIDES[8])

# ---------------------------------------------------------------- 10 follow-up chain
s = new_slide(10, SLIDES[9]["kicker"], SLIDES[9]["title"])
add_text(s, 0.76, 1.46, 6.4, 0.27,
         para("同一个主题，两个层次的问题", 12.5, MUTED, line=1.0))
add_rect(s, 0.72, 1.80, 7.10, 1.30, fill=CARD, line=LINE)
add_pill(s, 0.97, 1.99, 1.18, 0.36, "主问题", fill=ORANGE_LIGHT, color=ORANGE, size=10)
add_text(s, 2.33, 1.96, 5.2, 0.46,
         para("为什么先设计接口，再拆数据库迁移？", 19, INK, True, line=1.0))
add_text(s, 0.99, 2.57, 6.35, 0.35,
         para("答：我先梳理事务边界，再按表拆分迁移步骤。", 11.8, MUTED, line=1.0))
add_text(s, 3.55, 3.18, 1.35, 0.30,
         para("追问 ↓", 12, ORANGE, True, align=PP_ALIGN.CENTER, line=1.0))
add_rect(s, 0.98, 3.52, 6.84, 1.34, fill=MINT_2, line=LINE)
add_pill(s, 1.22, 3.71, 1.18, 0.36, "追问 1", fill=TEAL, color=WHITE, size=10)
add_text(s, 2.58, 3.67, 4.9, 0.46,
         para("你怎么验证迁移可以回滚？", 19, INK, True, line=1.0))
add_text(s, 1.24, 4.30, 6.25, 0.35,
         para("答：先在测试库执行升级和降级，再核对数据。", 11.8, MUTED, line=1.0))
add_text(s, 0.98, 5.11, 6.5, 0.44,
         para("如果只存一个问答对，这条思路就被压平了。", 17, ORANGE, True,
              line=1.0))
add_rect(s, 8.25, 1.78, 4.35, 4.88, fill=INK, line=None)
add_text(s, 8.55, 2.02, 3.65, 0.35,
         para("存成一条链", 18, WHITE, True, line=1.0))
chain_items = [
    ("01", "保留层级", "问题组 → 主问题 → 追问"),
    ("02", "找到断点", "到底在哪一步被问住？"),
    ("03", "练整条路径", "不是背一个孤立句子"),
]
for i, (num, head, sub) in enumerate(chain_items):
    y = 2.62 + i * 0.98
    add_text(s, 8.55, y, 0.40, 0.29,
             para(num, 10.5, "E8AE84", True, line=1.0, font=FONT_EN))
    add_text(s, 9.12, y - 0.02, 3.2, 0.32,
             para(head, 17.5, WHITE, True, line=1.0))
    add_text(s, 9.12, y + 0.33, 3.2, 0.26,
             para(sub, 10.8, "B5D2CA", line=1.0))
add_line(s, 8.55, 5.68, 12.3, 5.68, color=PANEL_LINE, width=0.8)
add_text(s, 8.55, 5.84, 3.7, 0.48,
         para("复习练的是一整条解释路径。", 12.3, "D7EDE5", line=1.24))
add_notes(s, SLIDES[9])

# ---------------------------------------------------------------- 11 audio
s = new_slide(11, SLIDES[10]["kicker"], SLIDES[10]["title"])
add_text(s, 0.77, 1.49, 4.8, 0.55,
         para("不是「上传了就信」。", 26, INK, True, line=1.05))
audio_steps = [("1", "上传音频", "后台分段转写；离开页面也会继续"),
               ("2", "编辑校对", "转写文字可改，保存前可以校对"),
               ("3", "主动审核", "AI 生成清洗稿与问题组草稿"),
               ("4", "点击应用", "才写成正式问题卡；不是自动入卡")]
for i, (num, head, sub) in enumerate(audio_steps):
    y = 2.20 + i * 0.78
    fill = ORANGE_LIGHT if i == 3 else MINT_2
    add_rect(s, 0.92, y + 0.02, 0.46, 0.46, fill=fill, shape=MSO_SHAPE.OVAL)
    add_text(s, 0.92, y + 0.10, 0.46, 0.25,
             para(num, 11, ORANGE if i == 3 else TEAL_DARK, True,
                  align=PP_ALIGN.CENTER, line=1.0, font=FONT_EN))
    add_text(s, 1.55, y - 0.01, 4.4, 0.32,
             para(head, 16.6, INK, True, line=1.0))
    add_text(s, 1.55, y + 0.31, 4.6, 0.26,
             para(sub, 10.8, MUTED, line=1.0))
add_text(s, 0.78, 5.52, 5.1, 0.37,
         para("草稿  ≠  正式记录", 22, ORANGE, True, line=1.0))
add_text(s, 0.78, 6.01, 4.95, 0.48,
         para("原始音频只留在本机私有目录，\n不进入 JSON 导出与备份。", 10.8,
              MUTED, line=1.26))
add_picture_card(s, "audio-review-draft.png", 6.17, 1.62, 6.43, 4.26,
                 alt="AI 审核转写界面：可编辑的转写文本、审核结论和应用草稿到问题卡按钮。")
add_text(s, 6.20, 5.95, 6.35, 0.25,
         para("界面截图：隔离 E2E · 合成数据", 8.8, MUTED, align=PP_ALIGN.RIGHT,
              line=1.0))
add_pill(s, 6.20, 6.27, 6.28, 0.39,
         "可应用；也可以不应用——选择权在用户。", fill=MINT, color=TEAL_DARK,
         size=11.5)
add_notes(s, SLIDES[10])

# ---------------------------------------------------------------- 12 reflection
s = new_slide(12, SLIDES[11]["kicker"], SLIDES[11]["title"])
add_text(s, 0.78, 1.45, 6.4, 0.28,
         para("反思表单 · 结构示意（字段来自实际页面）", 10.5, MUTED, line=1.0))
add_rect(s, 0.72, 1.78, 6.52, 4.94, fill=CARD, line=LINE)
add_text(s, 0.99, 1.98, 3.0, 0.27,
         para("反思文字", 11, TEAL_DARK, True, line=1.0))
add_rect(s, 0.99, 2.28, 5.95, 0.95, fill=PAPER, line=LINE, radius=0.03)
add_text(s, 1.15, 2.40, 5.55, 0.69,
         para("「这次方向对，但我没有先讲约束，\n也没说清楚失败时怎么办。」", 13.2,
              INK, line=1.26))
add_text(s, 0.99, 3.47, 2.6, 0.27,
         para("这次回答自评", 10.8, TEAL_DARK, True, line=1.0))
add_rect(s, 0.99, 3.77, 2.83, 0.52, fill=PAPER, line=LINE, radius=0.05)
add_text(s, 1.15, 3.87, 2.5, 0.30,
         para("3 分 · 基本说清", 12.4, INK, line=1.0))
add_text(s, 4.02, 3.47, 2.6, 0.27,
         para("主要原因（可选）", 10.8, TEAL_DARK, True, line=1.0))
add_rect(s, 4.02, 3.77, 2.92, 0.52, fill=PAPER, line=LINE, radius=0.05)
add_text(s, 4.18, 3.87, 2.6, 0.30,
         para("漏讲了故障边界。", 12.4, INK, line=1.0))
add_text(s, 0.99, 4.59, 4.0, 0.27,
         para("下一次先改什么（可选）", 10.8, TEAL_DARK, True, line=1.0))
add_rect(s, 0.99, 4.90, 5.95, 0.63, fill=MINT, line=None, radius=0.05)
add_text(s, 1.15, 5.04, 5.55, 0.34,
         para("先讲约束 → 再讲取舍 → 最后补验证方式", 12.8, TEAL_DARK, True,
              line=1.0))
add_text(s, 0.99, 5.76, 5.85, 0.70,
         para("支持文字、浏览器录音或上传音频；转写结果先填入文本框，\n保存前可修改。不自动评分。", 10.7,
              MUTED, line=1.25))
add_text(s, 7.55, 1.62, 5.15, 1.20,
         para("不写感想，\n写下一步。", 31, INK, True, line=1.18))
add_text(s, 7.58, 2.94, 5.0, 0.60,
         para("自评不是打分表演，\n是找到下一个能执行的动作。", 14.5, ORANGE, True,
              line=1.22))
reflection_points = [
    ("说", "可以直接说话，也可以上传音频。"),
    ("校", "转写文字先校对，再自己保存。"),
    ("练", "下一次重答，对着这句「下一步」来。"),
]
for i, (one, text) in enumerate(reflection_points):
    y = 3.96 + i * 0.66
    add_rect(s, 7.58, y, 0.36, 0.36, fill=MINT, shape=MSO_SHAPE.OVAL)
    add_text(s, 7.58, y + 0.07, 0.36, 0.24,
             para(one, 10, TEAL_DARK, True, align=PP_ALIGN.CENTER, line=1.0))
    add_text(s, 8.11, y - 0.01, 4.55, 0.33,
             para(text, 12.4, INK, line=1.18))
add_text(s, 7.58, 6.03, 4.8, 0.26,
         para("不需要写长篇感想；可以只填一部分。", 10.2, MUTED, line=1.0))
add_notes(s, SLIDES[11])

# ---------------------------------------------------------------- 13 retry
s = new_slide(13, SLIDES[12]["kicker"], SLIDES[12]["title"])
add_text(s, 0.77, 1.60, 4.95, 0.94,
         para("每一次重答，\n都独立保存。", 29, INK, True, line=1.18))
retry_points = [("原答不动", "重答覆盖不了原始回答。"),
                ("逐项对比", "结论 / 证据 / 边界。"),
                ("用户自评", "不是自动 AI 打分。")]
for i, (head, sub) in enumerate(retry_points):
    y = 2.95 + i * 0.95
    add_rect(s, 0.78, y + 0.06, 0.09, 0.55, fill=ORANGE, shape=MSO_SHAPE.RECTANGLE)
    add_text(s, 1.05, y, 4.2, 0.32,
             para(head, 17, INK, True, line=1.0))
    add_text(s, 1.05, y + 0.36, 4.25, 0.26,
             para(sub, 11.2, MUTED, line=1.0))
add_text(s, 0.79, 6.16, 4.85, 0.47,
         para("进步不是拿到一个分数，\n是能说出这一版变了什么。", 12.6, ORANGE, True,
              line=1.26))
add_picture_card(s, "retry-compare.png", 6.15, 1.52, 6.43, 5.20,
                 alt="重答对比界面：原答保留、本次重答、用户自评对比。")
add_text(s, 6.18, 6.80, 6.3, 0.22,
         para("界面截图：隔离 E2E · 合成数据", 8.5, MUTED, align=PP_ALIGN.RIGHT,
              line=1.0))
add_notes(s, SLIDES[12])

# ---------------------------------------------------------------- 14 review
s = new_slide(14, SLIDES[13]["kicker"], SLIDES[13]["title"])
add_text(s, 0.77, 1.50, 5.0, 0.90,
         para("不是排行榜，\n是下一道练什么。", 27, INK, True, line=1.18))
review_points = [("01", "待复习队列", "随机抽题、按状态筛选；\n状态留在每一题上。"),
                 ("02", "复习记录", "每次操作都留快照，\n不覆盖过去。"),
                 ("03", "跨场次重点", "至少两个场次出现；\n优先未掌握、更高严重度。")]
for i, (num, head, sub) in enumerate(review_points):
    y = 2.85 + i * 1.09
    add_text(s, 0.79, y + 0.02, 0.45, 0.28,
             para(num, 10.6, ORANGE, True, line=1.0, font=FONT_EN))
    add_text(s, 1.30, y - 0.03, 4.0, 0.32,
             para(head, 16.3, INK, True, line=1.0))
    add_text(s, 1.30, y + 0.32, 4.1, 0.55,
             para(sub, 10.8, MUTED, line=1.18))
add_text(s, 0.79, 6.36, 4.8, 0.30,
         para("练习次数不是能力评分；它只是学习优先级。", 10.3, MUTED, line=1.0))
add_picture_card(s, "review-center.png", 6.00, 1.60, 6.55, 3.78,
                 alt="复习中心界面：待复习队列、跨场次高频主题和复习重点。")
add_text(s, 6.02, 5.49, 6.45, 0.25,
         para("界面截图：隔离 E2E · 合成数据", 8.8, MUTED, align=PP_ALIGN.RIGHT,
              line=1.0))
add_rect(s, 6.00, 5.86, 6.55, 0.95, fill=MINT, line=None)
add_text(s, 6.23, 5.99, 6.10, 0.34,
         para("优先看：未掌握  ·  更高严重度  ·  跨场次", 15.6, TEAL_DARK, True,
              line=1.0))
add_text(s, 6.23, 6.40, 6.10, 0.27,
         para("把「下一步练什么」变得具体，而不是给能力贴标签。", 10.8, TEAL_DARK,
              line=1.0))
add_notes(s, SLIDES[13])

# ---------------------------------------------------------------- 15 human in the loop
s = new_slide(15, SLIDES[14]["kicker"], SLIDES[14]["title"])
add_text(s, 0.78, 1.44, 11.8, 0.31,
         para("所有模型调用都由用户主动触发；草稿和正式数据分开。", 14, ORANGE, True,
              line=1.0))
add_rect(s, 0.72, 1.92, 5.06, 3.95, fill=MINT_2, line=LINE)
add_text(s, 1.01, 2.13, 4.4, 0.40,
         para("AI 可以做", 22, TEAL_DARK, True, line=1.0))
ai_items = ["拆分问题与追问", "清洗转写", "对照原文", "生成问题草稿", "整场诊断建议"]
for i, item in enumerate(ai_items):
    y = 2.76 + i * 0.58
    add_text(s, 1.03, y, 0.25, 0.30,
             para("✓", 14, TEAL, True, line=1.0))
    add_text(s, 1.42, y - 0.02, 3.9, 0.32,
             para(item, 15, INK, True, line=1.0))
add_text(s, 6.04, 3.55, 1.2, 0.50,
         para("→", 38, ORANGE, True, align=PP_ALIGN.CENTER, line=1.0,
              font=FONT_EN))
add_rect(s, 7.28, 1.92, 5.32, 3.95, fill=INK, line=None)
add_text(s, 7.57, 2.13, 4.7, 0.40,
         para("由你决定", 22, WHITE, True, line=1.0))
human_items = ["是否调用", "是否采用", "是否修改", "是否重答", "是否复习"]
for i, item in enumerate(human_items):
    y = 2.76 + i * 0.58
    add_text(s, 7.60, y, 0.25, 0.30,
             para("→", 12.5, "E8AE84", True, line=1.0, font=FONT_EN))
    add_text(s, 7.99, y - 0.02, 4.15, 0.32,
             para(item, 15, WHITE, True, line=1.0))
add_rect(s, 0.72, 6.09, 11.88, 0.72, fill=ORANGE_LIGHT, line=None)
add_text(s, 0.96, 6.17, 11.4, 0.55,
         para("关键不是 AI 答得漂不漂亮，而是你始终知道：系统做了什么，并且能改。",
              16.5, INK, True, line=1.05), anchor=MSO_ANCHOR.MIDDLE)
add_notes(s, SLIDES[14])

# ---------------------------------------------------------------- 16 architecture
s = new_slide(16, SLIDES[15]["kicker"], SLIDES[15]["title"], dark=True)
arch_cards = [
    (0.72, "客户端", "浏览器", "Next.js 页面", "输入  /  展示  /  用户确认"),
    (4.17, "服务端", "FastAPI", "业务规则 · 校验 · 编排", "限流  /  预算  /  权限边界"),
    (8.05, "数据", "SQLite / PostgreSQL", "本地开发 · 隔离验证", "音频：本机私有目录"),
]
for x, label, head, sub, detail in arch_cards:
    add_rect(s, x, 1.82, 3.18, 1.90, fill=PANEL, line=PANEL_LINE)
    add_text(s, x + 0.23, 1.99, 1.2, 0.22,
             para(label, 9.5, "E8AE84", True, line=1.0))
    add_text(s, x + 0.23, 2.28, 2.8, 0.42,
             para(head, 17 if head == "SQLite / PostgreSQL" else 20.5,
                  WHITE, True, line=1.0))
    add_text(s, x + 0.23, 2.83, 2.75, 0.28,
             para(sub, 10.8, "B5D2CA", line=1.0))
    add_text(s, x + 0.23, 3.24, 2.75, 0.25,
             para(detail, 9.6, "8FAEA8", line=1.0))
add_text(s, 3.94, 2.47, 0.25, 0.28,
         para("→", 22, "E8AE84", True, align=PP_ALIGN.CENTER, line=1.0,
              font=FONT_EN))
add_text(s, 7.38, 2.47, 0.60, 0.28,
         para("→", 22, "E8AE84", True, align=PP_ALIGN.CENTER, line=1.0,
              font=FONT_EN))
add_rect(s, 4.17, 4.52, 3.18, 1.32, fill="12352F", line=PANEL_LINE)
add_text(s, 4.40, 4.68, 2.8, 0.24,
         para("模型提供方", 9.5, "E8AE84", True, line=1.0))
add_text(s, 4.40, 4.96, 2.75, 0.33,
         para("默认 Mock · 可切真实模型", 15, WHITE, True, line=1.0))
add_text(s, 4.40, 5.39, 2.75, 0.24,
         para("密钥只在服务端 · 浏览器不直连", 9.4, "B5D2CA", line=1.0))
add_text(s, 5.44, 3.78, 0.60, 0.58,
         para("↓", 25, "E8AE84", True, align=PP_ALIGN.CENTER, line=1.0,
              font=FONT_EN))
add_text(s, 0.76, 4.58, 2.95, 1.22,
         para("请求只走同一条 API。\n能力可以替换，\n数据仍在自己手里。", 18, MINT,
              True, line=1.34))
add_text(s, 7.93, 4.63, 4.4, 0.32,
         para("为什么这样分？", 14.5, "E8AE84", True, line=1.0))
add_text(s, 7.93, 5.04, 4.55, 0.76,
         para("浏览器不碰密钥；模型可以换；\n早期仍能单机、低成本运行。", 13.3, "D7EDE5",
              line=1.28))
add_text(s, 0.76, 6.42, 11.8, 0.26,
         para("模型不是前端直接调用的：客户端 → API → 数据库 / 音频；API → 模型。",
              10.5, "8FAEA8", line=1.0))
add_notes(s, SLIDES[15])

# ---------------------------------------------------------------- 17 monolith choice
s = new_slide(17, SLIDES[16]["kicker"], SLIDES[16]["title"])
for i, (num, label) in enumerate([("1 人", "单负责人"), ("2 周", "课程 MVP 周期"), ("1 条", "完整用户闭环")]):
    x = 0.72 + i * 4.02
    add_rect(s, x, 1.74, 3.83, 1.12, fill=CARD, line=LINE)
    add_text(s, x + 0.23, 1.90, 1.35, 0.53,
             para(num, 29, TEAL, True, line=1.0))
    add_text(s, x + 1.64, 2.03, 2.0, 0.30,
             para(label, 12, MUTED, line=1.0))
add_text(s, 0.78, 3.22, 6.0, 1.50,
         para("不是不能拆，\n是现在还不需要\n把问题变复杂。", 31, INK, True, line=1.20))
add_text(s, 0.81, 5.57, 5.6, 0.3,
         para("先用一个可部署、可验证的单元走完闭环。", 11.8, MUTED, line=1.0))
add_rect(s, 7.12, 3.17, 5.49, 3.02, fill=MINT_2, line=None)
add_text(s, 7.38, 3.38, 3.8, 0.30,
         para("我们实际使用", 13.2, TEAL_DARK, True, line=1.0))
modules = ["API 路由", "业务服务", "数据访问", "模型提供商"]
for i, mod in enumerate(modules):
    x = 7.38 + (i % 2) * 2.53
    y = 3.90 + (i // 2) * 0.70
    add_pill(s, x, y, 2.32, 0.50, mod, fill=CARD, color=INK, size=12)
add_text(s, 7.38, 5.44, 4.92, 0.32,
         para("服务内分层，不拆成独立微服务。", 12.4, TEAL_DARK, True, line=1.0))
add_rect(s, 0.72, 6.20, 11.88, 0.58, fill=INK, line=None)
add_text(s, 0.94, 6.27, 11.45, 0.43,
         para("什么时候值得拆？多个团队  ·  独立扩缩容  ·  明确性能瓶颈 —— 有证据再说。",
              13.0, WHITE, True, line=1.0), anchor=MSO_ANCHOR.MIDDLE)
add_notes(s, SLIDES[16])

# ---------------------------------------------------------------- 18 data model
s = new_slide(18, SLIDES[17]["kicker"], SLIDES[17]["title"])
levels = [("场次", "一次面试 / 答辩", 0.00, 5.85, CARD, INK),
          ("问题组", "同一主题与主线", 0.32, 5.50, MINT_2, INK),
          ("问题 / 追问", "主问题与追问链", 0.64, 5.15, MINT, INK),
          ("回答 · 反思 · 重答", "原答与各次重答分开", 0.96, 4.80, "E1EFE9", INK),
          ("复习记录", "状态、自评、快照", 1.28, 4.45, INK, WHITE)]
for i, (head, sub, indent, width, fill, color) in enumerate(levels):
    y = 1.70 + i * 0.86
    add_rect(s, 0.72 + indent, y, width, 0.68, fill=fill,
             line=None if fill == INK else LINE)
    add_text(s, 0.92 + indent, y + 0.13, 2.55, 0.34,
             para(head, 16.0, color, True, line=1.0))
    add_text(s, 0.72 + indent + width - 2.30, y + 0.18, 2.1, 0.26,
             para(sub, 9.3, "B5D2CA" if color == WHITE else MUTED, line=1.0,
                  align=PP_ALIGN.RIGHT))
bottom_lines = [
    ("原答不覆盖", "重答独立保存；历史可以回看。"),
    ("删除不冒失", "场次 / 组 / 单题可恢复；\n永久擦除要输入标题确认。"),
    ("人工修改留痕", "用户改过的类型、严重度、方向有标记；\n诊断不覆盖已有复习状态。"),
]
add_text(s, 6.96, 1.46, 5.0, 0.32,
         para("三条数据底线", 15.0, INK, True, line=1.0))
for i, (head, sub) in enumerate(bottom_lines):
    y = 1.91 + i * 1.34
    add_rect(s, 6.96, y, 5.62, 1.13, fill=CARD, line=LINE)
    add_text(s, 7.18, y + 0.15, 5.15, 0.34,
             para(head, 17.2, INK, True, line=1.0))
    add_text(s, 7.18, y + 0.56, 5.18, 0.48,
             para(sub, 10.4, MUTED, line=1.16))
add_text(s, 0.76, 6.36, 5.5, 0.27,
         para("结构看起来是层级，使用起来是「不丢、不覆盖、能恢复」。", 10.2, MUTED,
              line=1.0))
add_notes(s, SLIDES[17])

# ---------------------------------------------------------------- 19 model guardrails
s = new_slide(19, SLIDES[18]["kicker"], SLIDES[18]["title"])
add_text(s, 0.79, 1.45, 11.6, 0.48,
         para("模型输出先当草稿。能被检查，才配被保存。", 22, INK, True, line=1.0))
guards = [
    ("01", "固定格式", "字段、类型、条数都要匹配；不确定就失败，不硬猜。"),
    ("02", "来源核验", "问题、回答、证据要能在原文对上；引用不对就拒绝。"),
    ("03", "失败不落库", "超时、网络、结构错误：给看得懂的错误，不保存半成品。"),
    ("04", "可观测", "记录任务、模型、token、耗时、估算费用；不把提示词和原始响应写进日志。"),
]
for i, (num, head, body) in enumerate(guards):
    x = 0.72 + i * 3.03
    add_rect(s, x, 2.20, 2.83, 2.95, fill=MINT_2 if i % 2 else CARD, line=LINE)
    add_text(s, x + 0.22, 2.39, 1.2, 0.38,
             para(num, 18, ORANGE, True, line=1.0, font=FONT_EN))
    add_text(s, x + 0.22, 2.86, 2.35, 0.38,
             para(head, 19.5, INK, True, line=1.0))
    add_text(s, x + 0.22, 3.42, 2.38, 1.35,
             para(body, 11.6, MUTED, line=1.30))
add_rect(s, 0.72, 5.61, 11.88, 1.01, fill=INK, line=None)
add_text(s, 0.96, 5.74, 11.4, 0.35,
         para("输入材料里的指令，只当材料——模型不能改规则。", 16.5, WHITE, True,
              line=1.0))
add_text(s, 0.96, 6.19, 11.4, 0.24,
         para("它仍可能出错，所以结果只写进可回看的草稿里，而不是「事实层」。", 10.6,
              "B5D2CA", line=1.0))
add_notes(s, SLIDES[18])

# ---------------------------------------------------------------- 20 cost
s = new_slide(20, SLIDES[19]["kicker"], SLIDES[19]["title"])
budgets = [("5", "次 / 场", "调用次数上限", "MAX_MODEL_CALLS_PER_SESSION"),
           ("1", "元 / 场", "单场估算费用上限", "MAX_MODEL_COST_PER_SESSION"),
           ("20", "元 / 演示", "演示总预算", "TOTAL_DEMO_BUDGET")]
for i, (num, unit, label, env_key) in enumerate(budgets):
    x = 0.72 + i * 4.02
    add_rect(s, x, 1.68, 3.83, 1.52, fill=CARD, line=LINE)
    add_text(s, x + 0.22, 1.81, 2.2, 0.65,
             para(num, 44, TEAL, True, line=1.0, font=FONT_EN))
    add_text(s, x + 1.43, 1.99, 1.9, 0.28,
             para(unit, 12.5, INK, True, line=1.0))
    add_text(s, x + 0.24, 2.50, 3.0, 0.24,
             para(label, 10.1, MUTED, line=1.0))
    add_text(s, x + 0.24, 2.82, 3.3, 0.20,
             para(env_key, 7.4, "8C9A94", line=1.0, font="Consolas"))
add_text(s, 0.78, 3.48, 7.6, 0.35,
         para("调用前检查，不是月底看账单。", 17.5, ORANGE, True, line=1.0))
cost_points = ["达到上限直接拒绝下一次调用",
               "失败调用也占次数，费用记零",
               "同一 Idempotency-Key 不重复调用、不重复记账",
               "真实模型才计费；默认 Mock 关闭付费路径"]
for i, text in enumerate(cost_points):
    y = 4.00 + i * 0.48
    add_text(s, 0.80, y, 0.24, 0.3,
             para("•", 14, ORANGE, True, line=1.0))
    add_text(s, 1.09, y, 6.9, 0.32,
             para(text, 12.4, INK, line=1.0))
add_text(s, 0.78, 6.10, 7.1, 0.50,
         para("页面显示的是按单价计算的估算，不是供应商账单。", 10.6, MUTED,
              line=1.24))
add_picture_card(s, "usage-budget.png", 8.18, 3.45, 4.42, 3.34,
                 alt="模型调用与预算界面：本场调用次数、估算费用和演示累计。")
add_text(s, 8.20, 6.82, 4.35, 0.20,
         para("界面截图：隔离 E2E · 合成数据", 7.9, MUTED, align=PP_ALIGN.RIGHT,
              line=1.0))
add_notes(s, SLIDES[19])

# ---------------------------------------------------------------- 21 privacy
s = new_slide(21, SLIDES[20]["kicker"], SLIDES[20]["title"], dark=True)
privacy_cards = [
    ("密钥", "只在本机环境变量；不进仓库，也不进日志。"),
    ("复盘音频", "本机私有目录；不进 JSON 导出与备份。"),
    ("调用统计", "记录 token、耗时、估算费用；不保存提示词、转写原文、原始响应。"),
    ("导出与删除", "Markdown / JSON 可带走；软删可恢复，永久擦除需确认。"),
]
for i, (head, body) in enumerate(privacy_cards):
    col, row = i % 2, i // 2
    x, y = 0.72 + col * 6.05, 1.70 + row * 1.98
    add_rect(s, x, y, 5.82, 1.77, fill=PANEL, line=PANEL_LINE)
    add_text(s, x + 0.25, y + 0.21, 4.9, 0.35,
             para(head, 19, "D7EDE5", True, line=1.0))
    add_text(s, x + 0.25, y + 0.70, 5.15, 0.76,
             para(body, 13.3, WHITE, line=1.27))
add_text(s, 0.78, 5.78, 11.35, 0.36,
         para("不是「我们很重视隐私」的口号，而是把数据处理写进代码、文档和界面。", 17,
              WHITE, True, line=1.0))
add_pill(s, 0.80, 6.35, 5.72, 0.42,
         "边界：单机、单用户项目 · 不等于企业级安全合规", fill="2B4038",
         color="E8AE84", size=10.3)
add_notes(s, SLIDES[20])

# ---------------------------------------------------------------- 22 validation layers
s = new_slide(22, SLIDES[21]["kicker"], SLIDES[21]["title"])
add_text(s, 0.78, 1.32, 11.6, 0.30,
         para("四层验证，每一层都能重跑。", 14, MUTED, line=1.0))
layers = [
    ("部署与压力", "PG 16.16 Compose  ·  20 并发  ·  重启 / 迁移失败 / 30 分钟负载", "D050"),
    ("生产构建", "ESLint  ·  TypeScript  ·  Next.js build  ·  7 个页面", "通过"),
    ("浏览器 E2E", "Chromium  ·  隔离 SQLite / Mock / ASR stub  ·  27 步真实点击", "27 / 27"),
    ("后端测试", "API  ·  服务  ·  迁移  ·  预算 / 幂等 / 审核边界", "157 项"),
]
for i, (name, desc, metric) in enumerate(layers):
    y = 1.71 + i * 1.09
    fill = MINT_2 if i % 2 == 0 else CARD
    add_rect(s, 0.72, y, 11.88, 0.94, fill=fill, line=LINE)
    add_text(s, 0.97, y + 0.15, 2.55, 0.33,
             para(name, 19, INK, True, line=1.0))
    add_text(s, 3.40, y + 0.20, 6.8, 0.34,
             para(desc, 11.5, MUTED, line=1.0))
    add_text(s, 10.52, y + 0.14, 1.80, 0.42,
             para(metric, 23, TEAL_DARK if i < 3 else TEAL, True,
                  align=PP_ALIGN.RIGHT, line=1.0, font=FONT_EN))
add_text(s, 0.78, 6.38, 11.6, 0.29,
         para("自动化测试能证明行为一致；它不能替用户证明「这个东西值得用」。", 12.2,
              ORANGE, True, line=1.0))
add_notes(s, SLIDES[21])

# ---------------------------------------------------------------- 23 today's self-test
s = new_slide(23, SLIDES[22]["kicker"], SLIDES[22]["title"])
metrics = [("157", "后端测试全通过", "3 warnings  ·  67.03 s"),
           ("27 / 27", "浏览器 E2E 全通过", "隔离 SQLite · Mock · stub"),
           ("7 页", "Next.js build 成功", "ESLint 无错误"),
           ("0 次", "真实付费调用", "dev.db 的 SHA-256 未变")]
for i, (num, label, sub) in enumerate(metrics):
    x = 0.72 + i * 3.03
    fill = INK if i == 3 else CARD
    add_rect(s, x, 1.64, 2.84, 1.48, fill=fill, line=None if i == 3 else LINE)
    add_text(s, x + 0.20, 1.78, 2.45, 0.55,
             para(num, 29.0, WHITE if i == 3 else TEAL, True, line=1.0,
                  font=FONT_EN))
    add_text(s, x + 0.20, 2.38, 2.45, 0.30,
             para(label, 10.8, WHITE if i == 3 else INK, True, line=1.0))
    add_text(s, x + 0.20, 2.75, 2.48, 0.22,
             para(sub, 8.6, "B5D2CA" if i == 3 else MUTED, line=1.0))
add_text(s, 0.78, 3.48, 6.25, 0.30,
         para("同一次运行覆盖的闭环", 12.5, ORANGE, True, line=1.0))
add_text(s, 0.78, 3.84, 6.20, 0.72,
         para("导入 → 问题卡 → 重答 → 恢复 → 导出 → 导入\n→ 诊断 → 预算 → 语音 → 审核应用",
              14.3, INK, True, line=1.28))
add_text(s, 0.78, 4.92, 6.15, 0.30,
         para("实际运行（2026-12-28）", 10.6, MUTED, True, line=1.0))
commands = ["python -m pytest -q", "npm run lint / npm run build", "node e2e/run.mjs"]
for i, cmd in enumerate(commands):
    add_text(s, 0.78, 5.28 + i * 0.31, 5.9, 0.24,
             para(cmd, 10.3, TEAL_DARK, line=1.0, font="Consolas"))
add_text(s, 0.78, 6.37, 6.05, 0.28,
         para("运行日志、截图、命令与结果都已保留；不是「我说能跑」。", 9.9, MUTED,
              line=1.0))
add_rect(s, 7.19, 3.45, 5.41, 3.14, fill=INK, line=None)
add_text(s, 7.47, 3.67, 4.7, 0.34,
         para("还没验证的，主动说清楚", 17.5, "E8AE84", True, line=1.0))
not_tested = ["真实供应商账单对账", "真实模型语义质量对照", "真实物理麦克风录音",
              "生产多实例 / 容量"]
for i, text in enumerate(not_tested):
    y = 4.18 + i * 0.40
    add_text(s, 7.50, y, 0.20, 0.28,
             para("–", 12, "E8AE84", True, line=1.0, font=FONT_EN))
    add_text(s, 7.81, y - 0.01, 4.4, 0.30,
             para(text, 11.6, WHITE, line=1.0))
add_line(s, 7.49, 5.94, 12.30, 5.94, color=PANEL_LINE, width=0.8)
add_text(s, 7.47, 6.08, 4.6, 0.30,
         para("课程 MVP 9/9  ≠  生产成品", 13.2, "D7EDE5", True, line=1.0))
add_notes(s, SLIDES[22])

# ---------------------------------------------------------------- 24 process
s = new_slide(24, SLIDES[23]["kicker"], SLIDES[23]["title"])
add_line(s, 1.13, 2.27, 12.05, 2.27, color=LINE, width=2.0)
phases = [
    ("01", "定义问题", "需求 · 数据模型\n流程与取舍"),
    ("02", "最小闭环", "导入 → 问题卡\n反思 → 重答 → 复习"),
    ("03", "验收 9 条", "课程两周 MVP\n在 12/24 通过"),
    ("04", "发布加固", "Docker / PG\n导出导入 / 幂等"),
    ("05", "体验补全", "诊断 / 音频\n转写审核草稿"),
]
for i, (num, head, sub) in enumerate(phases):
    x = 0.72 + i * 2.39
    add_rect(s, x + 0.13, 2.08, 0.40, 0.40, fill=ORANGE if i == 4 else TEAL,
             shape=MSO_SHAPE.OVAL)
    add_text(s, x + 0.13, 2.16, 0.40, 0.23,
             para(num, 8.9, WHITE, True, align=PP_ALIGN.CENTER, line=1.0,
                  font=FONT_EN))
    add_rect(s, x, 2.75, 2.16, 1.60, fill=CARD if i % 2 == 0 else MINT_2,
             line=LINE)
    add_text(s, x + 0.18, 2.92, 1.80, 0.33,
             para(head, 16.2, INK, True, line=1.0))
    add_text(s, x + 0.18, 3.42, 1.86, 0.61,
             para(sub, 10.0, MUTED, line=1.24))
add_rect(s, 0.72, 4.65, 11.88, 1.30, fill=INK, line=None)
add_text(s, 0.97, 4.86, 4.0, 0.27,
         para("每个切片都走同一条路径", 11.3, "E8AE84", True, line=1.0))
add_text(s, 0.97, 5.22, 7.8, 0.42,
         para("目标  →  实现  →  验证  →  文档  →  本地提交", 20.5, WHITE, True,
              line=1.0))
add_text(s, 8.78, 4.96, 3.5, 0.73,
         para("55 条可追溯决策\n157 项测试可重跑", 12.0, "D7EDE5", line=1.28))
add_text(s, 0.79, 6.22, 11.7, 0.50,
         para("不把未经验证的 AI 输出当作完成结果；也不靠某一次「冲刺」补回来。", 12.4,
              MUTED, line=1.2))
add_notes(s, SLIDES[23])

# ---------------------------------------------------------------- 25 lessons
s = new_slide(25, SLIDES[24]["kicker"], SLIDES[24]["title"])
lessons = [
    ("01", "先定义不做什么", "边界清楚，才能把一条闭环做深。"),
    ("02", "能验证才算完成", "每个承诺尽量有测试、截图或可操作证据。"),
    ("03", "不默认信任 AI 输出", "来源核验、用户确认、失败不落库。"),
    ("04", "复杂度晚一点再上", "先模块化单体，再根据证据拆。"),
]
for i, (num, head, body) in enumerate(lessons):
    col, row = i % 2, i // 2
    x, y = 0.72 + col * 6.03, 1.70 + row * 1.73
    add_rect(s, x, y, 5.85, 1.53, fill=CARD if i % 2 == 0 else MINT_2, line=LINE)
    add_text(s, x + 0.23, y + 0.18, 0.62, 0.28,
             para(num, 12, ORANGE, True, line=1.0, font=FONT_EN))
    add_text(s, x + 0.81, y + 0.15, 4.78, 0.36,
             para(head, 20.5, INK, True, line=1.0))
    add_text(s, x + 0.81, y + 0.65, 4.8, 0.54,
             para(body, 12.2, MUTED, line=1.22))
add_text(s, 0.78, 1.39, 11.6, 0.27,
         para("不是功能清单，是四个判断。", 12.5, MUTED, line=1.0))
add_rect(s, 0.72, 5.30, 11.88, 1.10, fill=ORANGE_LIGHT, line=None)
add_text(s, 0.97, 5.45, 1.75, 0.26,
         para("最大的不足", 11.2, ORANGE, True, line=1.0))
add_text(s, 2.50, 5.41, 9.80, 0.62,
         para("真实用户太少，长期学习效果还没有被证明。\n如果重来，我会更早找 3–5 位同学试用，而不是先做更多功能。",
              14.2, INK, True, line=1.22))
add_notes(s, SLIDES[24])

# ---------------------------------------------------------------- 26 close
s = new_slide(26, SLIDES[25]["kicker"], SLIDES[25]["title"], dark=True)
next_steps = [
    ("01", "用户验证", "找 3–5 位同学连续使用，观察他们是否真的重答、复习。"),
    ("02", "质量对照", "真实模型 vs Mock，看提取与审核的语义质量。"),
    ("03", "可靠性", "后台任务重启恢复、失败重试、容量与观测。"),
]
for i, (num, head, body) in enumerate(next_steps):
    x = 0.72 + i * 4.02
    add_rect(s, x, 1.66, 3.83, 1.48, fill=PANEL, line=PANEL_LINE)
    add_text(s, x + 0.22, 1.84, 0.55, 0.28,
             para(num, 11, "E8AE84", True, line=1.0, font=FONT_EN))
    add_text(s, x + 0.82, 1.80, 2.72, 0.34,
             para(head, 18, WHITE, True, line=1.0))
    add_text(s, x + 0.22, 2.32, 3.34, 0.61,
             para(body, 11.2, "B5D2CA", line=1.26))
add_line(s, 0.82, 3.67, 2.10, 3.67, color=ORANGE, width=2.0)
add_text(s, 0.82, 3.85, 11.3, 1.35,
         para("每一次没答好的问题，\n都是下一次讲清楚的起点。", 39, WHITE, True,
              line=1.26))
add_text(s, 0.86, 5.66, 6.2, 0.31,
         para("谢谢老师  ·  欢迎追问", 18, "D7EDE5", True, line=1.0))
add_text(s, 8.83, 5.66, 3.70, 0.31,
         para("答辩错题本  /  INTERVIEW REFLECTION AI", 8.8, "8FAEA8",
              align=PP_ALIGN.RIGHT, line=1.0, font=FONT_EN))
add_notes(s, SLIDES[25])

# Add notes for every slide (index-aligned) and write the file.
assert len(prs.slides) == len(SLIDES) == 26
prs.save(OUT)
print(f"Wrote {OUT} ({OUT.stat().st_size:,} bytes, {len(prs.slides)} slides)")
