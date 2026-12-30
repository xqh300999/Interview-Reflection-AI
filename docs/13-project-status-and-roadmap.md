# 项目状态与剩余工作

- 更新时间：2026-12-30
- 当前分支：`main`（v0.1.0 发布；`feat/project-scaffold` 已合并）
- 当前阶段：**v0.1.0 已公开发布（2026-12-29，D056）**；Sprint 1 收尾，问题卡文本编辑、整组/单题/整场软删除与恢复、整场已软删除复盘人工永久擦除（D040）、场次 Markdown/JSON 导出、全库 JSON 备份导出、待复习队列最小版、复习历史、文字重答与用户自评对比、Mock 模型调用统计、提取规则离线评估基线、跨场次高频主题汇总、单场估算预算上限、真实 LLM 结构化提取、语音反思上传/转写、调用前配额/估算成本硬上限、失败模型调用观测、浏览器端语音录音、Docker 启动路径加固及容器链路实测（D035，2026-12-24）、PostgreSQL 时间戳兼容修复（D036）、完整 JSON 导出补全（D037）、问题卡考察方向与严重度纠错（D038）、跨场次模型调用与估算费用总览（D039）、单场 JSON 备份导入为可编辑的新副本（D041）、问题卡问题类型人工纠错（D042）、跨场次复习重点聚合（D043）和全库 JSON 备份导入为独立新副本（D044）已闭环，并已交付课程两周 MVP 演示视频（D045），于 2026-12-24 通过第 7 节课程两周 MVP 九条验收（D046），并于 2026-12-25 完成任课教师授权范围内的智能评审历史记录读取、转换与隔离库导入验证（D047），并提供可重复运行的核心链路浏览器 E2E（D048），随后于 2026-12-25 扩展到问题组恢复、导出下载和单场/全库备份导入的 15 步 E2E（D049）；同日完成隔离 PostgreSQL 16.16 Compose 环境的并发导入/复习、重启持久化、迁移失败重试和 30 分钟负载验证（D050）。收尾时 D051 把可重复浏览器 E2E 扩到 24 步（语音反思、模型调用/预算、响应式、可访问性与键盘），并完成隔离 Docker Compose + PostgreSQL 的 API 主链路验证；D052 为文字导入和语音转写加入可选 `Idempotency-Key` 的失败后手动重试与结果幂等，仍执行 D031 调用前硬上限且不重复记账；D053 为活动场次增加用户主动触发的 AI 诊断，持久化整场摘要和逐题发现，在首页标记“已 AI 诊断”，并为缺失复习任务的活动题补齐任务（不覆盖已有学习状态），支持可选 Idempotency-Key；D054 支持音频复盘导入后后台分段转写、播放原始音频、显示进度与转写结果，并可按句子时间片段点击跳播；D055 支持用户在转写完成后编辑转写文本、请求 AI 审核生成草稿，并手动确认把草稿应用为问题卡（草稿不会自动写入）；D056 完成 MIT 许可、项目总结与 AI 使用说明、可重建镜像的发布 Compose、跨平台离线部署包和 v0.1.0 发布。
- MVP 判断：**课程两周 MVP 功能验收通过（9/9，D046，2026-12-24）**；按长期完整产品约完成 **20% 到 25%**（人工估算，不是自动测量）。D020–D056 补齐了学习、删除、导出、Mock 调用观测、提取回归评估、跨场次主题汇总、单场预算阈值、全库备份、真实 LLM 提取、语音反思上传/转写、调用前硬上限、失败调用观测、浏览器录音、复习历史、Docker 启动路径加固、PostgreSQL 时区修复、完整 JSON 备份字段、问题卡考察方向/严重度与问题类型纠错、跨场次模型调用总览、整场已软删除数据永久擦除、单场 JSON 备份导入为新副本、跨场次复习重点聚合、全库 JSON 备份导入为独立新副本、课程两周 MVP 演示视频、D035 Docker Compose 容器链路验证、D054 音频复盘后台转写/回放/逐段定位和 D055 转写审核草稿与用户确认应用的小闭环；D045 已交付合成数据、Mock 与隔离库的 3 分 55 秒 1080p 讲解式演示成片；D035 的容器链路验证已于 2026-12-24 用 WSL2 Docker Engine 29.1.3 + Compose 2.40.3+ds1 完成（见第 0 节）。D050 已补单机隔离 Compose 环境下的 20 并发导入/复习、API 与 Compose 重启持久化、迁移失败重试和 30 分钟读多写少负载；更大规模、多实例与生产容量仍是发布加固项。D053 已支持活动场次主动 AI 诊断和复习任务补齐，不自动调用模型，不覆盖人工改过的题；D054 已接入百炼 ASR 单价估算和持久音频文件，D055 已实现转写后的审核草稿与用户确认应用（默认 Mock，真实 LLM 审核尚未验证）。项目负责人于 2026-12-30 口头确认已人工实测真实物理麦克风（口音覆盖暂不处理）并已人工核对费用账单，原始记录未写入仓库，当前答辩材料不再把这两项列为未验证。真实 AI 语义质量对照、全流程的交互式浏览器 E2E（D055 已覆盖 27 步核心链路，含音频导入、转写审核与应用）仍是发布加固项，不属于本次课程 MVP 验收的 blocker；课程 MVP 验收通过也不等于可发布的生产版本。

## 0. 已闭环切片

### 2026-12-30 答辩演示转为可编辑 PowerPoint（非产品功能变更）

- 范围与交付：按用户要求把 23 页瑞士风网页演示转成普通、可编辑的 PowerPoint，并用它覆盖 `assets/presentation/defense-notebook-presentation-v1.0.pptx`；原 26 页 PPTX 被同名文件替换，旧 35 页讲稿 DOCX/PDF 与 12-28 自测报告保留。新增 `assets/presentation/build_swiss_pptx.py`，通过 python-pptx 生成 16:9 的原生文本框、形状、直角网格和三张既有隔离 E2E 截图（不是整页截图），并把 `deck-v2` 的 23 条逐页讲稿写进每页备注。
- 验证与排版修复：最终文件 23 页、327,246 字节、3 张图片，23 页均有备注且所有形状位于画布内；用 LibreOffice 以 120 DPI 渲染全部 23 页并逐页目视检查，未见正文越界或图注遮挡。修复首轮渲染发现的形状主题投影、页码装饰断行、卡片备注孤字、箭头缺字、重复说明及两处中英文断行问题；去掉额外重复页脚，保留“一页一个结论”的讲述节奏。`build_deck.py` 的旧 26 页输出改为 `defense-notebook-presentation-legacy-26p.pptx`，避免旧脚本意外覆盖当前交付。
- 边界：这是演示文件格式转换与排版收口，不改产品代码、测试、迁移、API、数据库、模型或 D046 验收结论，也不新增 D 编号；网页版 `deck-v2/index.html` 和讲稿 `NOTES` 仍为事实与文案的源。

### 2026-12-30 答辩演示瑞士国际主义网页版（非产品功能变更）

- 范围与交付：按用户要求使用 `guizang-ppt-skill` 重排答辩演示，新增 `assets/presentation/deck-v2/index.html`（23 页、横向翻页、IKB 单强调色、全无衬线、直角网格；支持 `P` 演讲者模式、`N` 讲稿、`ESC` 宫格与 `B` 低功耗）。`build_swiss_deck.py` 从 Swiss 模板重建，三张截图来自既有隔离 E2E；该轮原 26 页 PPTX、讲稿 DOCX/PDF 与产品功能未改。
- 内容与口径：按“为什么做 → 做成什么 → 怎么做 → 怎么证明”组织，每页保留可直接念出口的结论、结构和证据，并内嵌 23 条逐页讲稿（计划 35.9 分钟）。事实以 D046/D050/D055/D056 为准：**160 passed / 3 个非阻断警告、27/27 E2E（12-28 隔离套件）、17 个迁移、3/3 发布容器健康、Mock 导入生成 1 个问题组并进入 ready、发布验证未调用真实付费 LLM/ASR**；移除旧稿中无依据的“两会话、0.14 秒、原始 JPG 未进入 JSON 导出”说法，并校正复习重点口径：同一题重复标签只计一次，`pending` 与 `skipped` 合为未掌握，`completed` 计入已掌握。
- 验证与边界：`validate-swiss-deck.mjs` 输出 “Swiss deck validation passed: 23 slide(s).”；`validate-presenter-mode.mjs` 输出 “23 slides, 23 notes, 35.9 planned minutes, 0 errors, 0 warnings.”；`check-presenter-runtime-sync.mjs` 两项 PASS。用本地 headless Chromium 以 1280×720、1280×800、1366×768、1440×900、1600×900、1920×1080、2560×1440 七种视口渲染并检查 23 页：正文内后代不越出正文槽，kicker、标题、导语、正文和页脚互不重叠，全部通过。按用户反馈修正第 14 页图片压住正文，并加固第 11、7 页的图片/双栏高度边界；另已修正第 4、19 页事实口径，目视复查第 14、11、7 页。本次未改 backend/frontend/测试/迁移，未调用模型、未读取私有材料，不改变 D046 的 MVP 验收结论；本次改版未 push。
- 用户反馈（2026-12-30）：按用户确认，第 20 页“未验证”清单删除真实物理麦克风/口音覆盖和供应商账单核对两项（口音覆盖暂不处理，费用估算口径不变）。真实物理麦克风与账单为项目负责人口头确认的人工检查，仓库未附原始记录；“估算费用不等于供应商账单”的功能口径保持不变。

### 2026-12-29 MIT 开源、AI 使用说明与 v0.1.0 离线部署包（D056）

- 范围与授权：用户确认采用 MIT 许可、将仓库公开到 `main`、创建 v0.1.0 GitHub Release，并交付无需自行构建的离线部署包；AI 使用说明与项目协作者信息需按实际如实表述。本轮不改变业务行为、模型、API 或数据库迁移。
- 许可与说明：新增根目录 `LICENSE`（MIT，Copyright (c) 2026 xqh300999 and contributors）和 `docs/16-project-summary.md`（项目总结、技术边界、协作与 AI 使用说明、验证证据和已知限制）。早期“单人开发”只是当时规划约束，当前执行方式由项目负责人负责范围、验收与发布，DeepSeek Harness 辅助实现和测试；不虚构贡献比例或未核实署名。
- 离线交付：`infra/docker-compose.release.yml` 将 Web/API 绑定至 `127.0.0.1`，PostgreSQL 不对外暴露端口，并保留 `postgres_data` 与 `audio_data` 两个命名卷；`infra/offline-release/` 提供启动/停止脚本与包说明。`assets/releases/v0.1.0/defense-notebook-v0.1.0-offline-deploy.zip`（682,577,830 bytes；SHA-256 `88341dd6ced4e5463ad7df3523e41c400ea82547a78c2ed582a82ca5dca244d6`）包含 API、Web、PostgreSQL 三枚镜像 tar.gz、发布 Compose、启动/停止脚本、`LICENSE`、`VERSION.txt`、`SHA256SUMS.txt` 和快速说明；同名 `.sha256` 文件用于校验。二进制 zip 由 `.gitignore` 排除，仅作为 GitHub Release asset，不提交到源码树。
- 脚本与文档：新增 `docs/17-offline-deployment.md`，说明 Docker Engine/Compose 要求、离线包内容、Windows PowerShell 与 Linux/macOS shell 的启动/停止方法、`down` 保留卷与 `down -v` 删除数据的区别、端口/镜像排查和仅限本机演示的边界。PowerShell 5.1 下 UTF-8 无 BOM 会被误解析，发布脚本带 UTF-8 BOM 并完成语法解析；Windows/macOS 脚本未在 Docker Desktop/macOS 上实跑。
- 实测环境：WSL2 Ubuntu 26.04.1、Docker Engine 29.1.3、Compose 2.40.3+ds1；从发布工作树构建 `defense-notebook-api:v0.1.0` 与 `defense-notebook-web:v0.1.0`（Next.js 16.4.6，7 页），PostgreSQL 使用 `postgres:16-alpine`。删除本地发布镜像与卷后，从解压的离线包执行 `sh start.sh`：成功载入三枚镜像，空卷迁移 17 个 Alembic revision 至 `f8c2d4e6a1b3`，PostgreSQL、API、Web 三容器健康，`/api/v1/health`、Web `/` 与 CORS 预检 HTTP 200，`sessions` 初始为空；Mock 导入成功生成 1 个问题组，场次状态 `ready`。
- 持久化与默认值：通过 API 写入的场次与 `/app/runtime/audio/d056-persistence-check.txt` sentinel 在 `sh stop.sh` 后再次 `sh start.sh` 仍存在，迁移不重复执行，Web/API 再次 200。容器默认没有 `DASHSCOPE_API_KEY`/`API_KEY` 环境变量，LLM 默认仍为 Mock；ASR 未提供 Mock Provider，配置真实密钥前音频会停在可读的失败状态。本轮没有调用真实付费 LLM/ASR，没有验证真实账单或语义质量。
- 自动化与边界：`backend/tests/test_deployment_artifacts.py` 新增 3 项部署契约断言（发布 Compose 的镜像、卷、端口、健康检查和脚本/许可/包文件一致性）；最终后端 **160 passed, 3 个非阻断警告**，`ruff check app tests alembic` 通过。构建日志有 2 条 npm audit 提示（1 low、1 critical），未升级依赖；本轮没有在 Docker 中重跑浏览器 E2E（27/27 仍是相同应用代码的历史验证），本轮容器验证为 HTTP/CORS、迁移、导入、默认 Mock 与重启持久化冒烟。该包是课程答辩/本地演示交付，不是生产部署：无认证、HTTPS、多用户、备份/恢复编排或高可用，不能直接暴露公网。

### 2026-12-28 答辩演示与自测材料（非产品功能变更）

- 交付：`assets/presentation/` 下新增 26 页答辩幻灯片 `defense-notebook-presentation-v1.0.pptx`（含逐页演讲者备注）、35 页讲稿与追问准备 `defense-notebook-speaker-notes-and-qa-v1.0.pdf`（同名 DOCX 可编辑）及 `self-test-report-2026-12-28.md`。内容围绕课程项目答辩：问题、产品演示、技术与数据边界、真实调用的成本/失败处理、不足与下一步。该同名 PPTX 后于 2026-12-30 由 23 页可编辑版覆盖（见本文件 `## 0` 顶部）；旧 35 页讲稿仍对应 26 页版。
- 本轮自测（2026-12-28，被测 HEAD `42f1a9b`）：后端 **157 passed, 3 个非阻断警告, 67.03s**；浏览器 E2E **27/27 PASS**（run `20261228104634-17556`，隔离 SQLite、Mock、本地 ASR stub、合成音频）；前端 ESLint 无报错，`next build` 成功（Next.js 16.4.6，7 页）；`backend/runtime/dev.db` 的 SHA-256 与既有基线一致，未改开发库。未调用真实付费 LLM/ASR、未读取私有样本、未 push；本轮未改应用代码、测试或迁移。
- 边界与一致性：这是演示与验证证据整理，不新增功能、D 编号或验收结论；不改变 D046 的课程两周 MVP 9/9 通过判断。演示截图取自隔离 E2E 或合成数据，E2E 的成功不能替代真实 AI 语义质量、真实付费 ASR 账单核对、真实物理麦克风质量、用户留存效果或生产容量验证；既有 Docker/PostgreSQL 与长跑证据仍引用 D050，而不是本轮新开测试。自测的 3 条 warning、未验证范围与复现命令见自测报告。

### 2026-12-25 智能评审历史记录读取与导入（D047）

- 范围与授权：依用户说明在任课教师授权范围内，通过正常登录读取“智能评审系统”历史记录；被回收/已占用账号跳过，未绕过登录、验证码或权限。先只读 1 条 completed 记录确认结构、转换并在隔离库页面查看，再追加 3 条已完成样本（累计 4 条）。原始详情、Cookie、备份和隔离库只在 Git 忽略的 `backend/runtime/history-import-private/`；不调用真实 LLM/ASR、不改开发库、不 push。
- 实现：新增 `backend/app/services/review_history_import.py`（离线 CLI）和 `backend/tests/test_review_history_import.py`（17 项）。将外部详情 `data = { session, speeches, aiReviews, qaRecords }` 转为现有 `SessionBackupImport` 可校验的 `export_version=2` 单场备份，再复用 D041 的 `POST /api/v1/sessions/import-backup` 创建独立新副本。不新增表、迁移、API、依赖或前端。`speeches` 变 `transcript_turns` 并重建 `raw_text`；按根题分组并保留追问父子链；未回答问题保留但不造 Answer；`aiReviews`、源评分/等级/综合反馈等不映射。
- 关键结构与坑：`session.id` 是 UUID，子记录 `session_id` 和详情路由用 `session.session_id` 短码；列表 `speech_segment_count` 与详情实际 `speeches` 长度不一致（4 条为 45/47/49/33 对 108/111/145/74），以详情数组为准；`answer_text` / `answered_at` 可同时为 null。导入沿用新副本语义，源/副本 UUID 不相交；默认 `presentation / ready / severity 3 / intent_codes []`，无复习任务。
- 验证：隔离 SQLite、独立后端 `127.0.0.1:8010`、`LLM_PROVIDER=mock`。4 条均导入 201、详情可查，合计 438 转写、70 组、123 题、110 答、13 未答、0 未匹配，`model_usages`、`review_tasks`、`reflections`、`retry_answers`、`review_events` 均为 0；首条用隔离前端查看过场次详情页，追加 3 条只做隔离 HTTP/数据库校验。后端全量 **128 passed, 2 warnings in 38.36s**（文档同步后复跑 **128 passed, 2 warnings in 31.99s**），`ruff check app tests alembic` 通过；`backend/runtime/dev.db` SHA256 前后均为 `D7846983…A7176BE8`（557,056 字节，mtime 2026-12-23 21:59:09 +08:00），未改。
- 边界与文档：新增脱敏说明 `docs/14-review-history-import.md`，决策见 D047；代码、测试、文档本地提交，未 push。没有做追加样本的浏览器/E2E、自动登录/抓取/定时同步或开发库导入；D047 不是 D044 所说的“导入历史”（备份导入批次记录），也未改变 D046 的课程 MVP 验收结论。

### 2026-12-25 可重复核心链路浏览器 E2E（D048）

- 目标与范围：此前基于 headless Edge/CDP 的浏览器验收分散在一次性脚本与临时库中。D048 新增纯 Node 套件 `e2e/run.mjs`（辅助 `e2e/lib/cdp.mjs`、`e2e/lib/process.mjs`，说明 `e2e/README.md`），从新建复盘一直验证到单题/场次删除恢复；不新增产品表、迁移、API 或运行时依赖，不引入 Playwright/Puppeteer，不执行 npm install。
- 隔离与运行：每次运行在已忽略的 `backend/runtime/e2e-runs/<UTC 时间戳-进程号>/` 创建独立 SQLite，执行 `alembic upgrade head`，设置 `LLM_PROVIDER=mock`，动态分配 FastAPI、Next dev server 与 Edge CDP 端口；不触碰 `backend/runtime/dev.db`、私有样本或真实 LLM/ASR。`finally` 停止本轮启动的子进程；失败时保留截图、`failure.txt` 与前后端日志。
- 10 个步骤：首页数据备份区 → 新建复盘表单导入合成问答 → API 读取场次/问题 ID → 页面编辑组名、问题/回答、问题类型、意图和严重度 → 整页刷新保留 → 复习中心筛选澄清题、自评 5 分并标记已掌握 → 保存第 1 次重答和三维度对比并刷新 → 删除单题并从已删除区恢复 → 删除场次并在首页已删除列表确认 → 恢复场次并确认详情可访问。验收同时检查页面状态与业务 API 持久化结果。
- 验证：`node e2e\run.mjs` **10/10 通过**，成功产物为 `01-session-imported.png` 到 `05-session-deleted.png`；`node --check` 与辅助模块语法检查通过。最终复跑后端全量 **128 passed, 2 warnings in 27.35s**，`ruff check app tests alembic` 通过；前端 ESLint 无输出、`next build` 成功（Next.js 16.4.6，7 页）。本轮未改后端/前端业务代码，未改开发库，未调用真实 LLM/ASR，未读取私有样本，未 push。
- 坑与边界：Next dev 首屏 hydration 未完成时直接填表会显示 DOM 有值但 React 状态为空，创建页需等待输入就绪；等待文本须使用实际文案（“已记录对比”“删除整场复盘？”），删除后的列表验证使用 `GET /sessions?include_deleted=true`，恢复后应轮询业务 API 而不是等到通用按钮。该套件只覆盖核心 10 步；浏览器录音、文件上传/下载、全库导入、真实 AI/ASR、真实物理麦克风、并发和长时间运行仍不在范围内，D046 的验收结论与发布边界不变。

### 2026-12-25 可重复 E2E 扩展到问题组恢复、导出下载与备份导入（D049）

- 范围：D048 的可重复套件此前只覆盖核心 10 步。`e2e/run.mjs` 增加 5 步（共 15 步）：11 删除并恢复已编辑的问题组；12 实际点击导出单场 JSON 与 Markdown 并读取下载文件；13 通过首页用下载的单场 JSON 导入独立新场次；14 实际点击全库 JSON 导出，核对原场与副本同时存在；15 用下载的全库 JSON 导入并确认新增独立副本。不新增产品接口、表、迁移或依赖。
- 实现：`e2e/lib/cdp.mjs` 通过 CDP 下载行为支持真实链接下载，并在隔离 run 的 `downloads/` 目录等待文件；`setFiles()` 在 `DOM.setFileInputFiles` 后等待 150ms，若 input 未进入处理态则派发一次冒泡的 `change` 事件，修复 headless Edge 未触发 React 文件选择处理的问题。继续使用隔离 SQLite、动态端口、Mock Provider 与合成数据。
- 验证：`node e2e\run.mjs` **15/15 通过**；成功产物在 `backend/runtime/e2e-runs/20261224173907-34156/artifacts/`（10 张步骤截图，`01-session-imported.png` 到 `10-library-imported.png`），下载文件位于同一 run 的 `downloads/`（单场 JSON、单场 Markdown 与全库 JSON 各一份）。首次运行在第 13 步等待“已导入为新场次：”超时；确认 `DOM.setFileInputFiles` 后 React change 未触发，修复后复跑通过。`node --check e2e/run.mjs` 与辅助模块语法检查通过；最终复跑后端全量 **128 passed, 3 warnings in 27.94s**，`ruff check app tests alembic` 通过，前端 ESLint 无输出、`next build` 成功（Next.js 16.4.6，7 个页面）。
- 边界：新增覆盖不包含浏览器录音、音频上传、超大备份、并发/长时间运行和真实 Provider；未改后端/前端产品代码、数据库或测试，未改 `dev.db`，未调用真实 LLM/ASR，未读取私有样本，未 push。D046 课程 MVP 验收结论不变。

### 2026-12-25 PostgreSQL 并发、重启持久化、迁移失败重试与 30 分钟负载（D050）

- 范围与环境：不改产品代码、迁移或依赖；在既有 WSL2 Ubuntu 26.04.1 LTS、Docker Engine 29.1.3、Compose 2.40.3+ds1 上以隔离项目 `d050verify`（PostgreSQL 16.16、API、Web，API/Web 基于干净 `HEAD` c265717 的 ext4 上下文）验证。Windows 主机仍无 Docker；测试不连接 `backend/runtime/dev.db`、不读取私有样本、不调用真实 LLM/ASR、不 push。
- 并发：基础 1 场次；同时发起 20 次 Mock 导入（`POST /api/v1/sessions/import`）全部 201，墙钟约 136.1ms；同时 20 次复习更新全部 200，墙钟约 106.8ms。结果 `sessions=21`、`review_tasks=21`、`review_events=21`、`model_usages=21`，21 次调用全成功，无 5xx/连接错误。证据 `backend/runtime/d050-concurrency-report.json`。
- 重启持久化：重启 API 容器，再对保留卷的 Compose 项目执行 `down` 后 `up`，场次/复习任务/复习历史/调用数均保持 21；全库导出（去掉 `exported_at` 后）的 SHA-256 前后均为 `05ae1ed90e04a2674ca71242a025ddb2ff105c7fcc35b03bac819d2700bc23d0`。证据 `backend/runtime/d050-persistence.json`。
- 迁移失败重试：在隔离数据库注入除零的临时 Alembic 修订，入口脚本重试 2 次后退出 1；迁移版本仍为 `2f8937f32558`，临时表未残留，数据仍为 21 条。移除坏迁移后入口退出 0，API health 正常。证据 `backend/runtime/d050-rollback-report.json`。
- 30 分钟读多写少负载：4 个读 worker 循环 6 个只读 HTTP 端点，约每 55 秒做 1 次新导入并回读其导出；实际 1800.3 秒，27,043 次读请求全部 200、66 次写请求（33 次导入全部 201、33 次回读导出全部 200），无错误；平均 15.02 次读/秒。结束时 sessions 21→54、review_tasks 21→54、`ModelUsage` 21→54（全成功）；估算费用仍为 0.000000，不推断供应商账单。读请求 P95 为 23.1–36.8ms，最大 219.4ms；导入 P95 43.1ms，回读导出 P95 30.2ms。证据 `backend/runtime/d050-load-report.json`。
- 收尾与边界：记录结束后执行 `docker compose -p d050verify down -v --remove-orphans`，三容器、项目卷和网络已删除；PostgreSQL 数据卷仅测试数据。本轮为阶段验证，不改变 D046 的课程 MVP 9/9 结论；单机 WSL2、合成数据、4 个读 worker 和 30 分钟窗口不能外推到多实例、生产容量、其他 PostgreSQL 版本或更长周期。未改 `backend/runtime/dev.db`（SHA-256 仍 `D7846983CF1DFA92D1FC034C05BC06A50156DB624100E0216197D010A7176BE8`，557,056 字节，mtime 2026-12-23 21:59:09 +08:00），未 push。
- 最终复跑：文档同步后不改代码，后端全量 **128 passed, 3 warnings in 27.27s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。验证报告在已忽略的 `backend/runtime/d050-*.json`。

### 2026-12-25 发布加固：24 步 E2E 与隔离 Docker/PostgreSQL 主链路（D051）

- 浏览器 E2E：在 D049 的 15 步基础上扩展到 24 步，覆盖 fake microphone 录音→停止→本地 ASR stub→编辑保存→刷新保留，音频文件上传/转写/编辑，首页模型调用与估算费用总览，单场预算阈值设置/清除与调用摘要，1600×900 和 390×844 的首页/新建/场次详情/复习/重答页面布局与按钮可访问名称检查，以及键盘 Tab/Enter 新建复盘、空状态和错误状态。
- 体验修复：390×844 首页横向溢出定位到网格卡片 min-content；为主 grid 子项与最近复盘文本增加 `min-w-0`/`break-words`，在 `next.config.ts` 关闭开发指示器；E2E 等待适配 hydration、实际文案、React 文件 change 与键盘事件。
- 验证：`node e2e\run.mjs` 24/24 通过（run `20261225051202-32196`，产物含 1600/390 截图与键盘创建截图）；后端全量 **128 passed, 3 warnings in 37.81s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 页）。
- 隔离 Docker/PostgreSQL（`d051verify`，PostgreSQL 16.16，基于干净上下文构建的 `d051verify-api/web` 镜像）：通过本地 ASR stub 完成 API 级主链路——备份导入→编辑→音频转写→反思保存并回读→重答/三维对比→复习→预算设置/清除→usage（1 次 ASR、12/7 tokens、0 费用）→总览→导出 v2→再导入独立新场次→软删/恢复；报告 `backend/runtime/d051-docker-fullchain-report.json`。未使用真实 LLM/ASR，未改开发库。
- 收尾边界：D051 的 Docker 主链路是 API/HTTP 验证；24 步浏览器 E2E 仍运行在隔离 SQLite、Mock 与本地 ASR stub，全流程 Docker 浏览器 E2E 未做；模型调用失败重试与幂等的最小安全方案当时尚未实现，随后由 D052 补齐。收尾时已停止隔离容器与 WSL 保活，未 push。

### 2026-12-25 模型调用失败后的手动重试与幂等（D052）

- 范围：只处理用户可见的失败后重试与幂等；不做自动重试调度、真实付费调用或新 Provider。`POST /api/v1/sessions/import` 与 `POST /api/v1/questions/{question_id}/reflection/transcribe` 同时接受可选 `Idempotency-Key`；无 key 的旧行为不变。
- 契约：key 去除首尾空白后为 1–200 个字符且不得含空白；按 `operation`（`session_import` / `reflection_transcription`）与 key 唯一。请求 hash 为规范化入参 JSON 或 question_id + 媒体类型 + 音频 SHA-256；同 key 不同请求 409，pending 的相同请求 409，succeeded 的相同请求重放原响应，不增加 Provider 调用或 budget 用量。
- 预算与记账：每个首次尝试或失败后的新尝试都会重新执行 D031 `ensure_model_call_allowed`，失败的 Provider 调用仍写入 `ModelUsage(status="failed")`（tokens/费用 0）并计入调用次数；已 failed 的同 key 请求再次尝试时 `attempt_count` +1；成功在事务中同时保存 `ModelUsage` 与幂等结果。
- 数据模型/迁移：新增 `idempotency_records` 表（operation、key、request_hash、status、attempt_count、result_session_id、response_json、error_message、created_at、updated_at；operation+key 唯一索引），迁移 `ccffdc0fbe4e` 下接 `2f8937f32558`。
- 体验：导入表单对相同字段值复用 key，输入变化换新 key；反思面板对同一次录音/同一文件失败复用 key，改动音频则换 key，5xx/网络/408/429 等可手动重试，普通 4xx 不保留重试态。未引入自动定时重试。
- 验证：后端全量 **134 passed, 3 warnings**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 页）。`node e2e\run.mjs` 在 Mock + 隔离 SQLite + 本地 ASR stub 上 **24/24 通过**（E2E 未新增失败后重试用例）。隔离 `d052verify` Docker Compose/PostgreSQL 16.16 API 全链路报告 `backend/runtime/d052-docker-fullchain-report.json`：导入和转写各重放一次且 upstream 调用数保持 1；同 key 不同请求返回 409；预算设置/清除、导出 v2、再次导入、删除/恢复、反思保存与重答/复习通过。迁移测试覆盖新表升降级。未改 `backend/runtime/dev.db`、未调用真实付费 LLM/ASR、未读取私有样本、未 push。
- 边界：幂等依赖调用方提供稳定 key；pending 记录没有租约/自动过期清理，也没有跨进程自动恢复；未验证真实上游超时后的手动重试。`backend/runtime/dev.db` 未执行新迁移（开发读库方式不变）。

### 2026-12-25 导入复盘的主动 AI 诊断与复习任务补齐（D053）

- 范围与入口：新增用户主动触发的 `POST /api/v1/sessions/{session_id}/diagnose`（可选 `Idempotency-Key`，作用域 `session_diagnosis`），不随导入自动调用模型。只读取活动场次的活动问题组与问题，诊断后在首页最近复盘标记“已 AI 诊断”，并给仍缺少 `ReviewTask` 的活动问题补建任务；已有任务、自评、复习历史和人工改过的考察方向/严重度不被覆盖，软删除题不参与。
- 数据与输出：新增 `session_diagnoses` 表和迁移 `d4c7f9a1b2e3`（下接 `ccffdc0fbe4e`），每场仅保存最新一份整场摘要、strengths、priority_gaps、next_actions 和逐题 `question_findings`（`question_id`、`group_title`、`question_text`、`gap_kind`、`gap`、`next_step`），另存 provider、model_name、tokens、估算费用、延迟、分析时刻和本次新增任务数。模型结果经过严格引用/字段校验后，整场诊断与任务补齐同事务提交；非法输出 502 不落库，空问题场次 422，未知或已删除场次 404。
- 预算与幂等：每次真实 Provider 调用前执行 D031 `ensure_model_call_allowed(..., session_id=session_id)`；新增 `diagnosis` 任务类型，成功写实际 tokens/估算费用/延迟，失败写 `tokens=0`、`estimated_cost=0` 的 `ModelUsage(status="failed")` 并计入调用次数。请求哈希只基于 `session_id`（无请求正文，且成功诊断会改变问题字段）；同 key 成功重放、同 key 不同场次冲突 409，失败后同 key 重试仍要重新通过 D031 前置上限。前端在 `title + question_groups` 改变时换新 key。
- 验证：新增 `test_session_diagnosis_api.py` 6 项与 `test_bailian_provider.py` 2 项（并同步既有诊断前后测试夹具/迁移 head 断言）；后端全量 **142 passed, 3 warnings in 35.28s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 页）；`node e2e\run.mjs` **25/25 通过**（run `20261225152954-35928`），在原有 24 步基础上实际点击“开始 AI 诊断”、检查详情发现和“已 AI 诊断”标签及刷新保持。文档同步后最终复跑 **142 passed, 3 warnings in 38.51s**，`ruff`、ESLint、`next build`（7 页）和 `node e2e\run.mjs` **25/25 通过**（run `20261225153902-36920`）均再次通过。未改 `backend/runtime/dev.db`、未调用真实付费 LLM/ASR、未读取私有样本、未 push。
- 边界：诊断只对活动场次手动、同步触发；不随导入自动分析，不做批量/后台调度，不重写用户问题卡内容或清空复习任务。它不替代缺口、语音转写清洗或长音频播放链路，也不代表真实 LLM 语义质量评估已经完成。

### 2026-12-26 音频复盘后台转写、回放与逐段定位（D054）

- 范围与用户入口：按用户要求支持“导入一段音频→后台转写→详情回放与逐段定位”；新建页可选音频，填写可选标题后上传，成功后创建新场次并跳到详情。不自动生成问题卡；转写清洗、要点合理性和是否进入分析由 D055 接续（仍需用户主动审核并确认应用）。保留旧文字导入和题内语音反思入口。
- 接口与后台：`POST /api/v1/sessions/import-audio` 接收 multipart `audio`、可选 `title`/`session_type`，返回 201 的 `SessionResponse`；`GET /api/v1/sessions/{session_id}/audio` 播放文件，`GET /sessions/{session_id}` 返回 `audio`。新增 `session_audios` 表与迁移 `e6a9c4b2d7f1`（下接 `d4c7f9a1b2e3`）；通过 `BackgroundTasks` 和 `app.state.session_factory` 在场次提交后独立转写，轮询详情即可看到进度，离开页面不取消。初始场次 `transcribing`、音频 `queued`，成功后音频 `completed`/进度 100%、场次 `ready` 并填入 `raw_text`；失败写 `failed`/`audio_failed` 和可读错误。进程内任务无队列、取消、重启恢复或 SSE/WebSocket。
- 校验与转写：支持 mp3/m4a/wav/ogg/webm 等常见后缀，空文件 400、不支持的类型 415、超过 100MB 413、无有效时长/过长 400、未知或软删除场次 404；标题最多 200 字符、场次类型最多 50，未填标题取文件名 stem。保存文件后用 FFmpeg 探测时长并转 16kHz 单声道 PCM WAV，按约 200 秒一段、最多 4 段（约 800 秒）顺序调用百炼 ASR；`AUDIO_CHUNK_SECONDS`、`AUDIO_MAX_CHUNKS`、`AUDIO_MAX_BYTES`、`AUDIO_STORAGE_DIR` 可配置。每段调用前仍执行 D031 硬上限，成功写 ASR usage 并追加转写/进度，失败写 0 token/0 费用但计次；成功费用按音频秒数与 `ASR_PRICE_PER_SECOND=0.00022` 元/秒估算，不是供应商账单。
- 回放与片段：音频返回 `original_filename`、媒体类型/字节数/时长、状态、`progress_percent`、`processed_ms`、完整 `transcript`、`segments`（`start_ms/end_ms/text`）、Provider/模型、错误及时间；`has_file` 表示文件存在，不返回 `stored_name` 或绝对路径。句子按标点和换行切分，在分段时间范围内按字符权重估算起止；前端可点击片段跳到对应毫秒并高亮，详情轮询刷新。无上游词级时间戳，这是逐段定位而非逐字对齐。
- 隐私与文件边界：原始音频仅以本地私有文件存于 `AUDIO_STORAGE_DIR`（默认 `backend/runtime/audio`），不提交；软删除场次和请求隐藏音频并返回 404，恢复后可见；永久擦除删除音频行及对应文件。JSON 导出/备份不含音频本体、内部路径，也不支持从备份恢复音频。旧 D030/D033 题内反思音频仍仅在请求内存中使用、不落盘；用户本轮许可仅用于 D054 的复盘音频链路。未写入真实用户音频，验证仅用合成音频/本地 ASR stub。
- 前端：新建页新增“文字导入/音频导入”切换；音频表单选择本地文件、可填标题并提交后跳到新场次详情。详情音频卡提供播放器、转写状态与进度、完成后全文和可点击时间片段（点击改变 `currentTime` 并高亮）；不新增依赖或大范围重构。
- 验证：新增 `test_session_audio_api.py` 7 项并补充 ASR/迁移/预算测试，后端全量 **149 passed, 3 warnings in 43.03s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出、`next build` 成功（Next.js 16.4.6，7 页）。`node e2e\run.mjs` **26/26 通过**（run `20261225161047-42988`，隔离 SQLite、Mock 与本地 ASR stub）：真实文件选择合成音频，看到转写中/完成，点击时间片段验证跳播与高亮；截图 `20-audio-transcribing.png`、`21-audio-completed-segment-jump.png` 已查看。文档同步后最终复跑 **149 passed, 3 warnings in 50.15s**，`ruff`、ESLint、`next build`（7 页）和 `node e2e\run.mjs` **26/26 通过**（run `20261225162802-42352`）均再次通过。未改 `backend/runtime/dev.db`、未调用真实付费 ASR、未读取私有样本、未 push。
- 边界与验证缺口：后台转写是本机单实例进程内任务，不保证重启后恢复或跨实例；不支持并发上传幂等、取消、上传续传、说话人分离、词级时间或音频备份导入；转写后的清洗、合理性判断和用户确认应用已由 D055 接续。新增迁移未写入开发库（仍停在 `f7dc23021300`），如需在开发库使用音频导入，先备份并迁移。真实百炼长音频调用和费用账单仍未验证。

### 2026-12-26 转写后的 AI 审核草稿与用户确认应用（D055）

- 范围与用户决策：按用户“转写后用 AI 过一遍、判断是否合理、是否成为复盘由用户决定”的要求，在转写完成后提供可编辑文本、AI 审核与草稿预览；导入和转写本身不自动调用审核，不自动把草稿变成问题卡，也不自动触发 D053 诊断。只有用户再次点击“应用草稿到问题卡”才写入。
- 接口与前置条件：`POST /api/v1/sessions/{session_id}/audio/review` 接收 `{"transcript": "..."}`（trim 后 1–500000 字），支持可选 `Idempotency-Key`；要求活动场次、音频 `completed`、转写非空、尚无问题组/发言且未应用，否则按情况返回 404/409/422。返回完整 `SessionResponse`，审核状态位于 `audio.review_*`。`POST .../audio/review/apply` 无 body，同样支持可选幂等键；必须有已审核、`review_is_reasonable=true`、问题组草稿并通过再次校验，否则 409；重复应用 409。成功 review 的同键同输入重放返回当前场次，不重复调用/记账；失败后同键可重试。
- 审核输出与严格校验：新增 `transcript_review` Provider 任务（Mock/百炼，默认仍 Mock），输入用户编辑后的转写，输出 `is_reasonable`、`issues`、`cleaned_transcript`、`question_groups` 草稿、provider/model；要求合法 JSON、字段严格、合理论证一致（is_reasonable=false 时不得给可应用问题组）、清洗稿不得改写问题、问题组/题号一致、问题来源和回答引用通过既有提取校验等。输出或网络错误返回 502，不保存半成品草稿；可读错误来自模型/校验。重新编辑转写需重新审核；新审核覆盖当前草稿，已应用后禁止再次审核/应用。
- 数据与确认应用：`session_audios` 通过迁移 `f8c2d4e6a1b3`（接 `e6a9c4b2d7f1`）新增 8 列：`review_is_reasonable`、`review_issues`（默认 `[]`）、`review_cleaned_transcript`、`review_question_groups`（默认 `[]`）、`review_provider`、`review_model_name`、`reviewed_at`、`review_applied_at`。用户确认应用后，仅对尚无问题组/发言的场次把清洗稿写入 `raw_text`，重建 `turns`，生成问题组/问题、回答、追问父子链和每题初始 `ReviewTask`，场次置 `ready` 并记录 `review_applied_at`；不覆盖已有题、不删除旧审核证据。
- 费用与幂等：审核调用前执行 D031 的单场/全局调用次数和估算费用硬上限，耗尽返回 429；成功调用写 `ModelUsage(task_type="transcript_review")` 的真实 token、耗时、估算费用；进入 Provider 后失败写失败 usage（0 token/0 费用）并可同键重试。应用草稿不再调用模型，不产生费用。新审核/应用沿用现有幂等记录，成功重放不重复记账。
- 前端：详情页音频转写卡新增“AI 审核转写”区，文本域默认填入当前转写；用户可编辑后请求审核，展示合理/需修改、问题清单、可编辑的清洗稿和问题组草稿，审核通过后才启用“应用草稿到问题卡”；说明审核会消耗一次模型调用且草稿在应用前不会写入问题卡，应用后显示已应用状态。
- 验证：新增 `test_session_audio_review_api.py` 4 项（审核/应用、需修改、失败同键重试、预算）及 `test_bailian_provider.py` 4 项审核 Provider 测试（成功/不一致/改写问题/超时）；后端全量 **157 passed, 3 warnings in 72.41s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出、`next build` 成功（Next.js 16.4.6，7 页）。最终 `node e2e\run.mjs` **27/27 通过**（run `20261225170546-19672`，隔离 SQLite、Mock 与本地 ASR stub）：真实上传/转写后编辑文本、触发审核、验证草稿未自动入卡、再次点击应用后生成 2 组/2 题；新截图 `22-audio-review-draft.png`、`23-audio-review-applied.png` 已查看。应用前旧提示文案“尚未写入问题卡”的显示条件已按 `review_applied_at` 修正。未改 `backend/runtime/dev.db`、未调用真实付费 ASR、未读取私有样本、未 push。
- 边界：这是用户确认制的一次审核草稿，不保存多轮审核历史、不自动重试/调度，不是真实 LLM 语义质量验收；只支持尚无问题卡的音频场次；草稿应用后不能再改由审核生成的问题卡（仍可走既有问题卡编辑）；不包含音频清洗后重新分段时间、说话人分离或低置信度标注。审核结果不自动触发 D053 诊断或覆盖人工学习状态。

### 2026-12-23 Docker 启动路径加固（D035）

- 范围与动机：针对既有 Compose 从未在容器引擎中运行，修复新库不会自动迁移、前端 API 地址不是构建期参数、构建上下文可能带入本地密钥/运行数据的问题；本机没有容器引擎，不把静态检查或 SQLite 入口验证说成容器启动成功。
- 后端与 Compose：`backend/Dockerfile` 复制 Alembic 配置、迁移和 `docker-entrypoint.sh`；入口用 `/bin/sh`、`set -eu`，先 `alembic upgrade head`，默认最多重试 30 次、间隔 2 秒（可配置），成功后 `exec` 原 uvicorn 命令。API 增加 `/api/v1/health` healthcheck，Web 用 `depends_on: service_healthy` 等 API 就绪；Web 的 `NEXT_PUBLIC_API_URL` 通过 build arg 在 `next build` 前注入。
- 构建上下文：前后端 `.dockerignore` 排除 `.env`、`.env.*`（保留 `.env.example`）、后端 `*.enc` 和 `runtime`；未把真实密钥或运行数据库加入镜像/Compose。开发环境仍用内网开发口令，仅供本地课程演示。
- 已执行验证：后端全量 `.\.venv\Scripts\python.exe -m pytest -q` 为 **93 passed, 3 warnings in 26.50s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。新增 `backend/tests/test_deployment_artifacts.py` 4 项，覆盖迁移文件与启动顺序、Compose 健康依赖与构建参数、前端构建期注入和 `.dockerignore` 排除项。在隔离空 SQLite 库上通过真实 `alembic.exe` 运行入口：执行 12 个迁移到 `f7dc23021300 (head)`，再执行传入命令 `echo entrypoint-real-ok`，退出码 0。
- 边界与 Git：本机没有 Docker 引擎，未构建镜像、未启动容器，未验证 PostgreSQL 或迁移暂时失败后的重试等待；SQLite 入口验证不等于容器/PostgreSQL 验证。开发库仍为 `f7dc23021300`，未执行新的业务写入；未调用 LLM/ASR、未读取私有样本、未 push。本地 venv 的 Alembic 控制台入口曾静默退出，本轮在项目 venv 内重装 Alembic 1.20.1 修复，未改应用代码。功能提交 `8bbedde`。

### 2026-12-24 Docker Compose 容器链路实测（D035 回填）

- 范围与环境：用户重启后提供可用的 WSL2 Ubuntu 26.04.1 LTS，已允许继续 Docker 验证；在 WSL 内安装 Docker Engine 29.1.3 与 Compose 2.40.3+ds1，Windows 主机仍没有 Docker。直接构建 `/mnt/e/软件工程-ai面试/infra` 时，BuildKit 被旧 `backend/.pytest_cache` 的 Windows ACL 拒绝 `xattr`（`.dockerignore` 已排除该目录；未删改原目录或绕过权限）。用 `git archive HEAD` 把干净提交 `874a796` 导出到 `/tmp/d035-verify-context`（ext4）后构建；Docker Hub 直连超时，改用 WSL Docker daemon 的 `registry-mirrors`。这些是本机环境处理，不是仓库代码或业务数据修改。
- 真实容器链路：`docker compose -p d035verify build` 生成 API（306 MB，Python 3.13-slim）与 Web（1.52 GB，Node 24-alpine）镜像；`docker compose -p d035verify up -d --wait --wait-timeout 240` 后 PostgreSQL 16.16、API、Web 三服务健康并映射 5432/8000/3000。空卷由 API 容器的真实入口执行全部 13 个 Alembic 迁移到 `2f8937f32558 (head)`，`GET /api/v1/health` 返回 200，`GET http://127.0.0.1:3000/` 返回 200（25,357 字节）。以 Mock 导入合成“校园二手交易平台答辩复盘”返回 201（1 场、4 组、7 题、14 条转写）；首题复习 `completed`/自评 4/间隔 1 天返回 200，文字重答返回 200，数据库最终有 7 条复习任务、1 条复习事件、1 条重答和 1 条 `ModelUsage`（`extraction`/`mock`/`mock-rule-v1`/`success`/702 输入、1102 输出/0.000000 估算费用）；API 容器没有 LLM/ASR 密钥环境变量。Windows headless Edge 打开 3000 首页并查看 `backend/runtime/d035-web.png`，确认导入场次、“API 正常，版本 0.1.0”、待复习 6、本周已掌握 1、1 次调用与 702/1102 token/0.000000 估算费用可见。
- 收尾与边界：本轮不改代码或测试；开始基线 **111 passed, 3 warnings in 26.25s**，文档同步前再次 **111 passed, 3 warnings in 27.13s**，`ruff check app tests alembic`、前端 ESLint 和 `next build`（Next.js 16.4.6，7 页）通过。`backend/runtime/dev.db` SHA256 前后均为 `D7846983…A7176BE8`（557,056 字节，mtime 2026-12-23T21:59:09+08:00）；容器日志无 Traceback/ERROR，`docker compose -p d035verify down -v --remove-orphans` 后容器、项目卷和网络已删除，8000/3000/5432 无监听，镜像保留。`npm ci` 日志提示现有锁文件有 2 个漏洞（1 low、1 critical），本轮未升级依赖或做漏洞处置；不把镜像构建通过等同于依赖审计通过。未读取私有样本、未调用真实 LLM/ASR、未 push；并发、长时间运行和迁移失败重试当时未验证，后续已由 D050 补验。

### 2026-12-24 课程两周 MVP 验收核对（D046）

- 验收结论：按第 7 节九条逐项核对，文字导入、问题组与追问链、问题卡编辑、语音反思、重答与用户自评、复习队列、模型调用与估算成本、Docker 启动、自动评估与演示视频均有可复现证据，**课程两周 MVP 功能验收通过（9/9）**。用户已明确以课程 MVP 验收标准为本轮完成条件，不把长期 P1/P2 或发布级增强当作 blocker。
- 证据索引：文字导入与全库备份路径见 D044/D035；问题组/追问见 D025、D029；问题卡编辑见 D015、D038、D042；语音反思见 D030、D033；重答与对比见 D021；复习见 D020、D034、D043；调用与成本见 D023、D027、D029、D031、D039；Docker 见 2026-12-24 D035 回填（`515cc3c`）；自动评估与视频见 D025、D045。逐条说明与发布边界见 `docs/02-decision-log.md` 的 D046。
- 发布边界：真实 AI/通用 AI 语义质量对照、真实物理麦克风质量、真实付费 ASR 调用与供应商账单对账、全部流程的交互式浏览器 E2E、并发/长时间运行、迁移失败重试和保留期等仍是发布加固项，不能把 D046 当作这些项已验证；它们不再阻塞课程两周 MVP 验收。D054 已按用户确认的 0.00022 元/秒单价估算分段 ASR 费用，不代表已完成真实付费调用或账单对账。

### 2026-12-23 PostgreSQL 时间戳兼容修复（D036）

- 问题与决策：D035 的临时 PostgreSQL 16.6 迁移成功后，`POST /api/v1/sessions/import` 在插入时返回 500（`can't subtract offset-naive and offset-aware datetimes`）。实际 19 个时间列为 `timestamp without time zone`，应用却写入带时区的 UTC。D036 将 `backend/app/models/session.py` 的 19 个时间列显式改为 `DateTime(timezone=True)`；新增迁移 `2f8937f32558` 在 PostgreSQL 以 `AT TIME ZONE 'UTC'` 解释旧值后转为 `timestamp with time zone`，降级时反向转回 UTC naive；SQLite 不保存时区，迁移在该方言跳过，API 字段不变。
- 已执行验证：后端全量 **94 passed, 3 warnings in 29.06s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误、`next build` 成功（Next.js 16.4.6，7 页）。迁移元数据断言确认恰好 19 个模型时间列携带时区。临时 PostgreSQL 16.6 从空库跑 13 个迁移到 `2f8937f32558 (head)` 后 19 列全部为 `timestamp with time zone`；使用 mock 导入返回 201 并生成 1 组 1 题和 usage，复习 200 且历史时间带 UTC 时区。降级到 `f7dc23021300`、插入 naive `2026-12-23 10:00:00`、再升级读出 `2026-12-23 18:00:00+08`，证明按 UTC 转换且不丢数据。
- 边界与 Git：未改动 `backend/runtime/dev.db`；没有 Docker 引擎，未构建镜像或启动容器；未调用真实 LLM/ASR，未读取私有样本，未 push。功能提交 `0f02ad8`。

### 2026-12-23 完整 JSON 导出补全（D037）

- 范围：D030 的反思和 D034 的只追加复习历史此前已入库，却未出现在单场或全库 JSON 中。本轮只扩展现有只读导出，不新增表、迁移、导入接口或前端；单场与全库的 `export_version` 从 1 升为 2，每道问题增加 `reflection`（对象或 `null`）和 `review_events`（数组）。
- 字段与实现：反思输出其文本、1–5 自评、原因、下一步、时间与 `audio_reference`；事件包含结果、自评、到期/间隔快照和 UTC 时间，按 `reviewed_at`、`id` 升序。`backend/app/services/session_export.py` 增加字段白名单序列化；`_session_full_export_load_options` 增补 `Question.reflection` 与 `Question.review_events` 的 `selectinload`，单场与全库共用。软删除问题项的反思与历史仍保留，音频本体、密钥和内部路径不输出。
- 验证：后端全量 **94 passed, 3 warnings in 20.32s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。扩充 `test_session_export_api.py` 与 `test_library_export_api.py`，断言版本 2、反思字段、4 条事件的排序与自评、已软删除问题的历史、其他题默认空值，以及全库与单场结果一致。未新增迁移、未改开发库、未调用真实 LLM/ASR、未读取私有样本；未重跑交互式浏览器 E2E。
- 边界与 Git：未实现导出导入恢复或音频导出。功能提交 `632a7d2`，未 push。

### 2026-12-23 问题卡考察方向与严重度纠错（D038）

- 范围：补齐 FR-04 的分类纠错。扩展现有 `PATCH /api/v1/question-groups/{group_id}`，仅新增可选的 `intent_codes` 与 `severity`，不新增表、迁移或路由；不改 `question_type`、追问层级、复习状态或原始转写。
- 校验与语义：考察方向必须非空、去重且均在现有 7 个允许值内；严重度为 1–5 整数。只有值真实改变时才写库、置 `is_user_edited=True` 并更新题目 `updated_at`；原值或请求无变化时不误标，也不提升问题组 `updated_at`。
- 前端：问题卡编辑态为每道题提供 7 个考察方向复选与 1–5 严重度选择，沿用差异提交；只读态显示严重度；数组按集合比较，仅排序变化不发送 PATCH。组级“优先级”不联动。
- 验证：后端全量 **96 passed, 3 warnings in 31.91s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。`test_question_groups_api.py` 共 9 项，新增考察方向/严重度编辑、非法/空值、跨组或已删除问题原子拒绝与 no-op 不标记断言。隔离 SQLite 副本上以 headless Edge/CDP 实际点击保存并整页刷新：考察方向改为 `evidence`、`ownership`、`theory`，严重度从 4 改为 5，API、页面和刷新结果一致并显示人工修改；原值保存不误标。未新增迁移，开发库未改动（仍为 `f7dc23021300`），未调用真实 LLM/ASR，未读取私有样本，未 push。功能提交 `e103352`。

### 2026-12-24 跨场次模型调用与估算费用总览（D039）

- 范围：补齐 FR-09 的跨场次成本视图。首页原有“最近场次模型调用”只显示最新活动场次；本轮新增只读 `GET /api/v1/model-usage/summary`，直接聚合 `ModelUsage`，不新增表、迁移、查询参数或写入接口。
- 口径：统计全部 `ModelUsage`，包含已软删除场次的调用和 `session_id` 为空的未建场次失败（与 D031 全库预算、D032 全局失败列表一致）。返回 `call_count`、`success_count`、`failed_count`、`session_count`、`input_tokens`、`output_tokens`、`estimated_cost`、`total_latency_ms`、`total_demo_budget`、`remaining_demo_budget`、`demo_budget_reached` 和 `by_task_type`；`session_count` 只计非空场次，`by_task_type` 按 `task_type` 升序给出每种任务类型的统计。费用按 6 位小数四舍五入，余额下限为 0，`demo_budget_reached` 使用 `estimated_cost >= total_demo_budget`。
- 前端与验证：`backend/app/api/routes/model_usage.py` 新增该路由，`backend/app/schemas/session.py` 增加 `ModelUsageTaskSummary` 与 `ModelUsageSummaryResponse`；新增 `frontend/src/components/model-usage-summary.tsx` 并挂到首页，展示总览卡、预算进度、按任务类型表格及软删除/无场次失败口径。后端全量 **99 passed, 3 warnings in 20.78s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。新增 `test_model_usage_summary_api.py` 3 项，覆盖空库、已软删除场次与无场次失败总计和预算达到。隔离 SQLite 副本用 mock 导入合成文字后，汇总返回 1 次成功调用、1 个场次、105/204 tokens、0.000000 估算费用和 20.000000 预算余额，`by_task_type` 含 `extraction`；headless Edge DOM 确认首页总览卡片、问题提取分组和口径文案可见。
- 边界与 Git：估算费用只求和已记录字段，不代表供应商账单，也不推断 ASR 单价；不做时间窗口、按场次明细或图表库，不返回错误全文、提示词、转写文字或密钥。未改 `backend/runtime/dev.db`，未调用真实 LLM/ASR，未读取私有样本，未 push。功能提交 `9d58b03`。

### 2026-12-24 整场已软删除复盘的人工永久擦除（D040）

- 范围：补齐“彻底删除”的最后一步。`POST /api/v1/sessions/{session_id}/purge` 只接受已经软删除的场次，请求体 `{ "confirm_title": "<当前场次标题完全一致>" }`；未知场次 404、活动场次 409、标题不一致 400、缺字段/空白/超 200 字符 422。不新增表、字段或迁移，不实现保留期自动清理或导入恢复。
- 数据语义：永久擦除整场及其原始发言、组织化转写、问题组、问题、回答、反思、复习任务、复习事件和重答；软删除的父级/子项也一并清理。为了保留 D031 全库预算与 D039 成本口径，关联的 `ModelUsage` 不物理删除，而是把 `session_id` 置空并清空失败错误文案；无场次失败记录和其他场次不受影响。
- 前端：首页“已删除的场次”增加“永久擦除”入口。只有展开二次确认、输入与原场次完全一致的标题后，确认按钮才可用；说明操作不可恢复、清理范围和费用记录脱钩，取消不发送请求，失败时保留列表并显示后端错误。
- 已执行验证：新增 `backend/tests/test_session_purge_api.py` 2 项，覆盖 400/404/409/422、全部子表清空、同场 `ModelUsage` 脱钩且费用保留、其他场次与无场次失败记录不受影响；后端全量 **101 passed, 3 warnings in 21.92s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。隔离 SQLite 副本上使用 headless Edge/CDP 实际点击：确认区展开、错误标题确认按钮禁用、原标题匹配后成功提交并整页刷新不再出现，GET/restore 均 404；E2E 副本从 2 场次变为 1 场次（1 场/40 组/40 题/39 答/140 转写/40 复习），开发库未改动。未调用真实 LLM/ASR、未读取私有样本、未 push。
- 边界与 Git：手动逐场擦除不等于保留期策略；仍不提供操作审计、批量清理、导出导入恢复或自动过期。开发库仍为 `f7dc23021300`（head 为 `2f8937f32558`，本轮无迁移）；未改开发库。功能提交 `ad7728d`。

### 2026-12-24 单场 JSON 备份导入为可编辑的新副本（D041）

- 范围：补齐导出后的继续编辑/复习入口。新增 `POST /api/v1/sessions/import-backup`，接收单场完整导出 JSON（`export_version=2`，顶层含 `session`），每次创建全新的可编辑场次副本；不覆盖原场次、不合并、不触发 LLM/ASR，不新增表、字段、迁移或依赖。
- 数据语义：逐层重建场次、转写、问题组、问题、回答、复习任务、复习事件、重答、反思和模型用量的全部 UUID，并重映射 `session_id`、`group_id`、`question_id`、`parent_question_id` 等引用。保留文本、人工编辑标记、原始时间戳、预算阈值、问题组/问题软删标记及复习/重答历史；`exported_at` 不入库。备份中的 `ModelUsage` 作为新副本的历史用量恢复，继续参与 D031 预算和 D039 汇总口径，但不记作新调用。
- 校验与前端：要求 `export_version=2`、父引用与所属场次一致、题组编号/转写序号/问题 ID 不重复、问题父链无悬空或成环；未知字段、旧版本/全库导出、已软删场次、非法引用均 422，事务内回滚。首页“数据备份”增加单文件 JSON 选择器，浏览器本地解析并提交，成功后显示“导入成功”和新场次链接并刷新首页；失败显示后端错误。不保存或上传原备份文件。
- 已执行验证：新增 `backend/tests/test_session_backup_import_api.py` 2 项，覆盖完整副本导入、原场次不变、未知字段、重复编号/ID、悬空/成环父链、软删场次等非法输入；后端全量 **103 passed, 3 warnings in 22.05s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。隔离 SQLite 副本导入前 2 场次、导入后 3 场次，副本再导出仍为 `export_version=2` 且 20 组结构一致；headless Edge/CDP 实际经文件选择提交，成功提示与新场次链接出现、刷新后仍在且表单重置。
- 边界与 Git：不做全库批量导入、覆盖式还原、旧版备份迁移、加密、撤销或对象存储音频恢复；软删场次不能被直接导入，且每份备份都生成新 ID、不复用旧主键。开发库仍为 `f7dc23021300`（head 为 `2f8937f32558`，本轮无迁移）；未调用真实 LLM/ASR、未读取私有样本、未 push。功能提交 `a1b80c7`。

### 2026-12-24 问题卡问题类型人工纠错（D042）

- 范围：补齐 FR-04 的分类纠错。扩展已有 `PATCH /api/v1/question-groups/{group_id}`，问题卡更新项增加可选的 `question_type`，只接受 `main`、`follow_up`、`clarification`；不新增表、字段、迁移或路由，不改变问题父链、`depth`、问题序号或原始转写。
- 语义：仅当问题类型真实改变时写库、更新该题 `updated_at` 并置 `is_user_edited=True`；原值保存和无变化不误标。未知类型、空白值、跨组或已删除问题沿用现有 422/404/原子回滚行为。`GET /api/v1/review-tasks` 的 `question_type` 筛选同步接受 `clarification`。
- 前端：问题卡编辑区提供“主问题 / 追问 / 澄清”下拉框，类型纳入差异 payload；只读态显示“类型：X”，原层级标签仍显示“主问题 / 追问”。复习队列的类型筛选与问题类型标签同步支持“澄清”；不改变题卡层级、复习状态或组级“优先级”。
- 验证：`test_question_groups_api.py` 新增问题类型编辑/筛选和 no-op 测试并扩充非法值，问题卡 API 共 10 项通过；后端全量 **104 passed, 3 warnings in 22.82s**，`ruff check app tests alembic`、前端 ESLint 和 `next build`（Next.js 16.4.6，7 页）通过。隔离 SQLite 副本用 headless Edge/CDP 实际把一组目标题从主问题改为澄清并保存，API 和整页刷新后均为澄清、人工修改标记为真且文本和 depth 未变；`/review` 的类型筛选出现“澄清”并只显示 1 条澄清任务卡。
- 边界与 Git：未实现缺口、掌握状态、备注、编辑历史、批量重分类或父子关系调整；无真实 LLM/ASR 调用，未读取私有样本，未改开发库、未 push。功能提交 `78018e2`。

### 2026-12-24 跨场次复习重点聚合（D043）

- 范围：补齐学习闭环中的“先练哪里”入口。新增只读 `GET /api/v1/review/focus`，`limit` 默认 5、范围 1–20，非法值 422；不新增表、字段、迁移、写入接口或依赖。聚合活跃 `ReviewTask` 关联的活动问题、问题组与场次，只读计算各意图方向在未掌握题、严重度、题数和覆盖场次上的分布。
- 口径与实现：每条活跃问题的 `intent_codes` 去重后分别计入；`pending` 与 `skipped` 合为未掌握、`completed` 为已掌握、严重度 4–5 为高严重度、场次数只计有未掌握题的活跃场次。只显示未掌握数大于 0 的方向，按未掌握数、高严重度数、场次数、题数、代码排序；未知代码以原代码作标签，不并成空标签。响应条目包含 `code`、`label`、`question_count`、`pending_count`、`skipped_count`、`completed_count`、`unmastered_count`、`high_severity_unmastered_count`、`session_count`。这是学习频次与严重度汇总，不是 AI 能力评分。
- 前端与验证：`/review` 页的“复习重点”卡显示方向、未掌握/高严重度/场次数、待复习/先跳过/总题数，支持手动刷新并在同一页标记复习状态后自动刷新；下方的跨场次高频主题与历史卡保持原口径。新增 `backend/tests/test_review_focus_api.py` 2 项，覆盖意图去重、聚合、排序/limit、完成/跳过重算与非法 limit；后端全量 **106 passed, 3 warnings in 23.43s**，`ruff check app tests alembic`、前端 ESLint、`next build`（Next.js 16.4.6，7 页）通过。隔离 SQLite 副本用 headless Edge/CDP 实际点击第一道待复习题的“标记已掌握”，“复习重点”从“个人贡献 79 个未掌握 · 55 个高严重度 · 2 个场次”更新为“78 个未掌握 · 54 个高严重度 · 2 个场次”，任务数 79→78 且整页刷新后保持；`limit=0/21` 返回 422。
- 边界与 Git：未新增迁移，未改开发库（仍为 `f7dc23021300`），未调用真实 LLM/ASR、未读取私有样本、未 push。不实现自适应间隔、跨场次因果分析或 AI 弱项诊断，也不修改复习任务状态机。功能提交 `2f3470c`。

### 2026-12-24 全库 JSON 备份导入为独立新副本（D044）

- 范围：把 D028/D037 的全库只读备份接回应用。新增 `POST /api/v1/export/import`（201），接收完整全库 JSON（`export_version=2`，顶层含 `exported_at`（可省略）、`includes_deleted_sessions`、`session_count`、`sessions[]`），一次为其中每个场次创建独立可编辑副本；不覆盖、不合并、不恢复软删状态，不触发 LLM/ASR，不新增表、字段、迁移或依赖。
- 数据语义：每条场次复用 `SessionBackupRecord`，逐层重建场次、转写、问题组、问题、回答、复习任务、复习事件、重答、反思和模型用量的全部 UUID，并重映射 `session_id`、`group_id`、`question_id`、`parent_question_id` 等引用。保留文本、人工编辑标记、原时间戳、预算阈值、问题组/问题子层软删标记、场次 `deleted_at`、全部复习/重答/反思历史和用量；`exported_at` 不入库，`ModelUsage` 作为副本历史用量继续参与 D031/D039 口径而不记作新调用。先完整校验并构造再一次性提交，任何异常回滚整批，不留部分场次。
- 校验与前端：共享 D041 的字段/引用校验，另要求 `sessions` 非空时的源场次 ID 唯一、计数与数组长度一致、`includes_deleted_sessions=false` 不得含已删除场次；未知字段、旧版本/单场格式、重复题组编号/转写序号/问题 ID/重答编号、悬空或成环父链、跨场次引用均 422 且无写入。空 `session_count=0, sessions=[]` 是有效的零导入（201）。首页“数据备份”新增“导入全库 JSON 备份”文件入口，浏览器本地解析后提交，成功显示“已导入 N 个新场次，其中 M 个保留为已删除场次。”并刷新首页全部数据区；失败显示错误，表单重置，不保存或上传原文件。
- 已执行验证：新增 `backend/tests/test_library_backup_import_api.py` 5 项，覆盖活跃+已删副本全量字段/新 UUID/原场不变、仅活动导出与子层软删保留、空清单、非法输入/跨场引用 422 无写入、写入异常整批回滚；后端全量 **111 passed, 3 warnings in 24.44s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。隔离 SQLite 副本以 `LLM_PROVIDER=mock` 启动 8000/3000，headless Edge/CDP 经文件选择导入 2 场（1 活跃、1 已删）：活跃 1→2、已删 1→2、总场次 2→4，题 79→158、转写 218→436、反思 1→2、复习事件 1→2、复习任务 79→158；成功提示、首页各数据区、删除区、新副本与整页刷新后一致，旧场导出不变，源/副本 UUID 全部不相交，表单重置。
- 边界与 Git：不做覆盖/合并式还原、导入历史、上传前大小上限、通用保留期、旧备份迁移或加密；未改开发库（仍为 `f7dc23021300`，head `2f8937f32558`，本轮无迁移），未调用真实 LLM/ASR、未读取私有样本、未 push。功能与测试提交 `66ba834`。

### 2026-12-24 课程两周 MVP 演示视频（D045）

- 范围：补齐课程 MVP 第 7 节的“演示视频”交付物。新增 `assets/demo/d045-mvp-demo.mp4`、封面 `assets/demo/d045-mvp-cover.png`、13 段旁白稿 `assets/demo/d045-demo-storyboard.json` 和素材口径 `assets/demo/README.md`；不新增 API、表、字段、迁移、应用依赖或真实 Provider 调用。
- 内容与来源：13 个分镜、11 个页面状态，依次呈现首页总览与模型费用、文字导入、场次与追问链、反思界面、重答与三维度用户自评、跨场次复习主题/重点、复习队列与历史、备份和软删边界。画面采集自隔离 SQLite 上的实际 Next.js 页面；重答、反思和复习状态已预置，是讲解式状态走查而非从空白开始的鼠标操作录播。样本为本轮新写的合成“校园二手交易平台答辩”，`LLM_PROVIDER=mock`，不读取私有材料、不保存反思音频、不调用真实 LLM/ASR、不产生费用、不改 `backend/runtime/dev.db`。
- 验证与产物：成片 17,856,225 字节、3:55.09，1920×1080/30fps、H.264 High/yuv420p、AAC LC 单声道 48kHz；ffmpeg 完整解码退出码 0，volumedetect 平均 -25.7 dB、峰值 -1.5 dB，抽取编码后 9.18s/48.05s/138.33s/225.58s 四帧核对标题/导入/对比/结语。11 张预渲染页面截图和 13 个分镜逐张查看；封面 173,610 字节。切片开始后端全量 **111 passed, 3 warnings in 34.96s**，`ruff check app tests alembic` 通过，本轮不改后端或测试；前端只修正首页“最近复盘”空态文案，ESLint 无错误输出、`next build` 成功（Next.js 16.4.6，7 个页面）。文档同步前最终复跑为 **111 passed, 3 warnings in 23.62s**，Ruff、ESLint、Next build 均再次通过。Pillow 13.0.0、imageio-ffmpeg 0.8.2（ffmpeg 9.0.2）和 Windows 中文语音仅用于本地制作，未加入应用依赖；旁白未做人工听审。
- 边界与 Git：素材明确为合成数据、Mock 和讲解式演示，不能充当真实交互录播、真实语音/语义质量验收或 Docker 容器验证。未改开发库，未读取私有样本，未 push。素材与首页文案小修提交 `eecbe2a`（5 files changed, 129 insertions(+), 1 deletion(-)）。

### 2026-12-23 复习历史（D034）

- 范围：补齐待复习队列“只保留最新状态”的缺口。新增只追加的 `ReviewEvent`，每次成功调用 `POST /api/v1/questions/{question_id}/review` 都写入一条事件；新增只读 `GET /api/v1/review/history?limit=20` 与 `/review` 页的“最近复习记录”卡片。`ReviewTask` 的状态机、到期时间和间隔算法不变，也不伪造旧历史。
- 数据与接口：`ReviewEvent` 保存 `question_id`（外键随问题级联删除）、`result`、仅 `completed` 提交的 `self_rating`、本次 `due_at`/`interval_days` 快照和 `reviewed_at`；不覆盖旧事件。历史默认 `limit=20`（1–50），按 `reviewed_at`/`id` 倒序，复用 question/group/session 摘要，并只显示活动场次、问题组和问题；未知或已删除问题的 404/422 请求不写事件。迁移 `f7dc23021300`（从 `d59b07b94084`）只建表，无回填。
- 前端：`/review` 页显示结果、复习时间、自评快照、题目、来源和到期时间；在当前页把任务标记为已掌握、先跳过或重新待复习后，历史自动刷新（无需整页刷新），也可手动刷新。
- 已执行验证：后端全量 `.\.venv\Scripts\python.exe -m pytest -q` 为 **89 passed, 3 warnings in 19.44s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。新增 2 项历史 API 测试与迁移升降级/数据保留断言；在隔离 SQLite 副本上用 headless Edge + CDP 实际点击“标记已掌握”，历史从空变为 1 条且同页标记仍在（未整页刷新），历史 API 同时返回 1 条且已完成任务 1 条。未调用真实 LLM/ASR。
- 数据与 Git：开发库先备份为忽略文件 `backend/runtime/dev.db.pre-f7dc23021300.bak`，再从 `d59b07b94084` 升级到 `f7dc23021300`；仍为 2 场次/60 组/79 题/78 答/218 转写/79 复习任务/0 重答/0 模型调用/0 反思/0 复习事件，`integrity_check=ok`、外键违例 0。功能提交 `1ba3876`（`feat: record review history`）；未 push。

### 2026-12-23 浏览器端语音反思录音（D033）

- 范围：补齐 FR-06 的浏览器内录制路径，并保留本地文件上传。复用现有 `POST /api/v1/questions/{question_id}/reflection/transcribe`；不新增后端模型、字段、迁移、API 或依赖。
- 前端：`frontend/src/components/reflection-panel.tsx` 使用 `getUserMedia` 和 `MediaRecorder`，只有用户点击“开始录音”才申请权限；显示录音/暂停/计时，支持暂停、继续、停止转写、重录和放弃；录音期间禁用保存、删除、上传和表单字段。组件卸载时停止录音器并释放麦克风轨道；权限拒绝、设备缺失、浏览器不支持或空录音显示中文提示，不调用 Provider。
- 边界：优先使用浏览器支持的 WebM/Opus，并按 `isTypeSupported` 回退 MP4/OGG；后端仍执行既有类型、10MB 大小和预算校验。录音只在浏览器内存和本次转写请求中使用，不写数据库、不保存音频引用、不提供回放，转写结果只填入可编辑反思文字。
- 已执行验证：后端全量 **86 passed, 3 warnings**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。隔离 SQLite 副本上以 headless Edge、CDP 点击、fake media device 验证：加载时未申请麦克风，点击“开始录音”后 `getUserMedia` 调用数为 1；计时从 00:00 到 00:01，暂停保持 00:01，继续到 00:02，重录清零且没有发送转写；停止后只发送 1 个 multipart POST，stub 返回文本后填入可编辑 textarea；权限拒绝显示“未获得麦克风权限”并回到“开始录音”；未捕获异常 0、console error 0。
- 数据与 Git：开发库未迁移或写入，Alembic 仍为 `d59b07b94084`；E2E 使用独立数据库副本和 stub，不调用真实 ASR、不产生费用。未在真实物理麦克风上评估录音质量；音频回放、异步转写任务和语音重答仍未实现。功能提交 `62aee1e`（`feat: add browser reflection recording`）；未 push。

### 2026-12-23 失败模型调用观测（D032）

- 范围：补齐 FR-09 的“显示处理耗时和失败调用”。进入 Provider 调用后的提取/转写异常写入 `ModelUsage(status="failed")`；未发起调用的缺密钥、空音频/超限/格式错误不记录。`ModelUsage.session_id` 改为可空，以保留尚未创建场次的导入失败。
- 接口与前端：新增 `GET /api/v1/model-usage/failures?limit=5`（limit 1–20），返回 `{total, failures}`，按创建时间/id 倒序；单场 usage 的 `calls` 也包含该场失败的 ASR。首页新增“最近模型调用失败”面板。失败记录 `input_tokens`/`output_tokens`/`estimated_cost` 为 0，只保存耗时和用户可读错误，不保存原始转写、提示词、音频或密钥；仍返回 502。
- 已执行验证：后端全量 **86 passed, 3 warnings in 16.41s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。新增失败观测 API 3 项，迁移测试新增升级/降级并验证降级清除无场次失败记录、恢复 NOT NULL。开发库先备份为忽略文件 `backend/runtime/dev.db.pre-d59b07b94084.bak`，再从 `b97021ef319e` 升级到 `d59b07b94084`；仍为 2 场次/60 组/79 题/78 答/218 转写/79 复习/0 重答/0 模型调用/0 反思，`integrity_check=ok`、外键违例 0，`model_usages.session_id` 可空。
- 边界与 Git：未做独立 HTTP 预览、交互式浏览器点击、真实账单对账或自动重试；未新增付费调用、未读取私有样本、未 push。功能提交 `059c7a5`（`feat: record failed model calls`）。

### 2026-12-23 模型调用前配额与估算成本硬上限（D031）

- 范围：把用户确认的 `MAX_MODEL_CALLS_PER_SESSION=5`、`MAX_MODEL_COST_PER_SESSION=1`、`TOTAL_DEMO_BUDGET=20` 真正接到调用链，而不是只展示观测阈值。不新增表或迁移。
- 调用前拦截：`POST /api/v1/sessions/import` 在问题提取 Provider 前检查全库估算费用；`POST /api/v1/questions/{question_id}/reflection/transcribe` 在 ASR 前检查本场调用次数、本场估算费用与全库估算费用。达到（`>=`）即返回 429、不调用上游；全库合计含已软删除场次的成功调用；不预付下一次调用。手动 `budget_limit` 仍只作 D027 的观测/展示阈值。
- 记录与接口：成功 ASR 以 `task_type=asr_transcription` 写入 `ModelUsage`，token 取上游 usage（缺失记 0），费用因未确认 ASR 单价暂记 0；单场调用次数同时覆盖问题提取与语音转写，当时失败调用未落库（后续 D032 补齐）。`GET /api/v1/sessions/{session_id}/usage` 新增 `model_call_limit`、`model_cost_limit`、`total_demo_budget`、`total_demo_estimated_cost`、`next_model_call_allowed`、`next_model_call_block_reason`；原 `budget_limit` / `budget_exceeded` 保留。前端场次详情显示下一次调用是否允许、本场与演示累计硬上限，并保留可编辑的观测阈值表单。
- 已执行验证：D031 完成时全量后端 **82 passed，3 warnings in 21.89s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。新增 `backend/tests/test_model_budget_api.py` 6 项并调整 ASR Provider 测试：默认上限暴露、达到次数 429 不调用 Provider、本场费用达到上限 429、全库含已删除场次费用阻断导入、成功 ASR usage 记录 tokens/零费用；D032 已将其中失败用例更新为记录失败 usage。
- 数据与边界：`backend/runtime/dev.db` 无迁移，Alembic `current`/`heads` 仍为 `b97021ef319e`；2 个场次、60 个问题组、79 个问题、78 个回答、218 条转写、79 条复习任务、0 条重答、0 条模型调用、0 条反思，`integrity_check=ok`、外键违例 0。未做独立 HTTP 预览或交互式浏览器点击；未读取私有样本、未新增付费调用、未 push。
- Git：功能提交 `446f3e6`（`feat: enforce model call and cost budgets`）；未 push。

### 2026-12-23 语音反思上传与百炼 ASR 转写（D030）

- 范围：在用户已确认北京地域百炼 `Qwen3-ASR-Flash` 与 `AUDIO_RETENTION=转写后删除` 后，补齐每道活动问题一条文字反思的读写/删除和本地音频上传转写。本轮不实现浏览器麦克风录音、暂停/重录、音频回放或语音重答。
- 数据与接口：新增 `Reflection` 与 Alembic 迁移 `b97021ef319e`（问题唯一外键、级联删除）；`GET/PUT/DELETE /api/v1/questions/{question_id}/reflection` 读写或删除一条反思，`POST .../reflection/transcribe` 接收 multipart `audio` 并返回转写文本、provider、模型与延迟。四个接口均对未知或已软删除的场次/问题组/问题返回 404；评分、文本长度、音频大小/类型和空文件有校验，转写失败返回 502，不暴露上游细节。
- 音频与隐私：转写时仅在请求内存中把音频转为 Base64 Data URI 发往百炼 OpenAI 兼容 `chat/completions`（`qwen3-asr-flash`），不写磁盘、不写入数据库或日志；`audio_reference` 恒为 `null`。默认上限 10MB、超时 90 秒，只有上传音频才触发真实调用。测试使用 stub，不访问真实服务。
- 前端：新增 `frontend/src/components/reflection-panel.tsx` 并嵌入活动问题卡；可选择本地音频并立即转写填入文本框，编辑转写、1–5 自评、关键原因和下一步，保存并二次确认删除。没有浏览器内录音或音频回放。
- 已执行验证：后端 `pytest -q` 为 **76 passed**（3 条既有警告），`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。新增 `test_asr_provider.py` 4 项和 `test_reflections_api.py` 4 项，迁移测试覆盖升级/回退/数据保留。
- 真实调用与数据：隔离 SQLite 副本经完整 HTTP 上传一份新写的约 10.9 秒合成 WAV，返回 200，`provider=bailian`、`model=qwen3-asr-flash`、`latency_ms=1032`，转写结果仅填入界面文本、GET 仍为 `null`，未自动保存。开发库从 `1d6e97460f73` 升级到 `b97021ef319e`，升级前后为 2 场次/60 组/79 题/78 答/218 转写/79 复习/0 重答/0 模型调用，`reflections` 表为空；迁移前备份 `backend/runtime/dev.db.pre-b97021ef319e.bak`（被忽略），`integrity_check=ok`、外键违例 0。
- 边界与 Git：未做浏览器上传点击 E2E、Docker/PostgreSQL 或真实录音质量评估；未读取私有样本、未把密钥写入文档或日志、未 push。功能提交 `00e6882`（`feat: add voice reflection and ASR transcription`）。

### 2026-12-23 真实 LLM 结构化提取与用量（D029）

- 范围：按用户确认的百炼与模型配置，为场次导入接入真实 LLM 问题提取；保留 `LLM_PROVIDER=mock` 作为默认和离线测试路径，只有显式设为 `bailian` 才读取 `DASHSCOPE_API_KEY` 并请求百炼 OpenAI 兼容 Chat Completions 接口。本片不接 ASR（后续 D030 单独接入百炼 ASR），不改数据库模型或迁移，不做失败调用落库、自动重试或硬预算拦截。（失败调用记录已由 D032 后续补齐；自动重试仍未实现。）
- Provider 与校验：`backend/app/providers/bailian.py` 请求 `deepseek-v4.1-flash-1214` 的 JSON 对象输出；严格校验问题组、问题、角色/意图码白名单、严重度、来源评审发言及紧邻的回答。系统提示把转写当作待分析数据而不是指令，并禁止补写未出现的信息。模型输出或网络/HTTP 失败统一返回 502，不把半成品或失败场次写入数据库。
- 用量与配置：成功导入记录实际 `prompt_tokens`/`completion_tokens`、provider、模型、延迟和按本地配置单价折算的估算费用；本轮新增 `LLM_PROVIDER`、`LLM_MODEL`、`LLM_BASE_URL`、`DASHSCOPE_API_KEY`、`LLM_TIMEOUT_SECONDS`、`LLM_MAX_OUTPUT_TOKENS`、`LLM_INPUT_PRICE_PER_MILLION`、`LLM_OUTPUT_PRICE_PER_MILLION`。用户给出的 `MAX_MODEL_CALLS_PER_SESSION=5`、`MAX_MODEL_COST_PER_SESSION=1`、`TOTAL_DEMO_BUDGET=20` 仍需后续硬预算切片；D030 已接入 `ASR_MODEL=qwen3-asr-flash` 并落实转写后删除音频。
- 已执行验证：全量后端 **68 passed**（2 条既有警告），`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。新增 `backend/tests/test_bailian_provider.py` 7 项，覆盖请求体、用量映射、缺密钥、改写文本、超时、HTTP 失败、真实 provider 用量落库和上游失败 502 不落库。
- 真实调用：对一段新写的 5 轮去标识化发言直调 Provider，返回 1 组 2 题（主问题 + 追问），输入/输出 token 为 668/206，估算费用 0.002984，延迟 1434ms；隔离 SQLite 副本通过 `POST /api/v1/sessions/import` 的完整 HTTP 路径成功，导入 201、usage 200、成功调用 1、输入/输出 668/206、费用 0.002984，provider/model 为 `bailian` / `deepseek-v4.1-flash-1214`。临时库已删除。加上开发前的两次最小探针，本轮验证共 5 次成功调用，按配置单价估算约 0.009472 元（不是供应商账单）。
- 数据与边界：`backend/runtime/dev.db` 未迁移，仍为 Alembic `1d6e97460f73`，2 个场次、60 个问题组、79 个问题、78 个回答、218 条转写、79 条复习任务、0 条重答、0 条 `model_usages`、已删除场次 0，`integrity_check=ok`、外键违例 0。真实调用未写入开发库；未读取私有样本，未把密钥、输入正文、提示词或原始输出写入文档、日志或提交。没有完成真实答辩语义质量评估、失败调用与硬预算控制、Docker 或交互式浏览器 E2E。
- Git：功能提交 `d3e54f2`（`feat: add real LLM extraction provider`）；未 push。

### 2026-12-23 全库 JSON 备份导出（D028）

- 范围：补齐数据删除与导出中的跨场次部分。新增只读 `GET /api/v1/export`，把全部复盘场次打包为带版本号的 JSON；复用 D024 单场快照的字段白名单，不新增模型、迁移或依赖。不做导入恢复、永久擦除、保留期或加密。
- 接口与口径：`include_deleted` 默认 `true`，默认包含已软删除场次；传 `false` 只打包活动场次。每个被纳入的场次仍包含其已软删除的子项。顶层为 `export_version`、`exported_at`、`includes_deleted_sessions`、`session_count`、`sessions`；`sessions` 按 `created_at`、`id` 倒序，每项为 `session`、`transcript_turns`、`question_groups`、`model_usages`。
- 响应与前端：200 返回 `application/json; charset=utf-8` 和带 UTC 时间戳的 `interview-reflection-export-*.json` 附件。首页“数据备份”区提供“导出全库 JSON 备份”和“仅活动场次”入口，说明备份包含原始发言和已软删除内容，仅用于本地存档。顺带把首页文案中的“语音反思”改成已实现的“文字重答和复习巩固”。
- 已执行验证：全量后端 **61 passed**（2 条既有警告），`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。新增 `backend/tests/test_library_export_api.py` 4 项，覆盖空库、默认含已删除场次且与单场 JSON 字段一致、活动场次仍保留已删除子项、非法 `include_deleted` 422。
- 数据与 HTTP：`backend/runtime/dev.db` 未迁移，Alembic head 仍为 `1d6e97460f73`；2 个场次、60 个问题组、79 个问题、78 个回答、218 条转写、79 条复习任务、0 条重答、0 条 Mock 调用、已删除场次 0，`integrity_check=ok`、外键违例 0。8000/3000 临时预览中健康检查、首页、`/api/v1/export` 与 `/api/v1/export?include_deleted=false` 均返回 200：两次导出各 2 个场次、60 个问题组、218 条转写，JSON 448,283 字节；首页 HTML 含两个导出链接和隐私说明。未做交互式浏览器点击下载 E2E，Docker/PostgreSQL 仍未验证。
- 未读取私有样本、未调用真实付费服务、未 push 或创建 PR/Release。
- Git：功能提交 `8e9887d`（`feat: add full library JSON backup export`）；文档同步后分支仍领先 `origin/feat/project-scaffold`，未推送，具体数量以 `git status` 为准。

### 2026-12-23 单场估算预算上限与超额标记（D027）

- 范围：补齐 FR-09 的“用户可设置单场调用上限”的预算观测阈值；只比较已记录调用的估算费用，不接真实供应商，不做调用前硬性拦截或自动停止。
- 数据与接口：`DefenseSession.budget_limit` 为可空 `numeric(12,6)`；Alembic 迁移 `1d6e97460f73` 从 `a7c4e2f8b6d1` 升级。新增 `PUT /api/v1/sessions/{session_id}/usage/budget`，可设置或清除预算；非法金额返回 422，未知或已软删除场次返回 404，恢复场次后设置保留。`GET .../usage` 在未设置时返回 `budget_exceeded=null`，已设置时仅当估算费用合计严格大于上限才为 `true`。
- 前端：场次详情页的模型调用区新增预算设置/清除表单，显示当前上限与超额状态，并明确这是估算阈值，不是供应商账单或硬性拦截。模型调用仍只有 Mock 规则提取，估算费用为 0。
- 已执行验证：全量后端 **57 passed**（2 条既有警告），`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。`backend/tests/test_model_usage_api.py` 的 2 项新增测试覆盖设置/清除、严格大于才超额、软删除 404 与恢复保留、非法金额 422；迁移测试覆盖升级、回滚与旧数据保留。
- 数据与 HTTP：`backend/runtime/dev.db` 从 `a7c4e2f8b6d1` 升级到 `1d6e97460f73`，迁移前保留忽略的本地备份 `backend/runtime/dev.db.pre-1d6e97460f73.bak`；升级前后仍为 2 个场次、60 个问题组、79 个问题、78 个回答、218 条转写、79 条复习任务、0 条重答、0 条 Mock 调用，所有场次 `budget_limit` 为 `null`，`integrity_check=ok` 且外键违例 0。隔离副本在 8013 端口走通：设置 `0.010000` 后 `budget_exceeded=false`，负数返回 422，清除后两项为 `null`，CORS 预检允许 `http://localhost:3000`。
- 预览与边界：8000/3000 临时预览的 headless Edge DOM 确认预算表单、保存/清除入口、“未超出”状态与 `0.010000` 可见；未做人工点击 E2E，Docker/PostgreSQL 仍未验证。真实供应商计费仍未实现；调用前硬拦截与跨场次调用/费用总览已分别由 D031、D039 补齐。
- 未读取私有样本、未调用真实付费服务、未 push 或创建 PR/Release。
- Git：功能提交 `122e755`（`feat: add per-session estimated budget limit`）；文档同步后分支仍在本地领先 `origin/feat/project-scaffold`，未推送，具体数量以 `git status` 为准。

### 2026-12-23 跨场次高频主题汇总（D026）

- 范围：补齐 FR-08 中“至少一个跨场次高频主题”的只读展示，复用已有 `Question.intent_codes`；不新增模型、迁移、依赖或真实 LLM。
- 接口与口径：`GET /api/v1/review/topics` 默认 `min_sessions=2`、`limit=6`（两者均 1–20，非法值 422）。只统计活动场次、活动问题组和活动问题；每个问题对同一代码至多计一次；返回 `{code, label, question_count, session_count}`，按问题数、场次数、代码升序排序。已知代码使用问题卡标签，未知代码原样返回。
- 前端：`/review` 页新增“跨场次高频主题”区，展示问题数、场次数和口径说明；有加载、空数据、错误与手动重试状态。它只是跨场次标签频次，不是掌握度、复习事件、时间趋势或弱项诊断。
- 已执行验证：新增 `backend/app/services/review_topics.py`、响应 schema、只读路由与 2 项后端测试（去重/排序/标签回退，以及软删除过滤）；全量后端 **55 passed**（2 条既有警告），`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。对 `backend/runtime/dev.db` 的只读查询得到默认六项及计数，8000/3000 预览中健康检查、主题接口和 `/review` 返回 200；headless Edge DOM 确认显示六个主题及“79 个问题”“2 个场次”，`min_sessions=0` 返回 422。未做人工点击 E2E，Docker/PostgreSQL 仍未验证。
- 数据与边界：无模型或迁移变更，Alembic head 仍为 `a7c4e2f8b6d1`；开发库仍为 2 个场次、60 个问题组、79 个问题、78 个回答、218 条转写、79 条复习任务（全部 pending）、0 条重答、0 条 Mock 调用，`integrity_check=ok`，外键违例 0。未读取私有样本、未调用真实付费服务、未 push 或创建 PR/Release。
- Git：功能提交 `7352f1c`（`feat: aggregate review topics across sessions`）；文档同步后分支仍在本地领先 `origin/feat/project-scaffold`（未推送），具体数量以 `git status` 为准。

### 2026-12-23 提取规则离线评估基线（D025）

- 范围：为现有 Mock 规则提取建立离线、可复现的回归基线。三份评估文字均为新写的合成、去标识化答辩片段，包含结构化问答及无组编号发言两种输入；不读取 `assets/references/private/`，不调用真实 LLM/ASR。
- 固定评估集与入口：`backend/evaluation/extraction_cases.json` 含 3 个样本、10 个期望问题（其中 4 个追问）；从 `backend/` 运行 `.\.venv\Scripts\python.exe -m app.evaluation`，评估从原始文字调用现有 `parse_transcript` 和 `MockQuestionExtractor`，不绕过解析链路；`--write-baseline` 写入 `backend/evaluation/extraction_baseline.json`。
- 指标：问题召回率、精确率、F1、问题组编号命中率、追问链命中率、回答关联准确率、意图集合一致率和严重度一致率；同时列出缺失的期望问题与意外提取问题。分母为零时指标写 `null`，不把未测项伪装成 0 或 1。
- 已验证结果：3/3 个样本通过，10/10 个问题匹配，4/4 条追问链命中，八项比率指标均为 1.0；基线 JSON 不含时间戳、随机数或绝对路径。首跑发现 `数据库` 被证据规则误判为 `evidence`，已把规则收窄为 `数据(?!库)` 并新增回归测试，随后重新生成基线。
- 自动测试：`backend/tests/test_extraction_eval.py` 共 5 项（基线一致、召回/精确率下降、意外问题、非法父题、CLI），另在 `backend/tests/test_mock_extractor.py` 新增 1 项“数据库不是证据”。全量后端 **53 passed**（2 条既有警告），`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。没有新增模型、迁移或 API；Alembic head 仍为 `a7c4e2f8b6d1`，开发库计数与完整性不变。
- 未验证与边界：这是 Mock 提取规则在固定合成样本上的回归基线，不是对真实答辩、真实 LLM、语义质量或“复制给通用 AI”的对照评估；未实现人工标注平台、Web 仪表盘或 CI；演示视频由 D045 补齐。未读取私有样本、未调用真实付费服务、未 push 或创建 PR/Release。
- Git：功能提交 `4804308`（`feat: add offline extraction evaluation baseline`）；文档同步后分支仍未推送，以 `git status` 为准。

### 2026-12-23 单场完整 JSON 数据导出（D024）

- 范围：扩展现有场次导出，增加 `format=json`，导出同一场次完整、机器可读的数据快照；不新增模型、迁移或依赖，不改默认 Markdown 的“只含活动问题卡”语义。不做跨场次/全库导出、导入恢复或永久擦除。
- API：`GET /api/v1/sessions/{session_id}/export?format=json` 只允许活动场次，未知或已软删除场次 404；200 返回 `application/json; charset=utf-8` 和 `session-<场次 UUID>.json` 附件，接口只读。
- 导出内容：顶层为 `export_version`（D024 时为 1；D037 起为 2）、`exported_at`、`includes_deleted`（true）、`session`、`transcript_turns`、`question_groups`、`model_usages`。包含 `raw_text`、组织化转写、问题组/问题（含软删除项的 `deleted_at`）、回答、人工修订标记、父链、复习任务、重答与三维度自评、Mock 调用统计；D037 起每道题还带 `reflection` 与 `review_events`。仅按显式字段白名单序列化，不含密钥或本机路径。
- 前端：场次详情页保留“导出 Markdown”，新增“导出 JSON 备份”链接，并说明两者范围差异及 JSON 不应公开分享。
- 已执行验证：后端 `pytest -q` 为 **47 passed**（2 条既有警告），`ruff check app tests` 通过；前端 `eslint .` 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。`test_session_export_api.py` 共 5 项，覆盖完整字段、原始文本/转写逐字保留、软删除内容、学习记录、调用统计、活动/已删除场次、非法格式和 Markdown 回归。
- 真实 HTTP 冒烟：对 `backend/runtime/dev.db` 启动只读的 8014 端口后端，活动场次 JSON 导出返回 200、正确媒体类型和下载头、194333 字节；解析确认版本 1、`includes_deleted=true`、20 个问题组、78 条转写、0 条 Mock 调用且场次 ID 匹配。未打印或保存响应正文，服务已停止。
- 未验证项：真实浏览器点击 JSON 下载、超长单场、并发、PostgreSQL/Docker 未验证。未读取私有参考样本、未调用真实付费模型、未 push 或创建 PR/Release。
- 本轮边界：没有跨场次/全库打包、导出导入恢复、永久擦除、保留期、音频媒体导出或真实 LLM/ASR；JSON 含原始文本与已删除记录，是本地备份载体，不是公开分享格式。
- Git：功能提交 `16ca300`（`feat: add complete session JSON export`）；文档同步后分支仍在本地领先 `origin/feat/project-scaffold`（未推送），具体数量以 `git status` 为准。

### 2026-12-23 Mock 模型调用统计与单场成本摘要（D023）

- 范围：补齐 FR-09 的可观测性第一步：每次成功导入记录一次 Mock 规则提取，提供单场 usage 汇总并在场次详情与首页展示；当轮不做真实 LLM、供应商 tokenizer/计价、预算设置、跨场次总览或自动评估（跨场次总览后由 D039 补齐）。
- 数据模型：新增 `ModelUsage`（`session_id` 随场次级联，记录 `task_type`、`provider`、`model_name`、输入/输出 token、`estimated_cost numeric(12,6)`、`latency_ms`、`status`、可空 `error_message`、`created_at`），带 `(session_id, created_at)` 与 `(task_type, status)` 索引；Alembic 迁移 `a7c4e2f8b6d1` 从 `f5a1c3e7d9b2` 升级。
- 写入规则：每次成功导入只写一条 `extraction` 记录，`provider="mock"`、`model_name="mock-rule-v1"`、`status="success"`、`estimated_cost=0.000000`。输入 token 按送入提取器的带角色文本、输出按返回草稿 JSON 估算：非 ASCII 字符约 1 token/字，ASCII 约 4 字符/token；这是确定的启发式，不是供应商 tokenizer 的精确计数。`latency_ms` 只测 Mock 提取函数，不含解析或写库。不保存提示词、输入正文、模型原始输出或密钥；解析失败或无问题时不创建场次、不写记录；不回填历史场次。
- API：`GET /api/v1/sessions/{session_id}/usage` 对未知或已软删除场次返回 404，返回 `session_id`、调用/成功/失败次数、输入/输出 token、估算费用、总延迟、`budget_limit=null`、`budget_exceeded=null` 及按时间倒序的调用记录；不提供写入或预算接口。其他子资源接口同样不能绕过一个已删除的场次。
- 前端：场次详情新增“模型调用与估算”区，含空状态、错误状态以及调用时间、任务/模型、tokens、耗时、费用、状态；首页第三张指标卡改为“最近场次模型调用”，读取最新活动场次的真实汇总，并说明 Mock、启发式估算与零费用边界。
- 开发库：`backend/runtime/dev.db` 已从 `f5a1c3e7d9b2` 升级到 `a7c4e2f8b6d1`，迁移前备份为忽略文件 `backend/runtime/dev.db.pre-a7c4e2f8b6d1.bak`。升级前后仍为 2 个场次、60 个问题组、79 个问题、78 个回答、218 条转写、79 条复习任务，0 条重答，新增 `model_usages` 当前 0 条；`integrity_check=ok`，外键检查 0 项。
- 已执行验证：后端 `pytest -q` 为 **45 passed**（2 条既有警告），`ruff check app tests alembic` 通过；前端 `eslint .` 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。隔离库在 8013 端口走通：导入后 usage 为 1 次调用、65 输入/100 输出 token、0.000000 费用，删除场次后 usage 404，恢复后 usage 200 且调用 id 不变，导出仍返回 200。
- 预览与浏览器渲染：隔离库上启动 8000/3000 预览；headless Edge 抓取场次详情 DOM，确认“模型调用与估算”“mock-rule-v1”“估算费用”“调用次数”，首页确认“最近场次模型调用 1”“输入 65 / 输出 100 token”“估算费用 0.000000”。随后停止预览并清理临时数据库、脚本和浏览器 profile。
- 未验证项：真实人工点击/键盘交互的浏览器 E2E 仍未完成（自动浏览器只做了渲染断言）；真实 LLM 供应商、tokenizer、计费/预算、失败重试与幂等和 PostgreSQL/Docker 仍未实现或验证（跨场次总览后由 D039 补齐）。未读取私有参考样本、未调用真实付费模型、未 push。
- Git：功能提交 `18f8b3d`（`feat: record mock model usage and session costs`）；文档同步后分支仍在本地领先 `origin/feat/project-scaffold`（未推送）。

### 2026-12-23 整场复盘软删除与恢复（D022）

- 范围：补齐删除闭环的场次级入口。可以从最近复盘隐藏并恢复一整场，不删除问题、回答、原始转写、重答或复习状态；不做永久擦除、保留期、批量恢复或全量导出。
- 数据模型：`DefenseSession` 增加可空 `deleted_at`；Alembic 迁移 `f5a1c3e7d9b2` 从 `e4b8c1d5f2a6` 升级。删除与恢复只改场次自身的 `deleted_at` 与 `updated_at`，不批量改写子项；此前单独软删除的问题组/问题在恢复整场后仍保持删除，不会自动复活。
- API：新增 `DELETE /api/v1/sessions/{session_id}` 与 `POST /api/v1/sessions/{session_id}/restore`，均幂等并返回场次响应。`GET /api/v1/sessions` 默认只列活动场次，`include_deleted=true` 返回活动与已删除场次及 `deleted_at`；已删除场次的详情、Markdown 导出、问题组读取/编辑/删除/恢复、复习任务读取/更新和重答工作区/创建/对比统一按不存在处理（404），不能借子资源接口绕过。
- 前端：首页新增“已删除的场次”区，只在有已删除场次时显示，可恢复整场；场次详情页有“删除本场”按钮和二次确认，成功后返回首页。删除是软删除，页面明确说明可在首页恢复，不是永久擦除。
- 开发库：`backend/runtime/dev.db` 已从 `e4b8c1d5f2a6` 升级到 `f5a1c3e7d9b2`，迁移前保留忽略的本地备份 `backend/runtime/dev.db.pre-f5a1c3e7d9b2.bak`。升级前后仍为 2 个场次、60 个问题组、79 个问题、78 个回答、218 条转写、79 条复习任务（全部 `pending`），新增 `retry_answers` 表仍为 0 条；当前已删除场次 0，`integrity_check=ok`，外键检查 0 项。
- 已执行验证：后端 `pytest -q` 为 **42 passed**（2 条既有警告），`ruff check app tests` 通过；前端 `eslint .` 通过，`next build` 成功（Next.js 16.4.6，7 个页面）。隔离库上的真实 HTTP 验收走通：删除 200 → 重复删除 200 且时间不变 → 默认列表 2→1、`include_deleted=true` 为 2 → 详情/导出/子资源 404、目标场次的 39 条复习任务从列表消失 → 恢复 200 后问题组内容与删除前一致、默认列表回到 2。
- 预览与清理：真实 8000 后端和 3000 前端启动后，健康检查、场次列表、首页和场次详情页均返回 200；检查后两个预览进程已停止，临时数据库已删除。
- 未验证项：真实浏览器点击删除/恢复未执行（此前桌面 CUA 授权超时，本轮未重试），前端证据为 lint、build、类型检查和 HTTP 200，不等同于浏览器 E2E；Docker、PostgreSQL 仍未验证。
- 本轮边界：没有整场永久擦除、保留期、全量/JSON/原始转写导出、批量恢复子项、编辑历史、真实 LLM/ASR 或自动语义对比；未读取私有参考样本、未调用真实付费模型、未 push 或创建 PR/Release。
- Git：功能提交 `1aeadf1`（`feat: add session soft delete and restore`）；文档同步后分支仍在本地领先 `origin/feat/project-scaffold`（未推送），具体数量以 `git status` 为准。

### 2026-12-23 文字重答与用户自评对比（D021）

- 范围：实现 FR-07 的最小可用闭环：同一问题可追加独立文字重答，用户对照原回答或上一次重答填写结论、证据、边界三维度的自评，可标记哪些变化更有帮助，并回到复习入口更新掌握状态。不调用真实 LLM/ASR，也不生成自动“AI 评分”。
- 数据模型：新增 `RetryAnswer`（随问题级联删除，同一问题 `attempt_no` 唯一，`answer_text` 必填，`summary`、`audio_reference`、`comparison` 可空，含 `created_at`/`updated_at`）；Alembic 迁移 `e4b8c1d5f2a6` 从 `d2a7e5b91c44` 升级。`audio_reference` 仅作后续语音能力预留。
- API：`GET /api/v1/questions/{question_id}/retries` 返回活动问题的工作区（问题/问题组/场次摘要、原回答文本、按 `attempt_no` 升序的重答）；`POST .../retries` 保存下一条文字重答并返回 201；`PATCH .../retries/{retry_id}/comparison` 保存三个维度（`assessment=better|same|worse`、`note`、`helpful`），`helpful=true` 时 `note` 必填。问题或所属组已软删除时 404；无效或缺失输入 422。原 `Answer` 不改写。
- 前端：新增 `/review/[questionId]` 重答工作区，保留原回答并可逐次切换重答；先“保存重答”，再填写“结论 / 证据 / 边界与取舍”三维度并勾选“比基准更有帮助”；明确提示这是用户自评，不是自动 AI 评分，并提供返回 `/review` 更新掌握状态的入口；`/review` 的每个任务卡有“重答并对比”链接。
- 开发库：`backend/runtime/dev.db` 已从 `d2a7e5b91c44` 升级到 `e4b8c1d5f2a6`，仍为 2 个场次、60 个问题组、79 个问题、78 个回答、218 条原始发言；79 条复习任务保留，新增 `retry_answers` 表且当前 0 条重答；`integrity_check=ok`，外键检查 0 项。迁移前本地备份为忽略文件 `backend/runtime/dev.db.pre-e4b8c1d5f2a6.bak`。
- 已执行验证：后端 `pytest -q` 为 **40 passed**（2 条既有警告），`ruff check app tests` 通过；前端 `eslint .` 通过，`next build` 成功（Next.js 16.4.6，7 个页面，含动态路由 `/review/[questionId]`）。用隔离库在 8001 端口走通“读取空工作区 → 保存第 1 次文字重答 → PATCH 三维度对比 → 保存第 2 次重答 → 再读有 2 条且对比已持久化”，缺失维度返回 422，CORS 200；临时库与进程已清理。
- 预览检查：真实 8000 后端和 3000 前端启动后，`GET /api/v1/health`、`/review`、一个待复习问题的 `/retries` 和 `/review/{question_id}` 均返回 200。检查后两个预览进程已停止。
- 未验证项：真实浏览器点击重答和对比未执行（本轮 CUA `getApp('MSEdge')` 仍超时）；前端证据为 lint、build、类型检查和 HTTP 200，不等同于浏览器 E2E。Docker、PostgreSQL 仍未验证。
- 本轮边界：未实现自动语义对比/评分、语音重答、重答删除、历史对比编辑、多次评估轨迹、复习历史或自适应间隔；未读取私有参考样本、未调用真实付费模型、未 push 或创建 PR/Release。
- Git：功能提交 `cf986fa`（`feat: add retry answers and self comparison`）；文档同步提交 `ba84ac8`，当前分支领先 `origin/feat/project-scaffold` 13 个提交，尚未推送。

### 2026-12-23 待复习队列最小闭环（D020）

- 范围：用持久化复习任务打通“导入/迁移入队 → 筛选 → 标记掌握/跳过/重新待复习”的最小闭环；不做重答、复习历史、跨场次重复主题、间隔递增调度，也不接真实 LLM/ASR。
- 数据模型：新增 `ReviewTask`（`question_id` 唯一并级联，`status` 为 `pending`、`completed` 或 `skipped`，字段含 `due_at`、`last_reviewed_at`、`last_self_rating`、`interval_days`、`created_at`、`updated_at`）；Alembic 迁移 `d2a7e5b91c44` 从 `c9f4b7a2d6e1` 升级，为既有问题回填复习任务。迁移前备份为忽略文件 `backend/runtime/dev.db.pre-d2a7e5b91c44.bak`。
- API：`GET /api/v1/review-tasks` 仅返回活动问题组、活动问题下的任务，支持 `status`、`question_type`、`min_severity` 组合筛选，按严重度降序后按到期、创建时间和任务 id 升序，响应直接带 `question`、`group`、`session` 摘要；`POST /api/v1/questions/{question_id}/review` 以 `result`（`pending`、`completed`、`skipped`）更新任务，`self_rating` 仅允许随 `completed` 提交 1–5 分。`completed` 写上次复习时间并把到期设为一天后；`skipped` 写上次复习时间、到期设为一天后并清空上次自评；`pending` 把到期设回当前时刻，保留上次复习时间与自评。未知或已删除问题 404，活动问题无任务时按需补建；`interval_days` 固定为 1。
- 查询与前端：软删除的问题组或问题只从队列隐藏，恢复后原任务与状态保留。`/review` 页可按状态和问题类型筛选、随机抽一道 `pending` 题，选择 1–5 自评后标记已掌握、先跳过或重新待复习；首页“待复习问题”“本周已掌握”改为真实任务数量，“本次模型调用”仍为占位。当轮页面明确说明重答与前后对比尚未接入（由 D021 随后补齐）。
- 开发库：`backend/runtime/dev.db` 已升级到 `d2a7e5b91c44`；升级前后仍为 2 个场次、60 个问题组、79 个问题、78 个回答、218 条原始发言，新增 79 条复习任务（全部 `pending`），`integrity_check=ok`，外键检查 0 项。
- 已执行验证：后端 `pytest -q` 为 **37 passed**（2 条既有警告），`ruff check app tests` 通过；前端 `eslint .` 通过，`next build` 成功（Next.js 16.4.6，6 个静态页）。对 `dev.db` 的隔离副本在 8012 端口完成真实 HTTP 验收：79 条任务与来源摘要、严重度排序、完成→待复习保留自评与时间→跳过清空自评、筛选、非法输入 422、未知问题 404、CORS 预检 200；原 `dev.db` 仍为 79 条 `pending`。真实 8000/3000 预览中健康检查、任务列表、首页和 `/review` 均返回 200，检查后已停止进程。
- 未验证项：真实浏览器点击筛选、抽题和状态更新未执行；本轮没有调用桌面 CUA，前端证据是 lint、build、类型检查与 HTTP 200，不等同于浏览器 E2E。Docker、PostgreSQL 仍未验证。
- 本轮边界：没有实现重答、`RetryAnswer`、跨场次重复主题、复习历史、间隔递增调度、通知、真实 LLM/ASR 或付费调用。
- Git：功能提交 `8035471`（`feat: add persisted review queue workflow`）；文档同步提交使 `feat/project-scaffold` 领先 `origin/feat/project-scaffold` 10 个提交；尚未推送。

### 2026-12-23 场次 Markdown 导出（D019）

- 范围：在“数据删除与导出”P0 中先交付当前活动问题卡的 Markdown 导出；不新增模型或迁移，不做整场删除、永久擦除、JSON 或原始转写导出。
- API：`GET /api/v1/sessions/{session_id}/export?format=markdown`，`format` 默认 `markdown`，其他值 422；未知场次 404。200 返回 `text/markdown; charset=utf-8` 和 `Content-Disposition: attachment; filename="session-<场次 UUID>.md"`；没有活动问题组时仍返回 200 和说明文字。接口只读，不修改场次、更新时间或数据库。
- 导出内容：只包含当前活动的问题组与问题，包含标题、活动计数、人工修订标记、题目层级、问题文本和回答文本（空回答有占位说明）；不包含已删除组/题、原始转写/`raw_text`、内部标识（下载文件名中的场次 UUID 除外）或密钥。已删除内容要从复习报告消失，需先删除；但本接口不是全量备份或隐私意义上的彻底删除。
- 前端：场次详情页标题右侧提供“导出 Markdown”下载链接，正文说明导出范围。
- 已执行验证：后端 `pytest -q --disable-warnings` 为 **32 passed**（2 条既有警告），`ruff check app tests alembic` 通过；前端 `eslint .` 通过，`next build` 成功（Next.js 16.4.6，6 个静态页）。对当前 `backend/runtime/dev.db` 启动 8011 端口的真实 HTTP 冒烟得到 200、正确媒体类型与下载头、允许 `http://localhost:3000` 的 CORS 头，`format=json` 返回 422，请求前后开发库 SHA-256 一致；未打印或保存导出正文。
- 未验证项：真实浏览器点击下载未执行（本轮未调用桌面 CUA），前端证据为 lint、build 与 HTTP/API 验收；Docker、PostgreSQL 仍未验证。
- 本轮边界：没有实现整场删除、彻底擦除、全量/JSON/原始转写导出、保留期策略、真实 LLM、ASR 或付费调用。
- Git：功能提交 `db08e0a`（`feat: add session markdown export`）；随后文档同步提交使 `feat/project-scaffold` 领先 `origin/feat/project-scaffold` 8 个提交；尚未推送。

### 2026-12-23 单题软删除与恢复（D018）

- 范围：在 D017 整组删除/恢复之后，补齐问题级软删除和恢复。删除从没有活动追问的叶子开始，恢复先恢复父题；允许活动问题组的问题列表为空，不自动删除问题组；不做级联删除、永久擦除或版本历史。
- 数据模型：`Question` 增加可空 `deleted_at`，把 `parent_question_id` 落为同组自引用外键（`ondelete="SET NULL"`，带索引）；Alembic 迁移 `c9f4b7a2d6e1` 从 `b7e2c4d9a1f3` 升级，并按现有线性链回填父题。迁移前备份为忽略文件 `backend/runtime/dev.db.pre-c9f4b7a2d6e1.bak`。
- API：新增 `DELETE /api/v1/question-groups/{group_id}/questions/{question_id}` 和 `POST /api/v1/question-groups/{group_id}/questions/{question_id}/restore`，均返回更新后的问题组树、200。有活动子题时删除返回 409；有父题的题在父题仍删除时恢复返回 409；未知/跨组题、已删除组返回 404；已删除题 PATCH 返回 409；重复删除/恢复幂等。操作只写题与问题组的 `deleted_at`/`updated_at`，文本、回答、编辑标记和原始转写保留。
- 查询与前端：场次详情默认同时过滤已删除组和已删除题，`include_deleted=true` 同时返回二者；统计只计活动题，活动组可显示零题。题行新增“删除本题”二次确认、层级约束提示和“已删除问题”区恢复；有活动追问时先提示先删追问，父题仍删除时禁用子题恢复并提示先恢复父题。
- 开发库：`backend/runtime/dev.db` 已从 `b7e2c4d9a1f3` 升级到 `c9f4b7a2d6e1`。升级前后均为 2 个场次、60 个问题组、79 个问题、78 个回答、218 条原始发言；79 题中 19 题有父题、60 个主问题，当前已删除题为 0，`integrity_check=ok`，外键检查为空。旧备份仍保留在忽略目录，不提交。
- 已执行验证：后端 `pytest -q --disable-warnings` 为 **29 passed**（2 条既有警告），`ruff check app tests alembic` 通过；前端 `eslint .` 通过，`next build` 成功（Next.js 16.4.6，6 个静态页）。隔离库上的真实 HTTP 验收完成“删叶子 → 默认隐藏/include_deleted 可见 → 已删题 PATCH 409 → 重复删除不变 → 再删父题 → 父题删除期间禁止恢复子题 → 先恢复父题再恢复子题 → 重复恢复不变 → 有活动子题时禁止删父题”，内容和顺序摘要不变，五张表条数不变，`integrity_check=ok`、无外键违例；临时库和 8001 进程已清理。真实 8000 后端和 3000 前端启动后，健康检查、场次列表、首页和场次详情页均返回 200，DELETE 预检返回 200 且允许 DELETE、PATCH。
- 未验证项：真实浏览器点击单题删除/恢复仍未完成；前端证据是 lint、build、类型检查、HTTP 200 与 API 验收，不等同于浏览器 E2E。Docker、PostgreSQL 仍未验证。
- 本轮边界：没有实现单题硬删除、整场删除、永久擦除、编辑历史、真实 LLM、ASR 或付费调用。
- Git：功能提交 `aff4c55`（`feat: add question thread soft delete and restore`）；随后的文档同步提交使 `feat/project-scaffold` 领先 `origin/feat/project-scaffold` 6 个提交；未推送。

### 2026-12-23 问题组软删除与恢复（D017）

- 范围：先做“整组删除/恢复”，因为现有卡片单位是问题组，整组删除不会留下孤立的追问链；单题级删除、整场删除、批量操作和永久擦除不在本轮范围。
- 数据模型：`QuestionGroup` 增加可空 `deleted_at`；Alembic 新迁移 `b7e2c4d9a1f3` 从 `8d3f6a2b7c10` 升级。迁移前保留忽略的本地备份 `backend/runtime/dev.db.pre-b7e2c4d9a1f3.bak`；这是安全副本，不是可提交数据。
- API：`DELETE /api/v1/question-groups/{group_id}` 软删除整组，`POST /api/v1/question-groups/{group_id}/restore` 恢复；两个操作均幂等，重复调用不再次改写时间。未知问题组返回 404，已删除组不能 PATCH，恢复后才能继续编辑。
- 查询：场次详情默认只返回活动问题组，`GET /api/v1/sessions/{session_id}?include_deleted=true` 同时返回已删除组及其 `deleted_at` 供恢复入口使用。删除不改变问题、回答、人工编辑标记或原始转写；没有硬删除、操作者审计或版本历史。
- 前端：问题组卡片新增删除入口和二次确认；删除后该组从当前列表移入“已删除问题组”区并可恢复。统计只计算活动组，页面说明原始转写仍会保留。
- 开发库：`backend/runtime/dev.db` 已升级到 `b7e2c4d9a1f3`；升级前后均为 2 个场次、60 个问题组、79 个问题和 78 个回答，原始发言 218 条；`integrity_check=ok`，外键检查无异常，当前没有已删除问题组。
- 已执行验证：后端 `pytest -q` 为 **24 passed**（2 条既有警告），`ruff check app tests alembic` 通过；前端 `eslint .` 通过，`next build` 成功；隔离库上的真实 HTTP 验收完成“DELETE 隐藏 → include_deleted 可见 → PATCH 已删组 404 → 重复 DELETE 不变 → 恢复 → 重复恢复不变 → 列出且内容/顺序保留”，并确认数据库业务条数不变。实际预览的 `/api/v1/health`、场次列表、首页和场次详情页返回 200，DELETE 跨域预检通过。
- 未验证项：真实浏览器点击删除/恢复仍未完成（桌面 CUA 的 `getApp('MSEdge')` 再次超时）；Docker、PostgreSQL 仍未验证。前端证据是 lint、build、HTTP 200 与 API 验收，不等同于浏览器 E2E。
- 本轮边界：没有实现单题级删除、整场删除、永久删除、编辑历史、真实 LLM、ASR 或付费调用。
- Git：提交 `7c04dd2`（`feat: add question group soft delete and restore`），分支 `feat/project-scaffold` 领先 `origin/feat/project-scaffold` 3 个提交；未推送。

### 2026-12-22 问题卡可编辑

- 数据模型：`QuestionGroup`、`Question`、`Answer` 增加 `is_user_edited` 与 `updated_at`；Alembic 新迁移 `8d3f6a2b7c10`，从旧版 `44f77705f015` 升级。
- 编辑 API：`PATCH /api/v1/question-groups/{group_id}` 一次保存问题组标题、问题文本和回答文本；支持补录与清空回答，提交前校验整组归属与文本，任一字段非法时整组不落库。保存相同值不会改变修改标记或时间。
- 编辑页面：问题组卡片提供“编辑问题卡”入口，可修改组标题、每个主问题/追问的文本和回答；保存后刷新修改标记，提供保存中、成功和失败提示，不新增前端依赖。
- 数据保留：现有本地 `backend/runtime/dev.db` 已升级到 `8d3f6a2b7c10`；升级前后均为 2 个场次、60 个问题组、79 个问题、78 个回答，`integrity_check=ok` 且外键检查为空。原始转写字段和表未改写。
- 已执行验证：后端 `pytest -q` 为 **19 passed**，`ruff check app tests alembic` 通过；前端 `eslint .` 通过，`next build` 成功；隔离数据库上的真实 HTTP 验收完成“导入 → PATCH 编辑 → GET 持久化 → 相同值 no-op → 非法请求 422”，主开发库数据未被验收请求修改。
- 本轮边界：没有实现删除/恢复、编辑历史，也没有修改问题类型、意图、缺口、掌握状态或用户备注；未接真实 LLM、ASR 或付费调用。
- 未验证项：自动浏览器交互点击保存尚未完成（本轮桌面访问授权超时），因此前端证据是 lint、build 和页面 HTTP 200，而不是浏览器 E2E；Docker 仍因本机未安装而无法验证。

## 1. 当前完成度

| 领域 | 完成度 | 说明 |
|---|---:|---|
| 工程过程文档 | 90% | 章程、决策、需求、架构、Git 流程已建立 |
| 真实样本分析 | 85% | 已分析 1 份完整答辩样本，仍需更多样本 |
| 数据模型 | 90% | 场次、音频分段转写与审核草稿（SessionAudio）、发言、问题组、问题和回答、复习任务、复习事件、重答记录、模型调用记录、反思记录和单场 AI 诊断记录已实现，含编辑标记、更新时间、场次/问题组/问题软删除时间、显式父链和场次预算字段 |
| 后端基础 | 84% | 导入、音频导入/后台分段转写/回放、列表、详情、Mock/百炼提取、问题卡编辑、整场/问题组/问题软删除与恢复、整场人工永久擦除、Markdown/完整 JSON 导出、复习任务与历史、文字重答、语音反思上传/转写、单场与跨场次模型调用总览、跨场次主题汇总、预算设置、全库 JSON 备份导入为独立新副本和导入后主动 AI 诊断接口可用 |
| 前端 MVP | 73% | 首页、文字/音频导入、列表、问题组详情、音频播放器与转写进度/逐段跳播、文本编辑、整场/问题组/问题软删除与恢复、已删除场次人工永久擦除、Markdown/完整 JSON 导出、全库 JSON 备份导入、复习队列与历史、文字重答工作区、语音反思上传/转写和浏览器端录音/暂停/重录面板、单场/跨场次模型调用统计、跨场次高频主题、预算设置，以及首页“已 AI 诊断”标签与详情 AI 诊断结果已完成 |
| 真实 LLM 接入 | 35% | 已实现 Mock/百炼切换、严格输出校验、真实用量与估算费用、D031 的调用前硬上限、D032 的失败调用记录、D053 的主动整场/逐题诊断和 D055 的转写审核；真实语义质量对照与真实账单对账未实现 |
| 录音与 ASR | 80% | 已实现题内语音反思上传/浏览器录音、百炼 `qwen3-asr-flash` 同步转写和失败处理；D054 新增长音频复盘本地导入（≤100MB、约 800 秒、200 秒分段）、后台分段转写、原始音频回放及逐段跳播，D055 新增用户主动的转写审核、严格草稿校验与确认应用；低置信度片段、持久任务队列/重启恢复和真实付费 ASR 验证尚未完成 |
| 语音反思与重答 | 65% | 已有文字反思（转写/自评/原因/下一步）、浏览器内录音、文字重答和三维度自评对比；语音重答和自动语义对比尚未实现 |
| 复习与趋势 | 52% | 已有持久化任务、筛选、随机抽题、掌握标记、重答闭环、跨场次高频主题汇总和只追加复习历史；跨场次时间趋势、弱项诊断和自适应间隔未实现 |
| 成本与可观测性 | 54% | 已有 `ModelUsage`、成功与失败提取/ASR/主动诊断记账、单场 usage 汇总/展示、单场观测预算阈值、D031 的调用前硬上限、D032 的全局失败面板和 D039 的跨场次调用/费用总览；D054 起 ASR 按用户确认的 0.00022 元/秒估算并按分段硬上限检查；真实供应商账单对账、时间趋势和按场次明细未实现 |
| 测试与评估 | 79% | 单元和 API 测试通过（160 项，其中 D056 新增 3 项部署契约断言），既有合成样本回归基线、真实 LLM/ASR 验证，以及 D055 可重复运行的 27 步 E2E（含问题组恢复、真实下载、单场/全库导入、语音反思、音频复盘导入/回放、转写审核/确认应用、预算、AI 诊断和响应式体验）；D045 成片完成 FFmpeg 全解码、抽帧与截图检查；缺真实麦克风质量、真实语义质量评估和全流程 Docker 浏览器端到端 |
| 部署 | 85% | D035 已于 2026-12-24 在 WSL2 Docker Engine 29.1.3 + Compose 2.40.3+ds1 中从未改动的 HEAD 导出的 ext4 上下文构建 API/Web 镜像，并验证 PostgreSQL 16.16、API、Web 三容器启动、13 个迁移到 head、健康检查、Mock 导入、复习与文字重答。D050 已于 2026-12-25 在隔离 Compose 环境完成 20 并发导入/复习、API/Compose 重启持久化、迁移失败重试和 30 分钟 4-worker 读多写少负载；D056 新增本机发布 Compose、跨平台离线包脚本与三镜像 tar.gz，并用解压后的离线包验证空卷 17 个迁移到 head、三容器健康、Mock 导入、API/Web/CORS 与卷重启持久化（不替代全流程浏览器 E2E）。多实例、生产容量、其他 PostgreSQL 版本与更长周期未验证。D036 另在临时 PostgreSQL 16.6 上验证了时间列类型与 UTC 转换 |
| 开源发布 | v0.1.0 已发布（2026-12-29） | MIT 许可证、项目总结与 AI 使用说明已完成；v0.1.0 GitHub Release 提供离线部署 zip 与校验文件，公开发布授权已由用户确认（D056）；长期版本治理与生产发布未规划 |

## 2. 已完成功能

- 建立公开 GitHub 仓库和正式 Git 流程。
- 分析真实答辩样本，生成问题分类和种子问题卡。
- 建立 Next.js 前端和 FastAPI 后端。
- 建立 SQLAlchemy 数据模型和 Alembic 迁移。
- 支持粘贴文字问答并创建复盘场次。
- 支持场次列表和问题组详情。
- 支持结构化“问答记录”解析。
- 支持同一题号下主问题和追问链。
- 支持无结构文本的发言块解析和相似去重。
- 使用 MockLLM 规则标记决策依据、证据、个人贡献、运维、容灾和理论等意图。
- 真实样本验证结果：20 个题组、39 个问题、39 个回答、19 条追问。
- 支持问题组标题、问题文本和回答文本的人工编辑，并显示人工修改标记。
- 支持整组软删除和恢复，原问答、编辑标记和原始转写保留。
- 支持单题软删除和恢复，删除必须先删追问、恢复必须先恢复父题，原问答与原始转写保留。
- 支持把当前活动的问题组与问题卡导出为 Markdown，仅供复习分享；不包含已删除内容、原始转写或内部标识。
- 支持单场完整 JSON 导出：包含原始文本、组织化转写、全部问题组/问题、回答、反思、复习任务与历史、重答与用户自评、调用统计；含软删除项的 `deleted_at`，不是公开分享格式。D037 起每道题 `reflection` 为对象或 `null`、`review_events` 为按 `reviewed_at`/`id` 升序的数组。
- 支持只读全库 JSON 备份导出：默认包含已软删除场次，可用 `include_deleted=false` 仅导出活动场次；首页提供两个下载入口，并说明原始发言与隐私边界。D037 起与单场 JSON 同步包含反思和复习历史，避免本地备份漏掉人工成果。
- 支持把全库 JSON 备份导入为独立新副本（D044）：首页可一次选择完整全库文件，校验后为其中每个场次重建全部 UUID 与子项引用并追加，保留软删状态、人工编辑标记、反思、复习历史、重答和模型用量历史，不覆盖或合并现有场次；失败整批回滚。
- 交付课程两周 MVP 演示视频（D045）：3 分 55 秒、1920×1080、30fps 的 13 分镜讲解式成片、封面、旁白稿和素材说明，覆盖首页、导入、场次、反思、重答、复习和备份卡等 11 个实际页面状态；使用合成样本、隔离 SQLite 与本地 Mock，不冒充真实交互录播或真实付费验证。
- 支持对活动场次用户主动触发 AI 诊断（D053）：Mock 或百炼模型读取该场活动问题组与问题，生成整场摘要、优势、优先缺口、下一步建议和逐题 gap_kind/gap/next_step，严格校对问题引用后与缺复习任务补齐同事务保存；不自动在导入时调用，不覆盖人工修改过的意图/严重度或已有学习状态，软删题目不参与。
- 支持把一段复盘音频导入为新场次（D054）：上传后原音频保存在本机私有音频目录，后台按约 200 秒分段（最多 4 段、约 800 秒）转写；详情页提供播放/暂停、进度、转写全文和可点击的时间片段，点击片段跳到对应毫秒并高亮。音频本体不进入 JSON 导出/备份；软删除场次隐藏音频，永久擦除时删除文件。
- 支持在转写完成后由用户编辑文本并请求 AI 审核（D055）：展示合理性结论、问题清单、清洗稿和问题卡草稿；草稿只在用户再次确认“应用草稿到问题卡”后写入空场次，生成问题组、问题、回答和初始复习任务，不自动调用诊断或覆盖已有问题卡。
- 每个问题自动进入待复习队列，可按状态与问题类型筛选、随机抽题，并标记已掌握、先跳过或重新待复习；首页显示真实待复习数和本周已掌握数。
- 每次成功复习（标记已掌握、先跳过或重新待复习）都会写入只追加的复习事件；`/review` 页可查看最近记录的结果、时间、自评、题目、来源与到期快照，标记成功后同页自动刷新，并保留从 D034 起的历史，不伪造旧动作。
- `/review` 页可按活动题的已有意图标签汇总跨场次高频主题，默认要求至少出现在两个活动场次中；显示问题数与场次数，并说明这是频次统计而非掌握度或弱项诊断。
- `/review` 页可按活动题的考察方向聚合跨场次“复习重点”，在未掌握题和严重度上排序；方向切换后同一页刷新，不改变学习状态或生成隐含答案。
- 支持对同一问题多次保存独立的文字重答（不覆盖原回答），对照原回答或上次重答填写结论、证据、边界三维度自评，并标记哪些变化更有帮助；可从重答工作区返回更新掌握状态。
- 支持整场复盘软删除与恢复：首页可查看并恢复已删除场次，场次详情页可经二次确认删除；不删除原始问答、转写、重答或复习状态。
- 成功导入时记录一条 Mock 规则提取的 `ModelUsage`（0 费用、启发式 token、仅测提取耗时）；场次详情展示调用记录和估算费用，首页“最近场次模型调用”读取最新活动场次的真实汇总。
- 支持为单个场次设置或清除估算调用预算上限，并显示是否超出；该手动上限仅用于观测已记录调用的估算费用合计，不是供应商账单。另有 D031 的环境级调用前次数/费用/演示总预算硬上限，达到即 429。
- 以 3 份合成样本建立从原文到 Mock 提取的离线回归基线，报告问题召回/精确率、追问链、回答关联、意图和严重度等指标；首跑发现的“数据库被误判为证据”已修正并有回归测试。
- 支持对活动问题的题内语音反思上传本地音频或使用浏览器麦克风录音（开始、暂停、继续、停止转写、重录），调用百炼 ASR 转为文字反思，可编辑转写、填写 1–5 自评/关键原因/下一步并保存或删除；题内反思音频仅在请求内存使用、不落盘、不保存音频引用；D054 的复盘音频链路另行持久保存以便回放。
- 在问题提取与语音转写前执行用户配置的模型调用次数、单场估算费用和全演示预算硬上限；达到上限返回 429 且不调用 Provider。场次详情显示下一次调用是否允许、硬上限与演示累计费用；成功 ASR 的 token 与零估算费用也写入 `ModelUsage`。
- 记录已进入 Provider 调用后的失败提取/ASR：失败行保留任务、供应商、模型、耗时和用户可读错误，tokens/费用记 0；未创建场次的导入失败可全局查询，首页“最近模型调用失败”面板展示最近 5 条。
- 浏览器内语音录音：用户点击后请求麦克风授权，支持暂停、继续、停止转写、重录、放弃、计时和中文错误提示；保留本地音频上传，不新增后端接口或迁移。
- Docker 启动路径与容器链路：新增后端迁移入口脚本并接入 Compose 的 API/Web 健康依赖，Web 在构建时接收 `NEXT_PUBLIC_API_URL`，构建上下文排除本地密钥与运行数据；2026-12-24 已在 WSL2 Docker Engine 29.1.3 + Compose 2.40.3+ds1 上完成 API/Web 镜像构建、PostgreSQL 16.16/API/Web 三容器启动、空卷 13 个迁移到 head、健康检查、Mock 导入、复习、文字重答与首页浏览器截图；Windows 仍无 Docker，构建用干净 HEAD 的 ext4 导出上下文，并配置了 Docker daemon 镜像源。
- PostgreSQL 时间戳：19 个模型时间列明确声明为带时区类型，D036 迁移在 PostgreSQL 把旧 `timestamp without time zone` 值按 UTC 转为 `timestamp with time zone`，在 SQLite 跳过；修复实测的导入 500 并验证迁移、导入与复习路径。
- PostgreSQL 并发与持久性（D050）：隔离 Compose 环境中的 20 并发导入、20 并发复习、API 重启和 `down/up` 后数据保持、坏迁移重试与回滚，以及 30 分钟 4-worker 读多写少负载共 27,043 次读请求与 66 次写请求全部成功；保持单一 PostgreSQL 16.16 / 单机 WSL2 的验证边界。

## 3. 尚未开发功能

### P0：完成课程 MVP 必须开发

> 本节保留功能实现与长期增强状态；“课程 MVP 是否完成”以第 7 节九条和 D046 验收结论为准。标为“部分完成”的行还包含账单对账、自动语义对比、自适应间隔、保留期等发布后增强，不应把它们继续算作 D046 的 blocker。

| 功能 | 当前状态 | 依赖 |
|---|---|---|
| 问题组、问题和回答文本人工编辑 | 已完成（2026-12-22） | — |
| 删除问题组或错误问题 | 部分完成（2026-12-24） | 已支持问题组、单题与整场软删除/恢复，以及整场已软删除数据的标题确认人工永久擦除（D040）；保留期未开始 |
| 真实 LLM Provider | 已完成（2026-12-23） | 已接入百炼 `deepseek-v4.1-flash-1214`；默认仍可切回 Mock，用户已提供并授权本地密钥 |
| 结构化输出校验 | 已完成（2026-12-23） | 严格字段、枚举、来源发言和回答邻接校验；非法输出 502 且不落库 |
| 导入后主动 AI 诊断 | 已完成（2026-12-25） | 新增用户主动触发的整场/逐题诊断（D053），结果持久化并补齐缺失复习任务；不随导入自动调用，不覆盖人工修改 |
| 单场 token、耗时和成本记录 | 部分完成（2026-12-26） | 已记录 Mock 与真实 Provider 提取、成功 ASR 和转写审核的 tokens/耗时/估算费用并提供单场汇总与页面（D023、D029、D031、D055）；D027 有单场观测阈值，D031 已实现调用前硬上限；D032 已记录进入 Provider 后的失败提取/ASR 并与场次或全局列表关联；D055 记录失败的 `transcript_review`；D039 已提供跨场次调用/估算费用总览与预算余额；D054 已按用户确认的 0.00022 元/秒估算分段 ASR 费用；真实供应商账单对账、时间趋势和按场次明细未开始 |
| 语音反思录音与转写 | 已完成（2026-12-23） | 已支持题内语音反思的本地音频上传、浏览器内录音/暂停/继续/重录、百炼 ASR 同步转写、文字反思保存/删除和二次确认（D030、D033）；音频仅在请求/浏览器内存使用；音频回放、异步转写和语音重答不属于本项验收，长音频复盘能力见下一行 |
| 复盘音频导入、回放与后台转写 | 已完成（2026-12-26） | 支持上传 ≤100MB、约 800 秒的复盘音频，200 秒分段、后台转写、播放进度、逐段跳播及失败状态（D054）；仍缺持久任务队列/重启恢复/取消、低置信度处理、逐字时间戳 |
| 转写审核草稿与用户确认应用 | 已完成（2026-12-26） | 支持编辑转写、AI 审核合理性与清洗稿/问题卡草稿、重审后确认应用（D055）；仍缺多轮审核历史、批量审核和真实 LLM 语义质量对照 |
| 重答与前后对比 | 部分完成（2026-12-23） | 已支持文字重答独立保存、三维度用户自评和“更有帮助”标记；自动语义对比、语音重答和历史对比未开始 |
| 待复习队列 | 部分完成（2026-12-24） | 已支持任务、筛选、随机抽题、状态/自评、重答入口、跨场次高频主题汇总（D026）、只追加复习历史（D034）和跨场次复习重点聚合（D043）；自适应间隔和更深弱项诊断未开始 |
| 数据删除与导出 | 部分完成（2026-12-24） | 已支持当前活动问题卡的 Markdown 导出、整场软删除/恢复、单场完整 JSON 导出（D024）、全库只读 JSON 备份（D028）、反思与复习历史导出（D037）、整场已软删除数据的标题确认永久擦除（D040）、单场 JSON 备份导入为新副本（D041）和全库 JSON 备份导入为独立新副本（D044，保留软删状态与全部子项）；保留期、覆盖/合并式还原与导入历史未开始 |
| 自动评估脚本 | 部分完成（2026-12-24） | 已完成 D025：3 份合成样本、10 个期望问题、4 条追问的确定性提取回归和基线；真实 AI/语义质量与人工标注未完成。演示视频已由 D045 交付（合成数据、Mock、讲解式状态走查） |

### P1：课程演示和长期使用需要

- 音频复盘持久任务队列、进程重启恢复、取消、并发上传幂等和音频备份恢复（D054 已完成单实例内的本地音频导入、回放、后台分段转写，D055 已完成转写审核和用户确认应用的最小闭环）。
- 审核草稿多版本历史、批量审核、自动调度与真实 LLM 语义质量对照。
- ASR 低置信度片段和 AI 局部修正建议。
- 问题意图和缺口的人工确认。
- 跨场次高频弱点诊断（当前仅完成 D026 的意图标签频次汇总）。
- PostgreSQL 的更大规模并发、多实例与生产容量、其他版本和更长周期的运行验证；D050 已于 2026-12-25 在隔离 WSL2 Docker Compose / PostgreSQL 16.16 上完成单机 20 并发导入与复习、API/Compose 重启持久化、迁移失败重试和 30 分钟负载。
- 更多浏览器端到端覆盖、移动端与可访问性检查（D055 已提供不依赖 Playwright 的 27 步 E2E，覆盖问题组恢复、真实下载、单场/全库导入、语音反思、音频复盘导入/回放、转写审核/确认应用、预算、AI 诊断和响应式/键盘/可访问性）。

### P2：后续增强

- 相似问题向量聚类。
- 问题意图和缺口自动统计仪表盘。
- 本地模型模式。
- 用户自带 API Key。
- 多项目和个人证据库。
- 模拟面试实时结构提示。
- 邀请导师或同伴参与复盘。

## 4. 已开发但尚未验证充分的模块

| 模块 | 已验证 | 未验证 |
|---|---|---|
| 文字结构化解析 | 单元测试和真实样本 | 更多不同格式文件 |
| 自动去重 | 精确重复和相似文本测试 | 长段落近似重复和误删风险 |
| 问题组提取 | 真实样本 20 组成功 | 无结构复杂转写、多人交错发言 |
| SQLAlchemy 模型 | SQLite 测试通过；编辑元数据、软删除时间与旧数据保留已测；D036 在 PostgreSQL 16.6 实测 19 个时间列均为带时区类型并可导入；D050 在 PostgreSQL 16.16 验证并发读写和 30 分钟负载 | 多实例、生产容量与更长时间未验证 |
| Alembic | SQLite 升级、回滚和旧数据保留测试通过；D036 在 PostgreSQL 16.6 从空库升级 13 个迁移、降级/升级后按 UTC 转换旧值；D050 验证坏迁移重试后回滚到 `2f8937f32558` 并恢复健康；D054 新增 `e6a9c4b2d7f1` 音频表迁移，D055 新增 `f8c2d4e6a1b3` 审核草稿迁移，均在隔离 SQLite 升级/降级测试通过；开发库仍为 `f7dc23021300`，尚未应用 D054/D055 | 并发升级、多实例和其他 PostgreSQL 版本未验证；开发库需先备份再迁移 |
| 后端 API | pytest 160 项通过（含 D056 新增 3 项部署契约断言）；临时库真实 HTTP、真实百炼提取/ASR 转写、开发库只读全库/单场导出与主题聚合冒烟通过；D036 在临时 PostgreSQL 16.6 验证导入/复习路径；D040 永久擦除 API 测试验证子表清空与用量脱钩；D041 单场与 D044 全库备份导入测试验证完整副本、非法输入和事务回滚；D042 问题类型 PATCH 与复习筛选验证；D043 复习重点聚合与非法 limit 验证；D052 幂等重放、冲突与预算重试验证；D053 主动诊断与复习任务补齐、预算/幂等验证；D054 音频导入、后台转写、分段时间/逐段跳播 API 验证；D055 转写审核、确认应用、预算、幂等与严格校验 API 验证和 27 步 E2E 页面/API 核对；D050 完成 20 并发导入/复习、重启持久化与 30 分钟负载；D056 完成隔离离线包的三镜像加载、空卷迁移、健康检查、Mock 导入和卷重启持久化验证（非浏览器 E2E） | 超长输入、上游异常恢复、音频真实付费调用、多实例与更大规模并发未验证；D056 的 npm audit 仍有 2 条依赖告警未处理 |
| 提取规则评估 | 3 份合成样本、10 个期望问题、4 条追问的确定性基线；6 项新增测试 | 真实答辩样本、更多格式、语义质量与真实 LLM 对照 |
| 问题卡编辑 | 10 项 API 测试（D038 新增考察方向/严重度，D042 新增问题类型与复习筛选；非法值、跨组/已删除与 no-op 覆盖）、迁移测试、真实 HTTP 与前端 build；D038、D042 用 headless Edge/CDP 实际点击保存并整页刷新验证 | PostgreSQL、并发和编辑历史；追问结构、缺口、掌握状态与备注尚未支持 |
| 问题组删除与恢复 | 5 项 API 测试、迁移测试、隔离库真实 HTTP 与前端 build；D049 经 headless Edge/CDP 点击删除并恢复问题组 | PostgreSQL 与并发 |
| 单题删除与恢复 | 4 项 API 测试、迁移测试、隔离库真实 HTTP 与前端 build；D048 经 headless Edge/CDP 点击删除主问题并从已删除区恢复 | PostgreSQL 与并发 |
| 场次 Markdown 导出 | 3 项 API 测试、真实 HTTP 导出与前端 build；D049 经 headless Edge/CDP 点击“导出 Markdown”并读取下载文件 | 超长文本与并发 |
| 单场完整 JSON 导出 | 2 项新增 API 测试（导出文件共 5 项）、真实 HTTP 冒烟与前端 build；D037 扩充反思/复习历史断言与版本 2，全量 94 项通过；D049 经 headless Edge/CDP 点击“导出 JSON 备份”并读取下载文件 | 超长单场、并发与 PostgreSQL |
| 全库 JSON 备份导出 | 4 项 API 测试、开发库只读 HTTP、首页 HTML 检查与前端 build；D037 扩充反思/复习历史断言与版本 2；D049 经 headless Edge/CDP 点击“导出全库 JSON 备份”并读取下载文件 | 超长全库、并发与 PostgreSQL |
| 单场 JSON 备份导入（D041） | 2 项 API 测试（完整副本、原场次保留、非法/悬空/成环引用 422），隔离 SQLite HTTP 与 headless Edge/CDP 文件选择验证 | 超大备份、并发与 PostgreSQL |
| 全库 JSON 备份导入（D044） | 5 项 API 测试（活跃/已删副本全量字段、UUID 隔离、原场不变、子层软删、空清单、非法输入 422 无写入、写入失败整批回滚）；全量 111 项通过；隔离 SQLite 与 headless Edge/CDP 文件选择验证 2 场导入（1 活跃、1 已删）、首页刷新、整页刷新保持与旧场不变 | 超大备份、高并发、上传大小上限与 PostgreSQL |
| 失败模型调用观测 | 3 项新增 API 测试、迁移测试补充、开发库升级验证，D036 时全量后端 94 项通过 | 真实上游错误分类、独立 HTTP 预览与交互式浏览器验证 |
| 复习队列 | 5 项 API 测试、迁移回填测试、隔离库真实 HTTP 与前端 build；D034 已用 headless Edge 点击验证标记后历史自动刷新；D048 覆盖澄清类型筛选、自评和标记已掌握 | 复习队列其余流程的真实浏览器点击、自适应间隔 |
| 复习历史（D034） | 2 项新增 API 测试、迁移升降级/数据保留测试、全量后端 89 项通过、隔离库 headless Edge 点击后历史自动出现且未整页刷新 | 大数据量分页、历史导出与删除、多用户/并发 |
| 跨场次高频主题 | 2 项聚合/API 测试、真实开发库只读查询与 headless Edge 渲染断言 | 真实浏览器点击与主题下钻、弱项诊断、PostgreSQL 与并发 |
| 跨场次复习重点（D043） | 2 项聚合/API 测试、全量后端 111 项通过、前端构建通过；隔离 SQLite 上以 headless Edge/CDP 实际点击“标记已掌握”并验证同页刷新和整页刷新后计数一致 | 自适应间隔、跨场次因果分析、更细的弱项诊断与 PostgreSQL 并发 |
| 重答与用户自评对比 | 3 项 API 测试、迁移测试、隔离库真实 HTTP 与前端 build；D048 通过 headless Edge/CDP 提交第 1 次重答和三维对比并验证刷新后保留 | 自动语义评估与并发 |
| 整场软删除与恢复 | 2 项 API 测试、迁移测试、隔离库真实 HTTP 与前端 build；D048 经 headless Edge/CDP 验证删除场次、首页已删除列表与恢复详情 | PostgreSQL 与并发 |
| 模型调用统计 | 单场 5 项 API/单元测试；D039 新增 3 项跨场次汇总测试，隔离库真实 HTTP 与 headless Edge DOM 断言首页总览、预算口径与任务分组；D052 手动重试/幂等与预算不重复占用已通过 API 与 Docker/PostgreSQL 验证；D053 主动诊断的成功/失败 `diagnosis` usage 并进入单场与跨场次汇总 | 真实 Provider 计费、自动退避重试、时间趋势和按场次明细；D039 已覆盖跨场次看板 |
| 单场预算阈值 | 2 项新增 API 测试、迁移测试、隔离库真实 HTTP 与 headless Edge 渲染断言 | 真实供应商账单、预算提醒、自动停止、时间趋势和按场次明细（跨场次总览已由 D039 覆盖）；调用前硬上限另见 D031 |
| 调用前硬上限 | 6 项新增 API 测试、ASR Provider 用量断言，D031 时全量后端 82 项通过，D032 时 86 项通过 | 真实账单对账、并发、独立 HTTP 预览与交互式浏览器验证 |
| 语音反思上传与转写 | 8 项新增测试（ASR Provider 4 项、反思 API 4 项）、迁移测试、隔离库真实 HTTP 与前端 build；D033 用 headless Edge 假麦克风验证浏览器录音交互 | 其余流程的交互式浏览器上传点击、真实物理麦克风录音质量、Docker/PostgreSQL 与并发 |
| 浏览器录音（D033） | headless Edge + fake media device + CDP 点击隔离库 8000/3000，验证授权时机、计时、暂停/继续/重录、停止后单次 multipart 转写、文本填充和权限拒绝 | 真实物理麦克风与移动端录音质量、真实 ASR 下的录音全链路和音频回放 |
| 真实 LLM 提取 | 7 项 Provider/路由测试、合成文字真实直调与隔离库 HTTP 通过 | 真实答辩样本、语义质量人工对照、并发/超时重试与账单对账 |
| 前端页面 | lint、build、首页和详情页 HTTP 200、headless Edge DOM 渲染（含 D039 首页调用总览）；D033 录音路径、D034 复习历史路径、D038/D042 问题卡纠错路径、D043 复习重点刷新、D044 全库备份导入、D048 核心链路、D049 15 步扩展 E2E、D051 24 步响应式/键盘/语音 E2E、D053 25 步 AI 诊断 E2E 与 D055 27 步审核/应用 E2E 已完成 CDP 交互验证；D054 的 26 步 E2E 新增音频上传、转写中/完成、播放与逐段跳播验证；D055 新增转写审核草稿与应用验证；D045 的 11 张实际页面截图和成片已做自动检查 | 全流程 Docker 浏览器端到端、真实麦克风与语义质量 |
| 浏览器 E2E（D048–D055） | `node e2e\run.mjs` 27/27 通过（run `20261225170546-19672`）；隔离 SQLite、动态端口、Mock、fake microphone 与本地 ASR stub；覆盖新建文字/音频导入、问题卡编辑、复习、重答/对比、问题组/单题/场次删除与恢复、真实下载、单场/全库导入、语音反思、音频复盘回放与逐段定位、转写编辑/审核/确认应用、模型调用/预算、1600×900 与 390×844 布局、键盘创建和主动 AI 诊断 | 全流程 Docker 浏览器 E2E、真实 AI/ASR、真实物理麦克风、并发与长时间运行 |
| 模型调用失败重试与幂等（D052） | 后端全量 134 项通过；`Idempotency-Key` 同 key 重放不增加 Provider 调用或预算占用，冲突 409，失败后同 key 重试仍走 D031 前置上限；迁移升降级与 Docker/PostgreSQL API 全链路已验证 | 自动退避重试调度、真实上游超时、pending 记录租约与自动清理、并发同 key 压测 |
| 导入后主动 AI 诊断（D053） | 6 项诊断 API 测试与 2 项百炼 Provider 测试；全量 142 项通过；覆盖整场/逐题诊断、来源引用、事务、预算、幂等重放、人工修改保留与复习任务补齐；25 步隔离浏览器 E2E 实际点击诊断并验证首页标签与刷新保持 | 自动诊断调度、批量/后台任务；真实 LLM 语义质量、全流程 Docker 浏览器 E2E |
| 音频复盘后台转写与回放（D054） | 后端全量 149 项通过；新增 7 项音频 API 测试及 ASR/迁移/预算断言，覆盖格式/大小/时长校验、后台成功/失败、分段与逐段定位、每段上限、软删隐藏和永久擦除；ESLint、`next build` 和 26 步 E2E 通过；E2E 的音频转写中/完成、播放时间和点击片段跳播已实际验证 | 真实百炼付费 ASR 与账单、跨重启后台队列/取消/并发上传幂等、上游词级时间戳 |
| 转写审核与确认应用（D055） | 后端全量 157 项通过；新增 4 项审核 API 测试与 4 项百炼审核 Provider 测试，覆盖合理性结论、需修改重审、幂等与失败重试、预算、严格输出校验、草稿不自动写入和用户确认后生成问题组/问题/回答/复习任务；`ruff`、ESLint、`next build` 和最终 27 步 E2E 通过（run `20261225170546-19672`） | 真实 LLM 审核质量、多轮审核历史、批量/自动审核、旧审核草稿版本回看 |
| 课程演示视频（D045） | 13 个分镜、11 个隔离实例页面状态，13 段本地合成旁白；FFmpeg 全解码、volumedetect、抽 4 帧、逐张查看截图与分镜 | 真实鼠标操作录播、人工听审、真实物理麦克风/语义质量、供应商账单；Docker 容器链路另由 D035 回填验证 |
| Docker Compose | D035 回填：2026-12-24 在 WSL2 Docker Engine 29.1.3 + Compose 2.40.3+ds1 以干净 HEAD 的 ext4 导出完成镜像构建、三容器启动、13 个迁移到 `2f8937f32558`、健康检查、Mock 导入/复习/重答、PostgreSQL 16.16 计数和首页截图；D050 在隔离 `d050verify` 上完成 20 并发导入/复习、重启持久化、迁移失败重试、30 分钟负载和清理；D056 从解压离线包载入三枚 `v0.1.0` 镜像，在空卷完成 17 个迁移到 `f8c2d4e6a1b3`、Mock 导入、API/Web/CORS 检查和保留卷重启持久化 | 多实例、生产容量、其他 PostgreSQL 版本与更长周期；D056 未做全流程 Docker 浏览器 E2E；镜像源为 WSL 本机配置 |
| 隐私处理 | 私有目录已忽略；活动问题卡 Markdown、单场完整 JSON 与全库 JSON 可导出，单场/全库 JSON 备份可导入为独立新副本（D041、D044）；整场复盘可软删除/恢复，并可在标题确认后手动永久擦除已软删除场次（D040）；旧题内反思音频仅请求内存、转写后不保留；D054 复盘音频仅保存在本机 `AUDIO_STORAGE_DIR`，JSON 不含音频本体，软删隐藏、永久擦除删除文件；D055 审核草稿仅存元数据和模型输出、随音频行删除，不保存额外提示词或原始 Provider 响应 | 通用数据保留周期、加密、音频备份导入/恢复、覆盖/合并式还原与导入历史 |

## 5. 当前外部缺口

### 环境

- Windows 主机仍没有 Docker；2026-12-24 在 WSL2 Ubuntu 26.04.1 LTS 内安装 Docker Engine 29.1.3 与 Compose 2.40.3+ds1，完成 PostgreSQL 16.16/API/Web 三容器启动、13 个迁移到 `2f8937f32558`、健康检查、Mock 导入/复习/重答及首页截图。直接构建 E: 目录时旧 `backend/.pytest_cache` 的 Windows ACL 令 BuildKit 报 `xattr permission denied`，因此用 `git archive HEAD` 导出干净上下文到 `/tmp/d035-verify-context`（ext4）构建；Docker Hub 直连超时，使用 WSL daemon 的 `registry-mirrors`。未更改或删除原目录权限。
- 当前本地开发仍使用 SQLite；D036 的临时 PostgreSQL 16.6 证据包含空库全量升级、19 个时间列类型、旧值按 UTC 转换、导入/复习各一次。D050 已在同一 WSL2 Docker Compose / PostgreSQL 16.16 环境验证 20 并发导入/复习、API 与 Compose 重启持久化、迁移失败重试和 30 分钟 4-worker 读多写少负载；其他 PostgreSQL 版本、多实例、生产容量及更长周期未验证。
- `backend/.venv` 的 `pyvenv.cfg` 已改指向 `E:\anaconda3`（Python 3.13.5），后端测试可直接运行；不删除或覆盖 `backend/runtime/dev.db`。
- D035 发现本地 venv 的 `alembic.exe` 静默退出，已在项目 venv 重装 Alembic 1.20.1；`alembic.exe --version` 现在正常，未改应用代码。

### 模型

- 2026-12-23 用户已确认北京地域百炼、模型 `deepseek-v4.1-flash-1214`、输入/输出单价 `2`/`8` 元每百万 token 和本地密钥；D029 已验证真实提取与用量落库，密钥不入库、不写日志。
- 2026-12-23 D030 已用同一本地 `DASHSCOPE_API_KEY` 接入北京百炼 `qwen3-asr-flash`：题内反思上传音频只在请求内存转为 Data URI，转写后删除音频、不写数据库或日志；D031 起成功 ASR 写入 `ModelUsage`（token 取上游 usage，当时费用暂记 0）。D054 新增独立复盘音频路径，按用户确认的 0.00022 元/秒估算 ASR 费用；D055 的 `transcript_review` 也纳入既有模型调用预算/统计；旧题内反思路径不改存储和费用口径。
- 用户给出的单场最多 5 次调用、单场费用上限 1、演示总预算 20 已由 D031 在调用前强制执行（达到即 429）；不预付下一次调用。D032 已记录进入 Provider 后的失败调用（失败行 tokens/费用为 0，仍不预扣下一次费用）。
- 默认模型已确定；备用模型未配置，真实账单对账和真实答辩语义质量评估仍待完成。

### 语音

- 用户已确认北京地域百炼 `Qwen3-ASR-Flash`（`qwen3-asr-flash`）及 0.00022 元/秒单价；D030 已用合成 WAV 验证题内反思上传转写，D033 已实现浏览器内录音/暂停/继续/重录并用 headless Edge 假麦克风验证；D054 已实现长音频导入、后台 200 秒分段转写、原始音频回放和逐段定位，隔离 E2E 使用本地 ASR stub；D055 以 Mock 和隔离 E2E 验证审核草稿/确认应用的交互与校验。真实付费 ASR 调用、供应商账单与真实物理麦克风录音质量尚未验证。
- 需要测试中文技术术语、数字和多人角色的识别质量，以及低置信度片段处理。
- 用户已确认旧题内反思的 `AUDIO_RETENTION=转写后删除`；D030 和 D033 都只在浏览器内存或请求内存使用音频，不落盘、不保存音频引用。D033 只在用户点击后申请麦克风权限，并在权限拒绝时显示提示、不调用 Provider。D054 在用户明确要求下例外：复盘音频保存在本机 `AUDIO_STORAGE_DIR` 以支持回放，JSON 备份不含音频本体；不得把这轮许可扩大到其他音频。

### 样本

- 目前只有 1 份完整真实样本。
- 至少还需要 2 份不同项目的答辩或面试样本，避免过拟合。
- 需要一份完全没有“问答记录”结构的转写，验证降级解析。

### 发布

- 许可证已确定为 MIT（D056，2026-12-29），根目录 `LICENSE` 与项目总结/AI 使用说明已补齐。
- `v0.1.0` Release 已发布，包含三镜像离线部署 zip（682,577,830 bytes）及 `.sha256` 校验文件；源码推送到公开 `main`。
- D045 已提供演示视频及素材说明；答辩 PPT、讲稿与自测报告已在 D045/D056 后完成并纳入演示材料。

## 6. 建议的剩余开发顺序

### 阶段 A：收尾 Sprint 1

1. 提交并推送结构化解析和追问链。
2. 合并 Issue #1 的 Pull Request。
3. 补一份无结构转写样本测试。

### 阶段 B：问题卡编辑与纠错（进行中）

1. 已完成问题组标题、问题文本和回答文本的编辑接口与表单，以及修改来源标记。
2. 已完成整组软删除与恢复（2026-12-23，D017）：问题组时间戳迁移、默认过滤与显式包含已删组、幂等 DELETE/restore、卡片确认与已删除区恢复；证据见第 0 节。
3. 已完成单题软删除与恢复（2026-12-23，D018）：显式追问父链、删除时先叶后父、恢复时先父后子、幂等软删除和单题恢复入口；证据见第 0 节。
4. 已完成整场软删除与恢复（D022，见第 0 节）、问题卡考察方向/严重度人工纠错（D038，见第 0 节）、整场已软删除数据的人工永久擦除（D040，见第 0 节）和问题卡问题类型人工纠错（D042，见第 0 节）；编辑历史、保留期、追问结构、缺口、掌握状态和备注仍待后续。
5. 已完成活动问题卡 Markdown 导出（D019，见第 0 节）；它是“数据删除与导出”的一小段，不改变阶段 B 的其余未做范围。

### 阶段 C：接入真实 LLM

1. 已完成：D029 提供 Mock/百炼切换的 Provider 接口，默认 Mock，本地环境变量控制。
2. 已完成：D029 使用严格响应校验，模型输出或网络失败返回 502 且不产生半成品数据。
3. 部分完成：D023 增加 `ModelUsage`、导入记录和单场成本摘要/展示；D027 增加单场估算预算阈值与超额标记；D029 已写入真实 prompt/completion tokens、provider、模型、延迟和估算费用；D031 已实现调用前配额/估算成本硬上限并把成功 ASR 记作调用；D032 已记录进入 Provider 后的失败调用并提供全局失败面板；D039 已提供跨场次调用/估算费用总览与预算余额。真实账单对账、时间趋势和按场次明细尚未开始。
4. 与复制给通用 AI 的基线做评估。D025 已建立 Mock 提取的离线回归基线，但它不等同于真实模型或真实答辩语义质量的对照评估。

### 阶段 D：学习闭环（进行中）

1. 已完成 D030 的题内音频上传、百炼 ASR 同步转写、文字反思保存/删除，以及 D033 的浏览器内录音/暂停/继续/重录；D054 已完成复盘音频导入、后台分段转写、原始音频回放和逐段定位；D055 已完成转写清洗/合理性审核与用户确认应用的最小闭环；语音重答仍未实现。
2. 已完成待复习队列最小闭环（D020）：任务、筛选、随机抽题与掌握标记。
3. 已完成文字重答与用户自评对比最小闭环（D021）：独立重答记录、三维度自评、“更有帮助”标记和返回更新掌握状态；自动语义对比、语音重答和自适应间隔仍未实现。复习历史已在 D034 补齐。
4. 已完成跨场次高频主题汇总（D026，见第 0 节）：只读聚合意图标签的跨场次频次，不等同于掌握度或弱项诊断；更深弱项诊断仍未实现。

### 阶段 E：录音与 ASR

1. 已完成 D030 的本地音频上传和同步转写（请求内存处理，转写后不保存音频），以及 D033 的浏览器内录音、暂停/继续和重录（浏览器内存录音，停止后转写）；D054 已完成复盘音频持久保存、后台分段转写、回放和逐段定位（进程内 BackgroundTasks，非持久任务队列）；D055 已完成转写审核草稿和用户确认应用。
2. 持久异步任务队列、跨进程重启恢复、取消和并发上传幂等（未开始）。
3. 低置信度校正建议和用户确认（未开始）。

### 阶段 F：发布

1. 已完成 D035 Docker 容器链路验证：干净 HEAD 导出的 ext4 上下文构建 API/Web 镜像，PostgreSQL 16.16、API、Web 三容器启动，空卷 13 个迁移到 head，Mock 导入、复习、重答、健康检查与首页截图均通过；测试后三容器、项目卷和网络已删除。D036 的时间列类型和 UTC 转换已在临时 PostgreSQL 16.6 验证。D050 已补充隔离 Compose 环境下的并发导入/复习、重启持久化、迁移失败重试和 30 分钟读多写少负载；其他 PostgreSQL 版本、多实例和生产容量仍未验证。
2. 自动化测试和隐私检查。
3. 许可证、Release 和答辩 PPT 已完成：MIT、`v0.1.0` Release 与离线部署包于 2026-12-29 发布（D056）；答辩 PPT、逐页讲稿和自测报告见 `assets/presentation/`；课程演示视频已由 D045 交付。

### 阶段 G：数据删除与导出（部分开始）

1. 已完成当前活动问题卡的场次 Markdown 导出（D019）。
2. 已完成整场软删除与恢复（D022）。
3. 已完成单场完整 JSON 数据导出（D024）和全库只读 JSON 备份（D028），D037 起包含反思与复习历史；含原始转写与已删除项；D040 已提供标题确认的手动整场永久擦除，D041 已支持将单场 JSON 备份导入为独立新副本，D044 已支持全库 JSON 备份导入为独立新副本（保留软删状态与全部子项）；保留期、覆盖/合并式还原与导入历史尚未实现。

## 7. MVP 完成的判断标准

课程 MVP 可以认为完成，需要同时满足：

- 用户能导入一份文字问答。
- 系统能生成问题组和追问链。
- 用户可以编辑问题卡。
- 用户可以录制或上传一段语音反思，并得到可编辑的转写文本（D033 已补齐浏览器内录音和本地文件上传，转写可编辑；真实物理麦克风录音质量尚未评估）。
- 用户可以重答一个问题并看到对比。
- 用户可以进入复习队列。
- 页面能看到本次模型调用和估算成本，并可设置单场估算预算阈值（已支持 Mock 与真实 LLM 提取的统计和真实估算成本展示，并有调用前硬性拦截；账单对账尚未验证）。
- 系统能通过 Docker 启动（D035 回填已于 2026-12-24 在 WSL2 Docker Engine + Compose 实测通过）。
- 有一份自动化评估和演示视频。

- 2026-12-24 验收结论（D046）：以上九条均已有可复现证据，课程两周 MVP 功能验收通过；D025 已提供限定于 Mock 提取的离线自动化评估，D029 已验证真实 LLM 能完成一次结构化提取并记录用量，D030 已验证本地上传音频经百炼 ASR 转写并填入可编辑反思，D031 已实现调用前调用次数/估算费用/演示总预算硬上限，D032 已记录进入 Provider 后的失败调用，D033 已实现浏览器内录音/暂停/重录并通过 headless Edge 假麦克风交互验证，D034 已补齐复习历史并用 headless Edge 点击验证同页刷新，D035 已加固 Docker 启动路径，并于 2026-12-24 在 WSL2 Docker Engine + Compose 中完成干净上下文镜像构建、空卷迁移到 head、三容器启动与导入/复习/重答冒烟，D036 已修复 PostgreSQL 时间戳类型并验证迁移、导入与复习路径，D037 已把反思与复习历史纳入单场/全库 JSON 导出，D038 已支持在问题卡内纠错考察方向与严重度并用 headless Edge/CDP 实际点击验证，D039 已在首页提供跨场次调用/估算费用总览并做 DOM 断言，D040 已支持标题确认后永久擦除已软删除场次并保留原场次费用记录并用 headless Edge/CDP 实际点击验证，D041 已支持把单场 JSON 备份导入为独立可编辑新副本并用 headless Edge/CDP 文件选择验证，D042 已支持问题卡问题类型纠错与复习队列澄清筛选并用 headless Edge/CDP 实际点击验证，D043 已新增跨场次复习重点聚合并用 headless Edge/CDP 实际点击“标记已掌握”验证同页刷新与整页刷新后计数一致，D044 已支持把全库 JSON 备份导入为独立新副本并用 headless Edge/CDP 文件选择验证刷新、软删保留和 UUID 隔离；D045 已交付基于合成数据、隔离库与本地 Mock 的 3 分 55 秒 1080p 讲解式演示成片和旁白稿，完成 FFmpeg 全解码、抽帧与素材查看。D050 已补充隔离 WSL2 Docker Compose / PostgreSQL 16.16 下的 20 并发导入与复习、API/Compose 重启持久化、迁移失败重试和 30 分钟 4-worker 读多写少负载。D054 已验证本地音频复盘导入、后台分段转写、回放与逐段定位（按用户确认的 0.00022 元/秒估算 ASR 费用，使用本地 ASR stub，未作真实付费调用）；D055 已验证转写审核草稿、严格校验、幂等/预算与用户确认应用（Mock 与隔离 E2E 验证）。真实物理麦克风录音质量评估、人工语义质量对照、供应商账单、全流程交互式 E2E、更大规模/多实例并发与长时间运行、其他 PostgreSQL 版本和生产容量仍是发布加固项，不改变 D046 的课程 MVP 功能验收结论。
