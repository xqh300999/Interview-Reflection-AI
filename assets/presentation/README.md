# 答辩演示材料

面向课程项目答辩的幻灯片、逐页讲稿与答辩前自测记录。原有 PPTX/DOCX/PDF 为 2026-12-28 版本；2026-12-30 新增一套采用 `guizang-ppt-skill` 瑞士国际主义版式重排的 23 页网页演示（`deck-v2/`）。材料只使用合成案例与隔离 E2E 截图，不含私有答辩样本、密钥或真实用户数据。

## 交付文件

- `defense-notebook-presentation-v1.0.pptx`：26 页幻灯片，每页演讲者备注与 `deck_content.py` 的 `script` 同源。
- `defense-notebook-speaker-notes-and-qa-v1.0.pdf`：35 页可打印讲稿，附 24 条追问准备。
- `defense-notebook-speaker-notes-and-qa-v1.0.docx`：可编辑讲稿，与 PDF 同源。
- `self-test-report-2026-12-28.md`：测试结果、警告、边界与复现命令。

## 2026-12-30 瑞士国际主义网页版（deck-v2）

- `deck-v2/index.html`：23 页横向翻页 HTML 演示，IKB 单强调色、全无衬线、直角网格；每页只留能直接讲出口的结论、结构和证据。内嵌 23 条逐页 `SPEAKER_NOTES`（计划 35.9 分钟），按 `P` 进入演讲者模式，按 `N` 打开讲稿，按 `B` 切换低功耗静态模式，按 `ESC` 查看宫格。
- `deck-v2/build_swiss_deck.py`：以 Swiss 模板为基础生成 `index.html` 的重建脚本；`deck-v2/images/` 是本次实际展示的三张隔离 E2E 截图，`deck-v2/assets/motion.min.js` 是本地动效兜底。分发或打开页面时要保留整个 `deck-v2/` 目录，不能只拷贝 `index.html`。
- 在项目根目录重建（路径中的 `node`/`python` 使用能运行校验脚本和 Pillow 的运行时即可）：

  ```powershell
  python assets\presentation\deck-v2\build_swiss_deck.py
  node <guizang-ppt-skill>\scripts\validate-swiss-deck.mjs assets\presentation\deck-v2\index.html
  node <guizang-ppt-skill>\scripts\validate-presenter-mode.mjs assets\presentation\deck-v2\index.html
  ```

- 2026-12-30 验证：Swiss 版式校验 23 页通过，演讲者模式校验 23 slides / 23 notes / 35.9 minutes / 0 errors / 0 warnings；用本地 headless Chromium 以 1280×720、1280×800、1366×768、1440×900、1600×900、1920×1080、2560×1440 七种视口检查 23 页内容边界，全部通过。按用户反馈修第 14 页图片压字，并加固第 11、7 页边界；另修正第 4、19 页与讲稿中的事实口径。第 20 页“未验证”按用户确认删除真实物理麦克风/口音覆盖、供应商账单核对两项（口音覆盖暂不处理）。网页版是新的演示交付，不替换原 PPTX 和 DOCX 讲稿；本次没有改产品代码、模型、API、数据库或测试。

## 源文件与重新生成

- `deck_content.py`：逐页内容、节拍、讲稿和预期追问的唯一文案源；`build_deck.py` 生成 PPTX，`export_speaker_notes.py` 生成 DOCX，`print_outline.py` 打印 26 页目录/时间。
- `screenshots/`：由 `prepare_screenshots.py` 从隔离 E2E 的合成页面截取；该脚本硬编码本轮 run `20261228104634-17556`。重跑 E2E 后如截图路径变化，先改其中的 `SRC`，确认无私有内容再重新生成。
- 需要 Python 3 及 `python-pptx`、`python-docx`、`Pillow`。本轮生成使用运行时自带的 bundled Python，**没有**给 `backend/.venv` 安装这些依赖。

在项目根目录执行：

```powershell
python assets\presentation\build_deck.py
python assets\presentation\export_speaker_notes.py
python assets\presentation\print_outline.py
```

`export_speaker_notes.py` 先生成 DOCX；交付 PDF 由该 DOCX 用 Word/LibreOffice（或本会话的文档转换工具）导出，不是另写一套 PDF 文案。改动 `deck_content.py` 后请重新运行以上两步并复核页数、讲稿 PDF 与 PPT 演讲者备注的一致性。临时 QA 渲染图不随交付保留。

生成与校验过程离线，不访问外部网络、不读取私有材料。自测结果只适用于报告所写的 HEAD 与隔离 Mock/ASR stub 环境，不能外推为真实 AI 质量或生产容量。
