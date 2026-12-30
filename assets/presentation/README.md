# 答辩演示材料

面向课程项目答辩的幻灯片、逐页讲稿与答辩前自测记录。当前提交的是 2026-12-30 的 23 页可编辑 PowerPoint（`defense-notebook-presentation-v1.0.pptx`）与同内容的瑞士国际主义网页演示（`deck-v2/`）。2026-12-28 的 26 页旧版 PPTX 已由同名新文件覆盖；35 页旧讲稿 DOCX/PDF 与 12-28 自测报告保留，未随 23 页新版重建。材料只使用合成案例与隔离 E2E 截图，不含私有答辩样本、密钥或真实用户数据。

## 交付文件

- `defense-notebook-presentation-v1.0.pptx`：**23 页可编辑 PowerPoint（当前版，2026-12-30）**，含逐页演讲者备注与 3 张隔离 E2E 截图。由 `build_swiss_pptx.py` 从 `deck-v2` 的正文与 `NOTES` 生成，正文、色块、网格均为原生形状与文本框，不是整页截图。
- `defense-notebook-speaker-notes-and-qa-v1.0.pdf`：35 页可打印讲稿，附 24 条追问准备（**2026-12-28 的 26 页旧版讲稿**）。
- `defense-notebook-speaker-notes-and-qa-v1.0.docx`：可编辑讲稿，与旧版 PDF 同源。
- `self-test-report-2026-12-28.md`：测试结果、警告、边界与复现命令。

## 当前版：23 页可编辑 PowerPoint

- 重建（在项目根目录；需要 Python 3、`python-pptx` 与 `Pillow`）：

  ```powershell
  python assets\presentation\build_swiss_pptx.py
  ```

- `build_swiss_pptx.py` 直接输出并覆盖 `defense-notebook-presentation-v1.0.pptx`；正文与备注从 `deck-v2/build_swiss_deck.py` 读取（`NOTES` 是讲稿源）。改完网页版文案后重新运行本脚本即可重建，并核对 23 页与页数一致。
- 2026-12-30 验证：23 页 / 327,246 字节 / 3 张图片；23 条备注全部非空（198–312 字符）。用 LibreOffice 以 120 DPI 渲染全部 23 页并逐页目视检查，未见正文越界或图注遮挡；用 python-pptx 检查所有形状位于 13.333×7.5 英寸画布内。首轮渲染发现的投影、页内断行和重复句已修。
- 旧 26 页 `build_deck.py` 现在单独输出 `defense-notebook-presentation-legacy-26p.pptx`，不会覆盖当前 23 页 PPTX。`deck_content.py`、`export_speaker_notes.py`、`print_outline.py` 及其 35 页 DOCX/PDF 仍属 2026-12-28 旧讲稿链；当前 PPTX 的逐页备注在文件本身，不再与旧 `deck_content.py` 同步。

## 2026-12-30 瑞士国际主义网页版（deck-v2）

- `deck-v2/index.html`：23 页横向翻页 HTML 演示，IKB 单强调色、全无衬线、直角网格；每页只留能直接讲出口的结论、结构和证据。内嵌 23 条逐页 `SPEAKER_NOTES`（计划 35.9 分钟），按 `P` 进入演讲者模式，按 `N` 打开讲稿，按 `B` 切换低功耗静态模式，按 `ESC` 查看宫格。
- `deck-v2/build_swiss_deck.py`：以 Swiss 模板为基础生成 `index.html` 的重建脚本；`deck-v2/images/` 是本次实际展示的三张隔离 E2E 截图，`deck-v2/assets/motion.min.js` 是本地动效兜底。分发或打开页面时要保留整个 `deck-v2/` 目录，不能只拷贝 `index.html`。
- 在项目根目录重建（路径中的 `node`/`python` 使用能运行校验脚本和 Pillow 的运行时即可）：

  ```powershell
  python assets\presentation\deck-v2\build_swiss_deck.py
  node <guizang-ppt-skill>\scripts\validate-swiss-deck.mjs assets\presentation\deck-v2\index.html
  node <guizang-ppt-skill>\scripts\validate-presenter-mode.mjs assets\presentation\deck-v2\index.html
  ```

- 2026-12-30 验证：Swiss 版式校验 23 页通过，演讲者模式校验 23 slides / 23 notes / 35.9 minutes / 0 errors / 0 warnings；用本地 headless Chromium 以 1280×720、1280×800、1366×768、1440×900、1600×900、1920×1080、2560×1440 七种视口检查 23 页内容边界，全部通过。按用户反馈修第 14 页图片压字，并加固第 11、7 页边界；另修正第 4、19 页与讲稿中的事实口径。第 20 页“未验证”按用户确认删除真实物理麦克风/口音覆盖、供应商账单核对两项（口音覆盖暂不处理）。网页版首次交付时保留原 PPTX；随后已按用户要求转换为上方可编辑 PowerPoint 并覆盖旧 PPTX，旧 35 页讲稿 DOCX/PDF 保留。本次没有改产品代码、模型、API、数据库或测试。

## 旧 26 页源文件（2026-12-28，保留）

- `deck_content.py`：旧版逐页内容、节拍、讲稿和预期追问；`build_deck.py` 生成 26 页旧版 PPTX 源文件，`export_speaker_notes.py` 生成旧版 DOCX，`print_outline.py` 打印 26 页目录/时间。这些文件不参与当前 23 页 PPTX。
- `screenshots/`：由 `prepare_screenshots.py` 从隔离 E2E 的合成页面截取；该脚本硬编码本轮 run `20261228104634-17556`。重跑 E2E 后如截图路径变化，先改其中的 `SRC`，确认无私有内容再重新生成。
- 需要 Python 3 及 `python-pptx`、`python-docx`、`Pillow`。本轮生成使用运行时自带的 bundled Python，**没有**给 `backend/.venv` 安装这些依赖。

在项目根目录执行：

```powershell
python assets\presentation\build_deck.py   # 另存 defense-notebook-presentation-legacy-26p.pptx，不覆盖当前版
python assets\presentation\export_speaker_notes.py
python assets\presentation\print_outline.py
```

`export_speaker_notes.py` 先生成 DOCX；交付 PDF 由该 DOCX 用 Word/LibreOffice（或本会话的文档转换工具）导出，不是另写一套 PDF 文案。改动 `deck_content.py` 后请重新运行以上两步并复核页数、讲稿 PDF 与 PPT 演讲者备注的一致性。临时 QA 渲染图不随交付保留。

生成与校验过程离线，不访问外部网络、不读取私有材料。自测结果只适用于报告所写的 HEAD 与隔离 Mock/ASR stub 环境，不能外推为真实 AI 质量或生产容量。
