"""Build the printable speaker-notes and Q&A guide from deck_content.py."""

from __future__ import annotations

import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from deck_content import SLIDES  # noqa: E402

OUT_FILE = HERE / "defense-notebook-speaker-notes-and-qa-v1.0.docx"

FONT = "Microsoft YaHei"
PAPER = "FAF8F3"
INK = "122B29"
GREEN = "0C6B5F"
ORANGE = "C86125"
MUTED = "5F6E6C"
LINE = "D8D2C5"
MINT = "E6F0EC"
WARM = "FBEDE3"
WHITE = "FFFFFF"

TOTAL_MINUTES = sum(slide["minutes"] for slide in SLIDES)

# Each answer is deliberately written as a spoken answer, not a bullet list.
# The right-hand boundary is what the speaker should NOT overclaim.
QA = [
    (
        "请用 30 秒到 1 分钟介绍这个项目。",
        "答辩错题本是一个面向准备项目答辩和技术面试学生的事后复盘助手。它把一次答辩或面试里的问题、追问和原回答整理成可编辑的问题卡，再通过反思、重答、待复习队列和跨场次重点，把一次性的复盘变成下一次能讲清楚。课程两周 MVP 已完成九条功能验收；本轮复测 157 项后端测试、27 步浏览器端到端和生产构建。当前真实 LLM 默认 Mock，真实用户的学习效果还没有被证明。",
        "不要说已经成为生产产品、已经提升面试通过率或已大规模验证。",
    ),
    (
        "为什么是事后复盘，不做实时面试助手？",
        "首版选择事后复盘。现场实时辅助涉及延迟、误提示、信任与公平性，也可能滑向替用户准备隐藏式答案，这些我们都没有验证。复盘可以慢一点，允许用户修改、保留原答、反复重练，而且更容易在两周内做出完整闭环。模拟练习或实时提示可以是以后增强，但不是当前产品承诺。",
        "不要把它描述成实时 AI 面试官或答题外挂。",
    ),
    (
        "和普通笔记、题库、AI 模拟面试有什么不同？",
        "题库是别人的题，笔记通常只保存内容；我们保存的是用户自己的问题链：原答、追问关系、反思、重答和复习记录都连在一起。AI 只把材料整理成草稿，判断和确认留在人。重点不是多一个聊天框，而是前一步的产物变成后一步的输入：没有原答，重答没有意义；没有复习，问题卡只是收藏夹。",
        "不要把差异说成“我们也有 AI 聊天”；差异是结构化的个人复盘闭环。",
    ),
    (
        "有多少真实用户？怎么证明它有效？",
        "还没有足够的真实用户证据，不能说已经证明学习效果。需求起点是一份 54 分 49 秒真实答辩记录的脱敏分析，但真正的外部试用和长期留存还没做。当前能证明的是闭环可操作、状态可保存、能导入导出、关键路径有自动化验证。下一步会找 3 至 5 位同学连续使用，看他们是否真的完成重答和复习，以及下一场是否讲得更清楚，而不是用调用次数冒充学习效果。",
        "不要虚构用户数量、留存率、成绩提升或学习效果曲线。",
    ),
    (
        "需求是拍脑袋吗？那一个真实样本可靠吗？",
        "不是只靠拍脑袋。我们分析了脱敏答辩记录：约 50 次发言、39 个提问、20 个带追问的题组、19 条追问，追问集中在证据、取舍、贡献和边界。由此把问题组和追问链做成一等对象。不过只有一份样本，不能代表所有面试；它是需求线索，不是统计结论。",
        "不要说样本有统计代表性；不要复制原答辩私密内容。",
    ),
    (
        "为什么把问题组和追问链当作核心，而不是单条问答？",
        "真实答辩里被问住的往往是追问：你回答性能是 1.83 秒，下一问会问多少并发、P95、错误率；你说每周巡检，下一问就是谁巡检、谁告警、SLA 写在哪。单条问答会把这条论证链压平。我们保留主问题、追问和各自来源回答，复盘时才能看到自己卡在哪一步；诊断和复习也以问题组为单位。",
        "不要把追问链说成自动生成的标准答案；它首先是记录和复盘单位。",
    ),
    (
        "为什么选 FastAPI 和 Next.js？",
        "FastAPI 负责 API、Pydantic 校验，也能直接使用 Python 的模型和转写生态；Next.js 负责浏览器端交互。前端不直连模型，密钥只在服务端。我一个人熟悉这个组合，它能在两周内支撑完整的交互和验证。技术栈本身不是创新点，价值在复盘结构、人工确认和可追溯性。",
        "不要用“技术栈先进”代替选型理由。",
    ),
    (
        "为什么是模块化单体，不是微服务？",
        "一个人、两周、一条闭环。模块化单体加清晰分层——API 路由、业务服务、数据访问、模型提供商——能先用事务和简单部署把闭环做实。我们也在隔离 Docker Compose 和 PostgreSQL 16.16 上做过验证，所以不是不会上复杂度，而是等有证据再上。出现多团队、独立扩缩容需求或真实负载瓶颈时，再拆。",
        "不要说微服务一定不好；也不要说已经验证了多实例生产架构。",
    ),
    (
        "SQLite 和 PostgreSQL 是什么关系？并发数据怎么说？",
        "本地开发默认 SQLite，隔离验证用 PostgreSQL 16.16。D050 在单机 WSL2 Compose 中做过 20 并发导入和复习、重启持久化、坏迁移回滚和 30 分钟 4 个读 worker 的读多写少负载：27,043 次读、66 次写全部成功。它说明单机隔离条件下主链路可用，不代表多实例、生产容量或其他 PostgreSQL 版本已经验证。",
        "不要把 D050 的 20 并发说成生产容量；不要把本轮自测和既有验证混在一起。",
    ),
    (
        "AI 会不会编造或者改掉原答？",
        "模型输出先当草稿，不直接当事实：结构化输出先过 schema 校验；问题卡保留原答、追问关系和人工修改痕迹；主动诊断不覆盖人工修改的复习状态；转写审核要用户查看、修改并点击应用才写入正式问题卡；失败不落业务结果。我们不能保证模型永远不出错，但让错误可见、可改、可追溯，而不是靠一句“相信 AI”。",
        "不要说“零幻觉”或“100% 准确”；我们做的是边界和核验。",
    ),
    (
        "音频转写和 AI 审核是怎么走的？",
        "音频导入或浏览器录制后，先做分段转写，用户可以对照时间标注回看；之后可以修改转写，主动点审核得到问题组和清洗稿的审核草稿。这时草稿还不在正式问题卡里；用户确认应用后才写入，并且再次审核会被拒绝。转写可能错，所以人工校对和确认是流程的一部分。本轮的转写和审核使用本地 stub 和 Mock，真实付费调用没有重跑。",
        "不要说真实 LLM 审核或真实 ASR 已全面验证；真实付费调用本轮未跑。",
    ),
    (
        "成本是怎么控制的？如何证明不会突然超支？",
        "调用前先估算并执行硬上限：每场 5 次调用、每场估算 1 元、总预算 20 元；失败调用可观测，手动重试使用幂等键，不重复记账。估算不是供应商账单，本轮也没有调用真实付费接口。目标是调用前就把“可能会贵”变成“超不过这条线”，而不是事后看账单才发现。",
        "不要把估算费用称为真实账单；不要承诺供应商侧绝不计费。",
    ),
    (
        "隐私、音频和删除怎么处理？",
        "密钥只在本地服务端，不进仓库和日志，浏览器不直连模型；复盘音频保存在本机私有、Git 忽略的目录，不进入 JSON 导出或全库备份；软删除场次时音频隐藏，永久擦除会删除对应音频；另一类临时语音反思在转写后删除音频，不扩大使用目的。用户可以导出自己的文字和元数据，永久删除需要确认。",
        "不要说已经通过等保或法务合规认证；也不要说音频会随 JSON 备份带走。",
    ),
    (
        "模型超时或调用失败怎么办？",
        "模型调用在 Provider 边界被观测，失败不会写出一半业务结果。用户可以用相同的 Idempotency-Key 手动重试，结果幂等，不重复生成；重试仍受调用前预算限制。没有静默重试，也没有失败后自动反复扣费。",
        "不要说会自动重试或自动重新计费；重试是用户主动的。",
    ),
    (
        "为什么不让 AI 自动诊断、自动改问题卡？",
        "高风险的 AI 动作由用户主动触发：诊断、转写审核、重答不会在后台偷偷调用。一个原因是用户要控制成本和数据，另一个原因是草稿不应自动改正式数据。后台异步执行的是用户已经提交的音频转写等任务。默认 Mock 也让开发和演示可重复、无密钥、低成本。",
        "不要说所有后台任务都是纯本地；音频转写是提交后的后台处理，本轮用 stub。",
    ),
    (
        "157 项测试和 27 步 E2E 到底证明了什么？",
        "本轮实际重跑：后端 pytest 157 项通过；浏览器 E2E 27/27 通过，使用真实页面和 API、隔离 SQLite、Mock 模型和本地 ASR stub；ESLint 无报错；Next.js 16.4.6 生产构建成功并生成 7/7 页。测试覆盖状态转换、导入导出、软删恢复、预算、幂等、转写审核和响应式等。它们不证明真实模型语义质量、真实麦克风录音质量，也不证明真实用户长期学习效果。",
        "不要把自动化通过等同于真实 AI 质量或产品市场验证。",
    ),
    (
        "E2E 用假麦克风、Mock 和 stub，为什么还有意义？",
        "它验证的是真实浏览器里的流程、页面跳转、状态保存、下载文件、响应式布局、键盘操作和错误路径能重复通过；这些是可以稳定自动化的工程事实。AI 语义质量和真实麦克风质量需要另外的评估，因此我们明确分开。课程 MVP 的目标是闭环可用、关键边界可靠，而不是把所有未来验证都说成已经完成。",
        "不要用 E2E 的 27/27 宣称真实语音识别准确率。",
    ),
    (
        "为什么没有一开始就上向量数据库、RAG 或 Agent？",
        "当前是个人规模的结构化复盘，核心需要的是明确的问题组、追问关系、版本和复习记录，显式结构比相似度检索更利于追溯和操作。跨场次先从标签聚合做起，至少两个场次出现才显示，并且不做能力评分。等到确实出现召回需求或真实用户反馈，再评估 RAG；先让复杂度服务用户问题，而不是服务技术演示。",
        "不要说 RAG 没有价值；这里只是当前约束下暂不需要。",
    ),
    (
        "复习会不会变成分数、排行榜或能力评价？",
        "我们刻意不做能力雷达和排行榜。复习队列有状态、筛选和自评，复习记录可以回看；跨场次高频主题至少两个场次出现才显示，复习重点优先未掌握、严重度高的方向，但它只是学习优先级提示，不是对人的能力标签。数据量还小，把统计当评价会误导。",
        "不要说系统能客观评价用户能力；复习次数不是能力分。",
    ),
    (
        "数据能导出和迁移吗？导入会不会覆盖原数据？",
        "支持单场 Markdown、单场 JSON 和全库 JSON 导出，也支持 JSON 备份导入为独立新副本。导入会校验，生成新场次和新的 ID，不覆盖原数据；全库备份可以带走整库的已保存文字和元数据。复盘音频不在 JSON 备份里，它属于本机私有存储，换电脑迁移文字与元数据不等于带走音频。",
        "不要说备份包含音频；也不要说支持第三方产品格式的迁移。",
    ),
    (
        "你最大的不足是什么？如果重来会怎么做？",
        "最大的不足是真实用户太少，长期学习效果没有被证明；此外真实模型语义质量、真实付费 ASR、物理麦克风和更长时间、多实例的容量都还没有验证。如果重来，我会更早找 3 至 5 位同学试用，用他们是否重答、是否复习来判断价值，而不是先做更多功能。技术上仍会先用单体把闭环走通。",
        "不要否认不足，也不要用更多功能掩盖验证空白。",
    ),
    (
        "下一步的优先级是什么？",
        "先做小规模真实用户验证：3 至 5 位同学连续使用，观察重答和复习行为；再做真实模型的语义质量与成本、延迟对照；然后补后台任务在进程重启后的恢复、部署的多实例边界。不会先加实时提示或更多按钮。课程两周 MVP 已通过并不意味着产品已经完成，下一步要证明它值得被反复打开。",
        "不要把下一步说成继续堆功能；首先补真实验证。",
    ),
    (
        "真实 LLM 和 ASR 到底有没有走过？为什么现在默认 Mock？",
        "此前有过单次真实结构化提取和本地上传音频的 ASR 转写验证并记录用量；但这不是全面质量评估，也没有持续重复付费调用。默认 Mock 让开发、演示和自动化验证可重复、低成本、没有密钥也能跑。真实调用必须由用户显式开启，并受预算硬上限约束；真实 LLM 审核和供应商账单对账仍未完成。",
        "不要说真实模型只停留在设计；也不要说本轮跑了真实付费调用。",
    ),
    (
        "这是你一个人做的吗？贡献是什么？",
        "这个项目是我单人开发，需求分析、数据模型、前后端实现、测试、部署验证和文档都由我维护。因此我会对每一个数字和边界负责，也明确哪些是课程范围内的验证、哪些是模拟数据。真实答辩样本只在授权范围内使用并脱敏，私有资料不进入公开文档。",
        "不要虚构团队分工；也不要声称获得了未实际获得的授权。",
    ),
]


def set_run_font(run, size=10.5, color=INK, bold=False, italic=False):
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = RGBColor.from_string(color)
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.rFonts
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for name in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(name), FONT)
    return run


def add_run(paragraph, text, **kwargs):
    return set_run_font(paragraph.add_run(text), **kwargs)


def add_para(
    doc,
    text="",
    *,
    size=10.5,
    color=INK,
    bold=False,
    italic=False,
    before=0,
    after=4,
    line=1.35,
    align=WD_ALIGN_PARAGRAPH.LEFT,
    keep_next=False,
):
    p = doc.add_paragraph()
    if text:
        add_run(p, text, size=size, color=color, bold=bold, italic=italic)
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    p.alignment = align
    p.paragraph_format.keep_with_next = keep_next
    return p


def shade(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    for old in tc_pr.findall(qn("w:shd")):
        tc_pr.remove(old)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_margins(cell, top=100, start=140, bottom=100, end=140):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for margin, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{margin}"))
        if node is None:
            node = OxmlElement(f"w:{margin}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_table_borders(table, color=LINE, size=4):
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        node = borders.find(qn(f"w:{edge}"))
        if node is None:
            node = OxmlElement(f"w:{edge}")
            borders.append(node)
        node.set(qn("w:val"), "single")
        node.set(qn("w:sz"), str(size))
        node.set(qn("w:color"), color)


def no_table_borders(table):
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        node = borders.find(qn(f"w:{edge}"))
        if node is None:
            node = OxmlElement(f"w:{edge}")
            borders.append(node)
        node.set(qn("w:val"), "nil")


def repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def add_page_field(paragraph):
    run = paragraph.add_run()
    set_run_font(run, size=8.5, color=MUTED)
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(begin)
    run._r.append(instr)
    run._r.append(end)


def add_rule(doc, color=ORANGE, size=14, before=2, after=10):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p_pr = p._p.get_or_add_pPr()
    p_bdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(size))
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), color)
    p_bdr.append(bottom)
    p_pr.append(p_bdr)
    return p


def heading(doc, text, *, size=19, color=INK, before=0, after=6, keep_next=True):
    p = doc.add_paragraph(style="Heading 1")
    add_run(p, text, size=size, color=color, bold=True)
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.keep_with_next = keep_next
    return p


def add_key_box(doc, slide):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table.columns[0].width = Inches(6.75)
    cell = table.cell(0, 0)
    cell.width = Inches(6.75)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    shade(cell, MINT)
    no_table_borders(table)
    set_cell_margins(cell, top=90, start=160, bottom=90, end=140)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.25
    add_run(p, "KEY  /  ", size=8, color=ORANGE, bold=True)
    add_run(p, slide["key"], size=10.5, color=INK, bold=True)
    return table


def add_slide_block(doc, slide, first=False):
    if not first:
        doc.add_page_break()
    n = int(slide["n"])
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.keep_with_next = True
    add_run(p, f"{n:02d}", size=26, color=ORANGE, bold=True)
    add_run(p, f"   /   {slide['kicker']}", size=10.5, color=MUTED, bold=True)
    add_run(p, f"    {slide['time']}   ·   {slide['minutes']:g} 分钟", size=9, color=MUTED)
    title = heading(doc, slide["title"], size=20, color=INK, before=0, after=9)
    title.paragraph_format.keep_with_next = True
    add_key_box(doc, slide)
    add_para(
        doc,
        "讲  稿",
        size=8.5,
        color=ORANGE,
        bold=True,
        before=12,
        after=4,
        line=1.0,
        keep_next=True,
    )
    add_para(doc, slide["script"], size=10.5, color=INK, after=9, line=1.52)
    cue = doc.add_paragraph()
    cue.paragraph_format.space_before = Pt(2)
    cue.paragraph_format.space_after = Pt(0)
    cue.paragraph_format.line_spacing = 1.25
    add_run(cue, "指向  ↳  ", size=8.5, color=ORANGE, bold=True)
    add_run(cue, slide["cue"], size=9.5, color=MUTED)


def add_header_footer(section):
    section.different_first_page_header_footer = True
    header = section.header
    header.is_linked_to_previous = False
    hp = header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hp.paragraph_format.space_after = Pt(3)
    add_run(hp, "答辩错题本  /  课程项目答辩讲稿与追问准备", size=8, color=MUTED)
    p_pr = hp._p.get_or_add_pPr()
    p_bdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "4")
    bottom.set(qn("w:space"), "4")
    bottom.set(qn("w:color"), LINE)
    p_bdr.append(bottom)
    p_pr.append(p_bdr)

    footer = section.footer
    footer.is_linked_to_previous = False
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    add_run(fp, "答辩错题本  ·  2026.12.28  ·  第 ", size=8, color=MUTED)
    add_page_field(fp)
    add_run(fp, " 页", size=8, color=MUTED)


def build():
    doc = Document()
    section = doc.sections[0]
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    section.top_margin = Inches(0.68)
    section.bottom_margin = Inches(0.62)
    section.left_margin = Inches(0.76)
    section.right_margin = Inches(0.76)
    section.header_distance = Inches(0.28)
    section.footer_distance = Inches(0.28)

    # Defaults.  Every visible run also gets an explicit eastAsia font.
    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(10.5)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    normal.paragraph_format.space_after = Pt(4)
    normal.paragraph_format.line_spacing = 1.35

    add_header_footer(section)
    doc.core_properties.title = "答辩错题本｜课程项目答辩讲稿与追问准备"
    doc.core_properties.author = "答辩错题本项目"
    doc.core_properties.subject = "课程项目答辩 26 页讲稿、逐页节拍与 Q&A 准备"
    doc.core_properties.keywords = "答辩错题本, 课程项目, 答辩, 讲稿, 追问准备"

    # ---- cover
    add_para(doc, "", after=0)
    add_para(doc, "", after=0)
    add_para(doc, "", after=0)
    add_para(doc, "COURSE PROJECT DEFENSE  /  2026.12.28", size=10, color=ORANGE, bold=True, after=16)
    add_para(doc, "答辩错题本", size=36, color=INK, bold=True, after=8, line=1.05)
    add_para(doc, "课程项目答辩", size=22, color=GREEN, bold=True, after=8, line=1.15)
    add_para(doc, "逐页讲稿与追问准备", size=18, color=GREEN, after=18, line=1.15)
    add_rule(doc, color=ORANGE, size=18, before=0, after=20)
    add_para(doc, f"26 页  ·  约 {round(TOTAL_MINUTES):g} 分钟  ·  逐页节拍 + 追问口径", size=13, color=INK, bold=True, after=28)
    add_para(
        doc,
        "把一次性的答辩，变成下一次能讲清楚的能力。",
        size=15,
        color=MUTED,
        italic=True,
        after=86,
    )
    add_para(
        doc,
        "配套文件：2026-12-28 版 26 页答辩 PPT（同名文件于 2026-12-30 已更新为 23 页可编辑版）",
        size=9.5,
        color=MUTED,
        after=3,
    )
    add_para(
        doc,
        "本册内容与 PPT 备注同源；数字口径见末尾速查表。",
        size=9.5,
        color=MUTED,
        after=0,
    )

    # ---- usage
    doc.add_page_break()
    heading(doc, "使用方式，先看这一页", size=22)
    add_para(
        doc,
        "这是一份“照着能讲完”的讲稿，不是逐字背诵稿。每页先记住 KEY 句，再看说稿；最后指向屏幕上的证据。",
        size=10.5,
        color=MUTED,
        after=10,
    )
    bullets = [
        ("节奏", f"全部讲稿节拍合计 {TOTAL_MINUTES:g} 分钟，未含问答。四个检查点：13:30 进入功能、35:30 进入技术、49:00 进入验证、59:30 收束。"),
        ("讲法", "先给结论，再给事实，最后停半拍。不逐字读屏幕；关键句说完，就指向截图或表格。"),
        ("事实边界", "课程两周 MVP 功能验收 9/9 已通过；真实用户学习效果、真实 LLM 语义质量、真实付费 ASR、物理麦克风质量、多实例生产容量仍未验证。"),
        ("截图口径", "PPT 截图来自隔离 E2E，使用合成数据、Mock 模型与本地 ASR stub，不含真实用户资料。"),
        ("被追问时", "先正面回答，再补证据，最后说清边界。拿不准的数字不要估；可以说“这个我本轮没有验证，不能下结论”。"),
    ]
    for label, text in bullets:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.16)
        p.paragraph_format.first_line_indent = Inches(-0.16)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.35
        add_run(p, f"▸ {label}  ·  ", size=10, color=ORANGE, bold=True)
        add_run(p, text, size=10, color=INK)

    add_para(doc, "60 分钟总览", size=16, color=INK, bold=True, before=14, after=6, keep_next=True)
    table = doc.add_table(rows=1, cols=4)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    widths = [0.43, 1.06, 0.62, 4.47]
    headers = ["#", "时间", "分钟", "标题 / KEY"]
    for i, label in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.width = Inches(widths[i])
        shade(cell, INK)
        set_cell_margins(cell)
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        add_run(p, label, size=8.5, color=WHITE, bold=True)
    repeat_table_header(table.rows[0])
    set_table_borders(table, color=LINE, size=4)
    for slide in SLIDES:
        cells = table.add_row().cells
        vals = [f"{int(slide['n']):02d}", slide["time"], f"{slide['minutes']:g}", slide["title"]]
        for i, val in enumerate(vals):
            cell = cells[i]
            cell.width = Inches(widths[i])
            set_cell_margins(cell, top=55, bottom=55, start=90, end=90)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.08
            add_run(p, val, size=8.5, color=INK if i != 3 else INK, bold=(i == 0))
    add_para(
        doc,
        "提示：问答时间另计。若现场超时，优先缩短解释性段落，不要跳掉“边界/没验证什么”和“下一步”两页。",
        size=9,
        color=MUTED,
        before=7,
        after=0,
    )

    # ---- 26 speaker pages
    doc.add_page_break()
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(5)
    add_run(p, "逐页讲稿", size=23, color=INK, bold=True)
    add_para(
        doc,
        "一页 PPT 对应一页讲稿。先看 KEY，再看说稿，最后看“指向”。",
        size=10,
        color=MUTED,
        after=4,
    )
    for i, slide in enumerate(SLIDES):
        add_slide_block(doc, slide, first=(i == 0))

    # ---- Q&A
    doc.add_page_break()
    add_para(doc, "Q&A  /  35 MINUTE MINDSET", size=9.5, color=ORANGE, bold=True, after=5)
    heading(doc, "追问准备：先把边界说清楚", size=23, after=8)
    add_para(
        doc,
        "回答公式：直接回应 → 给一个能验证的事实 → 说清没验证到哪里 → 下一步怎么补。问题越尖锐，越不要绕。",
        size=10.5,
        color=INK,
        after=9,
    )
    red_lines = [
        "课程 MVP 9/9 是课程功能验收，不等于生产成品或商业成功。",
        "157 项测试与 27 步 E2E 证明工程闭环；不证明真实 AI 语义质量或学习效果。",
        "D050 的 20 并发/30 分钟是单机隔离 WSL2 环境，不是多实例生产容量。",
        "费用是调用前估算和预算硬上限，不是供应商账单。",
        "真实 LLM 仍默认 Mock；真实付费 ASR 账单对账仍未完成。",
    ]
    for line in red_lines:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.17)
        p.paragraph_format.first_line_indent = Inches(-0.17)
        p.paragraph_format.space_after = Pt(3.5)
        p.paragraph_format.line_spacing = 1.3
        add_run(p, "• ", size=10, color=ORANGE, bold=True)
        add_run(p, line, size=10, color=INK)

    add_para(doc, "24 个高频追问", size=16, color=INK, bold=True, before=14, after=3, keep_next=True)
    add_para(
        doc,
        "每条先读“怎么答”，再用“不要说过头”检查自己有没有把证据讲成承诺。",
        size=9.5,
        color=MUTED,
        after=7,
    )
    for i, (question, answer, avoid) in enumerate(QA, start=1):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.line_spacing = 1.25
        add_run(p, f"Q{i:02d}  ", size=9.5, color=ORANGE, bold=True)
        add_run(p, question, size=11, color=INK, bold=True)
        a = doc.add_paragraph()
        a.paragraph_format.space_after = Pt(0)
        a.paragraph_format.line_spacing = 1.4
        a.paragraph_format.keep_with_next = True
        a.paragraph_format.keep_together = True
        add_run(a, "怎么答  ", size=8.5, color=GREEN, bold=True)
        add_run(a, answer, size=10, color=INK)
        b = doc.add_paragraph()
        b.paragraph_format.left_indent = Inches(0.0)
        b.paragraph_format.space_before = Pt(2)
        b.paragraph_format.space_after = Pt(2)
        b.paragraph_format.line_spacing = 1.25
        b.paragraph_format.keep_together = True
        add_run(b, "不要说过头  ", size=8.5, color=ORANGE, bold=True)
        add_run(b, avoid, size=9, color=MUTED)

    # ---- facts
    doc.add_page_break()
    add_para(doc, "FACTS  /  说话前再核一遍", size=9.5, color=ORANGE, bold=True, after=5)
    heading(doc, "数字口径速查", size=23, after=8)
    add_para(
        doc,
        "这一页把“本轮实际重跑”和“引用既有验证”分开。被追问时，先说是哪一类。",
        size=10,
        color=MUTED,
        after=9,
    )
    facts = [
        ("本轮 · 2026-12-28", [
            ("后端测试", "157 passed，3 个非阻断警告；耗时 67.03 秒。"),
            ("浏览器 E2E", "27 / 27 步 PASS；隔离 SQLite、Mock 模型、本地 ASR stub、合成音频。"),
            ("前端检查", "ESLint 无报错；Next.js 16.4.6 生产构建成功，7 / 7 页生成。"),
            ("数据与调用", "未改开发库；dev.db 的 SHA-256 前后一致；本轮没有调用真实付费 LLM / ASR。"),
        ]),
        ("既有验证 · 引用时要标出处", [
            ("课程 MVP", "课程两周 MVP 九条功能验收通过（D046，2026-12-24），不是生产验收。"),
            ("PostgreSQL", "D050：隔离 WSL2 Docker Compose + PostgreSQL 16.16，20 并发导入/复习、重启持久化、坏迁移回滚、30 分钟读多写少负载；27,043 读 / 66 写全部成功。"),
            ("预算", "每场最多 5 次模型调用、每场估算上限 1 元、总演示预算 20 元；估算不是账单。"),
            ("真实调用", "此前有单次真实 LLM 提取与 ASR 转写验证；未形成持续质量评估或账单对账。"),
        ]),
    ]
    for group, rows in facts:
        add_para(doc, group, size=13, color=GREEN, bold=True, before=11, after=3, keep_next=True)
        tbl = doc.add_table(rows=0, cols=2)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        for label, value in rows:
            cells = tbl.add_row().cells
            cells[0].width = Inches(1.38)
            cells[1].width = Inches(5.3)
            shade(cells[0], MINT if group.startswith("本轮") else WARM)
            for cell in cells:
                set_cell_margins(cell, top=70, bottom=70, start=100, end=100)
            p0 = cells[0].paragraphs[0]
            p0.paragraph_format.space_after = Pt(0)
            p0.paragraph_format.line_spacing = 1.2
            add_run(p0, label, size=9.5, color=INK, bold=True)
            p1 = cells[1].paragraphs[0]
            p1.paragraph_format.space_after = Pt(0)
            p1.paragraph_format.line_spacing = 1.3
            add_run(p1, value, size=9.5, color=INK)
            cells[0].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
        set_table_borders(tbl, color=LINE, size=4)

    add_para(
        doc,
        "还没验证的：真实用户留存与学习效果、真实 LLM 语义质量、真实付费 ASR 与账单、物理麦克风质量、多实例/生产容量、后台任务跨重启恢复。",
        size=10,
        color=INK,
        bold=True,
        before=15,
        after=4,
    )
    add_para(
        doc,
        "不会答时：先承认不会或没验证，再说已有的证据和下一步怎么验证。可信比显得聪明更重要。",
        size=10,
        color=MUTED,
        italic=True,
        after=0,
    )

    doc.save(OUT_FILE)
    return OUT_FILE


if __name__ == "__main__":
    out = build()
    print(f"Wrote {out} ({out.stat().st_size:,} bytes); {len(SLIDES)} slide scripts, {len(QA)} Q&A")
