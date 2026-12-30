# 答辩错题本 · 答辩前自测报告

- 日期：2026-12-28
- 被测代码：`feat/project-scaffold`，HEAD `42f1a9b`（本轮自测未改应用代码、测试或数据库）
- 目的：给课程项目答辩一个可复现、口径诚实的验证快照；不是生产验收或真实 AI 质量评估。

## 一句话结论

本轮重跑 **后端 157 项测试全部通过**、**浏览器端到端 27/27 步通过**、**前端 ESLint 无报错且生产构建成功（7 页）**。浏览器链路使用隔离 SQLite、Mock 模型、本地 ASR stub 与合成数据；本轮**没有调用真实付费 LLM/ASR**，也没有读取私有答辩样本。

## 结果总表

| 检查 | 命令 / 环境 | 本轮结果 |
| --- | --- | --- |
| 后端测试 | `backend/`：`.\.venv\Scripts\python.exe -m pytest -q` | **157 passed, 3 warnings in 67.03s** |
| 前端静态检查 | `frontend/`：`npm.cmd run lint` | ESLint 无报错 |
| 前端生产构建 | `frontend/`：`npm.cmd run build` | Next.js 16.4.6 成功，生成 **7/7 页** |
| 浏览器 E2E | 项目根：`node e2e\run.mjs` | **27/27 PASS**，run `20261228104634-17556` |
| 开发库完整性 | SHA-256 与既有基线比对 | `D7846983CF1DFA92D1FC034C05BC06A50156DB624100E0216197D010A7176BE8`，未改 |
| 付费调用 | 环境为 `LLM_PROVIDER=mock`、本地 ASR stub | **0 次真实付费调用** |

## 1. 后端测试

工作目录：`backend/`

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

结果：`157 passed, 3 warnings in 67.03s (0:01:07)`。

三个 warning 是既有依赖/环境提示，不是断言失败：

1. `StarletteDeprecationWarning: Using httpx with starlette.testclient is deprecated; install httpx2 instead.`
2. `StarletteDeprecationWarning: 'HTTP_413_REQUEST_ENTITY_TOO_LARGE' is deprecated. Use 'HTTP_413_CONTENT_TOO_LARGE' instead.`
3. `PytestCacheWarning`：尝试写入 `.pytest_cache\v\cache` 时被 Windows 权限拒绝（`[WinError 5]`）。

口径：可以说“157 项通过，3 个非阻断警告”；不要说“零警告”或把警告藏起来。

## 2. 前端检查

工作目录：`frontend/`

```powershell
cmd /c "npm.cmd run lint"
cmd /c "npm.cmd run build"
```

- ESLint 无报错输出。
- `next build` 使用 Next.js 16.4.6（Turbopack），编译成功、TypeScript 检查完成，静态页面 `7/7` 生成。
- 备注：直接 `npm run lint` 在本机 PowerShell 被执行策略拦截（`npm.ps1` 不能运行）；改用 `npm.cmd` 后正常。这是本机命令调用方式问题，不是项目 lint 失败。

## 3. 浏览器 E2E

工作目录：项目根

```powershell
node e2e\run.mjs
```

结果：**27/27 步 PASS**，run `20261228104634-17556`。

本次运行使用独立 SQLite（执行迁移到 head）、隔离的 API/Web/Edge CDP、Mock LLM、本地 ASR stub、浏览器假麦克风和合成 WAV。成功产物位于 `backend/runtime/e2e-runs/20261228104634-17556/artifacts/`（Git 忽略，仅本地证据）。覆盖分组：

1. **核心复盘闭环（步骤 01–05）**：首页备份区可用；通过新建表单导入合成问答；API 核对问题组/问题；页面编辑组名、题面、回答、类型、方向和严重度；刷新后保留。
2. **复习、重答与恢复（06–11）**：筛选澄清题、自评 5 分并标记已掌握；文字重答及三维对比；单题删除/恢复；场次软删除/恢复；问题组删除/恢复。
3. **导出、导入与备份（12–15、22）**：实际点击下载单场 JSON/Markdown；用下载的 JSON 导入独立新场次；下载全库备份并核对原场与副本；用全库备份导入新副本；非法 JSON 导入的错误状态。
4. **AI 诊断与调用预算（16–17、20–21）**：主动触发 AI 诊断并检查首页标签；首页模型调用/费用总览；保存与清除单场预算阈值；再次核对首页总览。
5. **语音与音频（18–19、26–27）**：假麦克风录音→stub 转写→编辑保存→刷新；上传音频→stub 转写；上传合成 WAV 后离开页面，确认后台转写完成、时间标注与点击跳段；编辑转写→AI 审核**草稿不自动入卡**→用户确认应用后才生成问题组/题，且不能重复应用。
6. **体验与稳健性（23–25）**：1600×900 与 390×844 五页面无横向溢出、按钮有可访问名称；纯键盘完成新建复盘表单。

报告口径：这是一套真实点击页面并同时核对 API 状态的端到端测试，但它跑在 **Mock + stub + 隔离库** 上，不能当作真实 Provider、真实麦克风音质或真实学习效果的证明。

## 4. 数据完整性与本轮边界

- `backend/runtime/dev.db` 的 SHA-256 与既定基线一致：`D7846983CF1DFA92D1FC034C05BC06A50156DB624100E0216197D010A7176BE8`；本轮测试和 E2E 没有改开发库。
- 当前分支 `feat/project-scaffold`，HEAD `42f1a9b`（`docs: add D055 acceptance and real-mode guide`）；自测时已有 76 个本地提交领先远端，未在这次工作中 push。
- 本轮没有真实付费 LLM/ASR 调用，没有读取 `assets/references/private/` 的真实样本。
- 结论对应本轮自测开始时的代码版本。此后只新增了答辩演示材料与文档，不改应用行为。

## 5. 本轮没有证明的部分

- 真实用户长期留存、学习效果或面试通过率提升：没有对照实验或足够真实用户。
- 真实 LLM 的语义质量、通用 AI 对照或幻觉率：本轮用 Mock，只验证流程、结构校验和幂等边界。
- 真实付费 ASR 转写质量与供应商账单对账：本轮用本地 stub；预算上限是调用前估算，不等于供应商账单。
- 真实物理麦克风录音质量、多人说话人分离、词级时间戳。
- 后台音频转写任务跨进程/重启恢复、取消或持久队列；当前是进程内 `BackgroundTasks`。
- 多实例/生产容量、其他 PostgreSQL 版本或更长周期稳定性。

既有但**非本轮重跑**的证据也应在答辩中标明出处：课程 MVP 9/9 功能验收（D046，2026-12-24）；隔离 WSL2 Docker Compose + PostgreSQL 16.16 中的 20 并发导入/复习、重启持久化、迁移失败回滚及 30 分钟读多写少负载（D050：27,043 次读、66 次写全部成功，单机隔离环境，不是生产容量）。调用前硬上限每场 5 次模型调用、每场估算 1 元、总演示预算 20 元（D031）。

## 6. 复现与证据位置

```powershell
# 后端，工作目录 backend
.\.venv\Scripts\python.exe -m pytest -q

# 前端，工作目录 frontend
cmd /c "npm.cmd run lint"
cmd /c "npm.cmd run build"

# 浏览器 E2E，项目根
node e2e\run.mjs
```

- E2E 本次日志与截图：`backend/runtime/e2e-runs/20261228104634-17556/`（本地、Git 忽略）。
- 验证来源：本次会话在 2026-12-28 晚执行并收到上述三个命令的成功结果；后端结果为 157 passed / 67.03s，前端构建为 7 页，E2E 为 27/27。
- 演示材料同目录：幻灯片 `defense-notebook-presentation-v1.0.pptx`（当时为 26 页，含逐页演讲者备注）；可打印讲稿与 24 条追问答 `defense-notebook-speaker-notes-and-qa-v1.0.pdf` / `.docx`。2026-12-30 附注：同名 PPTX 已被 23 页可编辑版覆盖，见 [演示材料说明](README.md)；本报告的测试结果与 35 页旧讲稿仍对应 2026-12-28 的 26 页版。
