# 答辩演示材料

面向 2026-12-28 课程项目答辩的幻灯片、逐页讲稿与答辩前自测记录。材料只使用合成案例与隔离 E2E 截图，不含私有答辩样本、密钥或真实用户数据。

## 交付文件

- `defense-notebook-presentation-v1.0.pptx`：26 页幻灯片，每页演讲者备注与 `deck_content.py` 的 `script` 同源。
- `defense-notebook-speaker-notes-and-qa-v1.0.pdf`：35 页可打印讲稿，附 24 条追问准备。
- `defense-notebook-speaker-notes-and-qa-v1.0.docx`：可编辑讲稿，与 PDF 同源。
- `self-test-report-2026-12-28.md`：测试结果、警告、边界与复现命令。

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
