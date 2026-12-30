# 软件工程 AI 面试复盘助手

> 暂定产品名：答辩错题本
> 当前阶段：**v0.1.0 已公开发布（2026-12-29，D056）**。课程两周 MVP 已按九条验收标准通过（D046），D047–D055 完成历史记录导入、浏览器 E2E、Docker/PostgreSQL 验证、失败重试幂等、主动 AI 诊断、复盘音频转写与审核；提供 MIT 源码、离线 Docker Compose 包、23 页可编辑答辩 PPT（含逐页讲稿备注）、瑞士国际主义风网页演示、旧版 35 页讲稿与演示视频。
> 当前工作区：`E:\软件工程-ai面试`
> 执行方式：主要使用 DeepSeek Harness 辅助开发，项目负责人审查与验收；按两周 MVP 目标迭代

GitHub：https://github.com/xqh300999/Interview-Reflection-AI

**v0.1.0（2026-12-29）** 已公开 [MIT 许可](LICENSE) 源码，并提供 [离线部署包与 Docker Compose 启动说明](docs/17-offline-deployment.md)（见 [v0.1.0 Release](https://github.com/xqh300999/Interview-Reflection-AI/releases/tag/v0.1.0)）。建议第一次阅读 [项目总结](docs/16-project-summary.md)。

## 一句话定位

把真实面试或项目答辩中的问题、追问和回答，整理成可以反思、重答和长期复习的个人问题资产。

首版聚焦：

> 帮助应届生和在校生讲清楚自己的软件项目，并应对老师、评审和面试官的追问。

## 为什么做这个项目

通用 AI 可以分析一份转写文本，但一次分析不会自动形成：

- 结构化的问题卡。
- 完整的问题与追问链。
- 可引用的回答缺口。
- 用户自己的语音反思。
- 重答前后的对比。
- 跨场次的重复弱点。

本项目要做的不是另一个 AI 面试官，而是面试和答辩之后的学习闭环。

## 当前不做

- 不做实时 AI 评审平台。
- 不做多角色评审大厅。
- 不把实际面试中的隐藏式答案生成作为核心功能。
- 不生成完美答案让用户背诵。
- 不在首版追求社交、排行榜或企业管理功能。

## 文档阅读顺序

1. `AGENTS.md`：项目工作规则和交接要求。
2. `docs/00-project-charter.md`：项目目标、范围、约束和成功标准。
3. `docs/01-project-vision-and-competition.md`：产品构想、竞品分析和完整方案。
4. `docs/02-decision-log.md`：关键决策及其原因。
5. `docs/03-context-handoff.md`：新聊天交接信息和下一步。
6. `docs/04-initial-backlog.md`：初始需求池和验收方向。
7. `docs/05-seed-sample-analysis.md`：第一份真实答辩样本分析。
8. `docs/06-question-bank-v0.1.md`：种子问题卡与分类。
9. `docs/07-requirements-baseline.md`：第一版功能需求、非功能需求和验收目标。
10. `docs/08-data-model.md`：核心数据结构、状态机、隐私约束和结构化输出协议。
11. `docs/09-api-and-ai-flow.md`：接口、异步任务、低成本 AI 流程和 ASR 修正策略。
12. `docs/10-low-fidelity-prototype.md`：页面地图、低保真线框图和主流程验收。
13. `docs/11-technical-architecture.md`：技术栈、目录结构、任务系统和开发顺序。
14. `docs/12-git-workflow.md`：本地提交、Git 身份、远程仓库和推送操作。
15. `docs/15-user-manual.md`：第一次使用与验收手册（隔离启动、逐步操作、验收清单）。
16. `docs/16-project-summary.md`：项目总结、技术边界、AI 使用说明和交付入口。
17. `docs/17-offline-deployment.md`：v0.1.0 离线部署包、Docker Compose 启停与数据清理。

## 工程规范

- [CONTRIBUTING.md](CONTRIBUTING.md)：分支、提交、PR 和隐私规范。
- [CHANGELOG.md](CHANGELOG.md)：版本变更记录。
- [LICENSE](LICENSE)：MIT 许可（覆盖本项目原创代码与文档）。
- [.gitattributes](.gitattributes)：换行和二进制文件规则。

## 当前目录（节选）

```text
软件工程-ai面试/
├─ AGENTS.md
├─ README.md
├─ docs/
│  ├─ 02-decision-log.md
│  ├─ 03-context-handoff.md
│  ├─ 08-data-model.md
│  ├─ 09-api-and-ai-flow.md
│  ├─ 12-git-workflow.md
│  └─ 13-project-status-and-roadmap.md
├─ assets/
│  ├─ demo/           # D045 合成演示视频、封面、旁白稿与素材说明
│  └─ references/
│     ├─ README.md
│     └─ private/     # 本地私有参考材料，不读取、不提交
├─ backend/           # FastAPI、SQLAlchemy 模型、Alembic、pytest
│  ├─ app/
│  ├─ alembic/
│  ├─ tests/
│  └─ runtime/        # 本地 SQLite，开发库 dev.db 不入库
├─ frontend/          # Next.js App Router
│  └─ src/
└─ infra/             # PostgreSQL、API、Web 的容器配置
```

代码已经在 `backend/` 和 `frontend/` 中实现；根目录没有另外的 `src/`、`tests/` 或 `scripts/` 计划目录。

## 软件过程

项目采用轻量 Scrum 加迭代增量方式：

- Sprint 0：立项、范围、用户、风险和需求基线。
- Sprint 1：问题卡、导入和结构化分析。
- Sprint 2：反思、重答、复习和低成本部署。
- 每个阶段记录决策、验收结果和风险变化。
- 使用 Git 管理版本，重要决策进入决策日志。

## 当前状态

项目已经完成第一份真实答辩样本分析、22 张种子问题卡、需求基线、数据模型、API 与 AI 流程、低保真原型和技术架构。

当前 Sprint 1 已建立可运行骨架：

- Next.js 前端。
- FastAPI 后端。
- 健康检查接口。
- 文字问答角色识别和预览接口。
- 复盘场次、发言、问题组、问题和回答的数据库持久化。
- MockLLM 问题组提取。
- 结构化问答记录解析和同题追问链合并。
- 无结构发言的相似去重。
- 复盘列表和问题组详情页。
- 问题组标题、问题文本和回答文本的人工编辑，显示人工修改标记。
- 整组软删除与恢复：删除需确认，原始问答和转写保留，可在已删除问题组区恢复。
- 单题软删除与恢复：删除须先删追问，恢复时先恢复父题；原始问答和转写保留，可在问题卡内恢复。
- 当前活动问题卡的 Markdown 导出：场次详情页可下载复习报告，不包含已删除内容、原始转写或内部标识。
- 单场完整 JSON 备份导出：场次详情页可下载包含原始转写、全部问题组/问题（含软删除项）、回答、复习与重答记录、模型调用统计的机器可读数据；仅允许活动场次，不含系统密钥，不应当作公开分享文本。
- 全库 JSON 备份导出：首页“数据备份”区可下载全部场次的机器可读备份，默认包含已软删除场次，也可只导出活动场次；每个场次仍保留其软删除子项，包含原始发言和模型统计，仅用于本地存档，不应当作公开分享文本。
- 待复习队列：导入即入队，可按状态与问题类型筛选、随机抽题，并标记已掌握、先跳过或重新待复习；首页显示真实待复习数量和本周已掌握数。
- 复习历史：每次成功标记已掌握、先跳过或重新待复习都会追加一条只读事件；`/review` 页显示最近记录的结果、时间、自评、题目、来源和到期快照，标记成功后同页自动刷新，不伪造 D034 之前的旧动作。
- 跨场次高频主题汇总：`/review` 页按已有意图标签聚合活动问题，默认仅显示至少出现在两个活动场次中的主题，并列出问题数和场次数；它只是标签频次，不是掌握度或弱项诊断。
- 文字重答与用户自评对比：可从复习任务进入重答工作区，保留原回答、保存多次重答，并按结论、证据、边界三维度填写自评和标记“更有帮助”；页面明确不是自动 AI 评分。
- 整场复盘软删除与恢复：首页“已删除的场次”可恢复，场次详情页可二次确认删除；只隐藏场次，不删除原始问答、转写、重答或复习状态。
- 模型调用统计（Mock/真实 LLM）：成功导入时记录提取的 token 估算或实际用量（真实调用）、耗时、估算费用和状态；场次详情展示调用记录，首页“最近场次模型调用”读取最新活动场次的真实汇总，不伪造供应商费用。
- 真实 LLM 提取（可选）：默认 `LLM_PROVIDER=mock`；本地配置百炼密钥并显式设为 `bailian` 后，场次导入通过百炼调用 `deepseek-v4.1-flash-1214`，严格校验结构化输出并记录实际 tokens、延迟和估算费用。失败返回 502 且不保存半成品；调用前硬上限由 D031 提供。
- 语音反思上传、浏览器录音与转写：每道活动问题可上传一段本地音频文件（≤10MB），或点击“开始录音”后用浏览器麦克风录制（可暂停、继续、停止转写、重录或放弃），再编辑反思文字、1–5 自评、原因和下一步；可保存或删除。浏览器录音要先授权麦克风（localhost 或 HTTPS 可用），音频只在本次请求内存中使用，不保存、不返回、不写数据库；项目负责人于 2026-12-30 口头确认已用真实物理麦克风人工实测（仓库未附原始记录），口音覆盖暂不处理。
- 单场估算预算上限：场次详情页可设置或清除调用费用上限并查看是否超出；只比较已记录调用的估算费用，不是供应商账单或硬性拦截。
- 调用前配额与估算成本硬上限：单场调用次数、单场估算费用和演示总预算达到阈值时，导入、语音转写或复盘音频分段转写返回 429，不调用上游；全库累计包含已软删除场次，成功 ASR 也计入调用次数。手动预算上限仍是观测阈值；D054 起复盘音频的 ASR 费用按用户确认的 0.00022 元/秒估算，旧题内反思未传音频时长仍记 0。
- 失败模型调用观测：进入 Provider 调用后的提取/ASR 失败写入 `ModelUsage(status="failed")`，记录任务、模型、耗时和可读错误，tokens/估算费用记 0；调用前的密钥、音频校验和预算错误不记。首页“最近模型调用失败”展示最近 5 条，尚未创建场次的导入失败以空场次显示。D032 不自动重试或预扣下一次费用；D052 起，导入表单和反思面板可对同一输入/音频手动重试，并复用 `Idempotency-Key` 防止重复调用与重复记账。
- 提取规则离线评估基线：用 3 份合成样本比较从原文到 Mock 提取的问题、追问链、回答关联、意图和严重度；评估报告与固定基线可复现，不依赖真实 LLM、私有样本或数据库。
- Docker Compose 容器链路（D035 回填）：API 入口执行 Alembic 迁移，Compose 等待 PostgreSQL 和 API 健康后启动 Web，前端 API 地址在构建期传入，构建上下文排除本地密钥与运行数据。2026-12-24 已在 WSL2 Docker Engine 29.1.3 + Compose 2.40.3+ds1 上从未改动的 HEAD 导出干净上下文，构建 API/Web 镜像并启动 PostgreSQL 16.16、API、Web 三容器，验证空卷 13 个迁移到 head、健康检查、Mock 导入、复习和文字重答；Windows 主机仍没有 Docker。2026-12-25 D050 已在隔离 WSL2 PostgreSQL 16.16 Compose 环境补验 20 并发导入/复习、API 与 Compose 重启持久化、迁移失败重试和 30 分钟 4-worker 负载，详见 docs/02 D050 与 docs/13；更大规模/多实例并发和生产容量仍未验证。
- PostgreSQL 时间戳兼容（D036）：模型中的 19 个时间列统一为带时区的 UTC，迁移在 PostgreSQL 把旧 naive 值按 UTC 转为 `timestamptz`，SQLite 跳过；已在临时 PostgreSQL 16.6 验证空库全量迁移、拟真导入与复习，修复了 D035 冒烟时 `asyncpg` 的 naive/aware 相减错误。D035 回填的 WSL2 Docker Compose 三容器链路已于 2026-12-24 验证。
- 完整 JSON 备份补全（D037）：单场和全库 JSON 的 `export_version` 升为 2，每道题新增 `reflection`（对象或 `null`）与按 `reviewed_at`/`id` 升序的 `review_events`；已软删除问题中的反思与复习历史仍保留，不导出音频本体、密钥或内部路径。
- 问题卡考察方向与严重度纠错（D038）：问题卡编辑态为每道题提供 7 个考察方向复选与 1–5 严重度选择，只提交实际变化的字段；原值保存不误标人工修改，严重度在只读卡片上直接可见。仍沿用原有 PATCH，不新增迁移或接口。
- 跨场次模型调用与估算费用总览（D039）：首页在最新场次调用卡之外新增只读总览，汇总全部已记录调用（含已软删除场次和未建场次的失败）的调用/成功/失败次数、场次数、tokens、估算费用、耗时和预算余额，并按任务类型分组；预算余额与 D031 硬上限同口径，费用不是供应商账单。
- 整场永久擦除（D040）：首页“已删除的场次”可展开永久擦除确认区，输入当前场次标题完全一致后提交，清空该场原始发言、转写、问题组、问题、回答、反思、重答、复习任务与复习事件；活动场次返回 409、未知场次 404、标题不一致 400、空白或超长标题 422。同场 `ModelUsage` 只把 `session_id` 置空并清空 `error_message`，不物理删除，以保留全库费用口径；其余场次和无场次失败记录不变。无新增表、迁移或依赖。
- 单场 JSON 备份导入（D041）：首页“数据备份”区可选择 D037 的单场 `export_version=2` JSON 文件，在浏览器本地读取并提交，生成独立可编辑的新场次（全部 ID 重新生成，保留原始文本、问题卡、反思、复习和重答历史，原场次不变）；旧版/全库格式、已删除场次、未知字段、重复编号或非法父链等均 422，不调用 LLM/ASR，也不保存原备份文件。
- 问题卡问题类型人工纠错（D042）：每张问题卡可将类型改为主问题、追问或澄清；只修改类型本身，不改父子层级、`depth`、问题序号或原文，只有真实变化才标记人工修改。复习队列的类型筛选和标签同步支持“澄清”；沿用现有 PATCH，不新增迁移或接口。
- 跨场次复习重点（D043）：`/review` 页新增只读“复习重点”卡，按已有考察方向汇总活跃复习任务的未掌握题（待复习 + 先跳过）、高严重度题、场次数和题数；按待复习压力排序，标为已掌握后同页刷新，只作为练习优先级提示，不做模型能力评分、不新增迁移或写入接口。
- 全库 JSON 备份导入（D044）：首页“数据备份”区可选择 D028/D037 生成的全库 `export_version=2` JSON，一次为其中每个场次创建独立新副本（全部 UUID 重映射，保留时间、预算、人工标记、软删状态和问题子层、反思、复习/重答历史及模型用量历史，不覆盖原数据）；整批事务提交，计数/标记/未知字段/重复编号/跨场引用等非法输入返回 422 且不留半批，空清单返回 201 和 0。前端只在浏览器本地解析，成功后显示导入与保留软删数量并刷新首页，失败保留页面；不调用 LLM/ASR，不新增表或迁移。
- 课程两周 MVP 演示视频（D045）：[3 分 55 秒、1080p、13 分镜的讲解式成片](assets/demo/d045-mvp-demo.mp4)及封面、旁白稿、素材说明已交付；覆盖首页、文字导入、场次、反思、重答与自评、复习、备份和软删等 11 个隔离实例页面状态，使用本轮合成样本、本地 Mock 和隔离 SQLite，不读取私有样本、不调用真实付费服务、不修改 `dev.db`。
- 课程两周 MVP 验收（D046）：2026-12-24 按 `docs/13-project-status-and-roadmap.md` 第 7 节九条逐项核对，文字导入、问题组/追问、问题卡编辑、语音反思、重答与自评、复习、调用与估算成本、Docker 启动、自动评估/演示视频均有可复现证据（9/9），课程 MVP 功能验收通过；真实语义质量、更广的交互式 E2E 和更大规模并发等仍是发布加固项，不是本次 blocker。真实物理麦克风与费用账单核对已由项目负责人于 2026-12-30 口头确认人工检查（口音覆盖暂不处理，仓库未附原始记录）。
- 智能评审历史记录导入（D047）：在任课教师授权范围内，通过正常登录读取已完成的“智能评审系统”历史记录，用离线转换器 `backend/app/services/review_history_import.py` 生成现有 `export_version=2` 单场备份，再经 D041 接口导入为隔离 SQLite 中的独立新副本；不新增表、迁移、API、依赖或前端，不调用真实 LLM/ASR、不改开发库。字段映射、4 条脱敏样本的聚合计数与边界见 [D047 脱敏说明](docs/14-review-history-import.md)。
- 可重复核心链路浏览器 E2E（D048）：`e2e/run.mjs` 用纯 Node 启动隔离 SQLite、临时 API/Web 和 headless Edge/CDP，以本地 Mock 串起新建复盘导入、问题卡编辑、复习标记、重答与三维对比、单题/场次删除与恢复共 10 步；不新增产品接口、迁移或依赖，不读取私有样本、不调用真实 LLM/ASR、不改 `dev.db`。10/10 通过，运行方式与覆盖边界见 [`e2e/README.md`](e2e/README.md)。
- E2E 扩展（D049）：在 D048 的 10 步上新增 5 步（共 15 步），实际点击删除并恢复已编辑的问题组，真实下载单场 JSON/Markdown 并用下载文件导入新场次，再下载并导入全库 JSON 备份；断言 API 数据、文件内容与页面状态一致。`node e2e\run.mjs` 15/15 通过，不新增接口/表/迁移/依赖，仍只用隔离 SQLite、Mock 与合成数据，不改 `dev.db`。
- PostgreSQL 并发与持久性验证（D050）：在不修改产品代码、测试和迁移的前提下，于隔离 WSL2 Ubuntu 26.04.1 / Docker Engine 29.1.3 / Compose 2.40.3+ds1 / PostgreSQL 16.16 的 `d050verify` 项目验证 20 并发 Mock 导入与复习、API 与 Compose 重启后数据保留、入口迁移失败重试和 30 分钟 4-worker 读多写少负载；27,043 次读与 66 次写全部成功，无错误。报告在 `backend/runtime/d050-*.json`，证据与边界见 docs/02 D050 和 docs/13。验证后已删除隔离容器、卷和网络，`dev.db` 未改；更大规模/多实例并发、其他 PostgreSQL 版本和生产容量仍未验证。
- 发布加固收尾（D051）：`node e2e\run.mjs` 扩展为 24 步，覆盖浏览器 fake microphone 与文件上传反思、首页调用/估算费用、预算阈值、调用摘要、1600×900 与 390×844 布局、按钮可访问名称、键盘新建、空状态和错误状态；24/24 通过。隔离 `d051verify` Docker Compose + PostgreSQL 16.16 上用本地 ASR stub 完成 API 级主链路（导入→编辑→转写/反思→重答→复习→预算/成本→导出→再导入→软删/恢复）。Docker 内未跑浏览器 E2E；模型调用失败重试与幂等随后由 D052 补齐。
- 模型调用失败后的手动重试与幂等（D052）：`POST /api/v1/sessions/import` 和 `POST /api/v1/questions/{question_id}/reflection/transcribe` 支持可选 `Idempotency-Key`；同 key + 同请求指纹成功重放原结果，不调用 Provider、不重复记账，同 key 不同请求或 pending 返回 409。每次真正尝试仍执行 D031 调用前硬上限，失败调用记 0 费用并计调用次数，失败后同 key 重试只增加 `attempt_count`。导入表单与反思面板在同一输入/音频下复用 key 并允许手动重试；新增 `idempotency_records` 表与迁移 `ccffdc0fbe4e`，不做自动重试或 pending 清理。
- 导入复盘的用户主动 AI 诊断（D053）：场次详情新增“开始 AI 诊断”，只处理该活动场次的活动问题组与问题，整场摘要、优势、优先缺口、下一步建议与逐题发现经严格来源校验后保存；首页最近复盘显示“已 AI 诊断”。诊断成功后为仍缺 `ReviewTask` 的活动问题补建复习任务，已有任务、自评、复习历史和人工修改不覆盖，软删除题不参与；不随导入自动调用。新增 `session_diagnoses` 表与迁移 `d4c7f9a1b2e3`；每次真实尝试仍执行 D031 预算前置上限，`diagnosis` usage 记录成功/失败并受可选 `Idempotency-Key` 保护；全量 142 项后端测试、25 步 E2E 通过。
- 音频复盘导入、后台转写与回放（D054）：新建复盘页提供“音频导入”，可上传一段本地长音频（≤100MB，mp3/m4a/wav/ogg/webm 等常见后缀），后端以 FFmpeg 转 16kHz 单声道 PCM WAV，按 200 秒、最多 4 段在进程内后台顺序转写（约 800 秒上限）；详情页显示转写状态/进度、完成后全文与可点击的时间片段，点击会跳到对应音频位置并高亮。原始音频保存在本机私有 `AUDIO_STORAGE_DIR`（默认 `backend/runtime/audio`，不提交），JSON 备份不含音频本体；软删除场次隐藏音频并返回 404，恢复后可见，永久擦除会删除音频文件。新增 `session_audios` 表与迁移 `e6a9c4b2d7f1`，ASR 按 0.00022 元/秒估算费用并受 D031 调用前硬上限保护；新增 7 项音频 API 测试，全量 149 项后端测试、26 步 E2E 通过。后台不是持久队列，重启恢复与取消尚未实现；转写后的 AI 审核与用户确认应用见 D055。
- 转写后的 AI 审核草稿与用户确认应用（D055）：音频转写完成后，用户可编辑转写并主动发起“AI 审核转写”。`POST /api/v1/sessions/{session_id}/audio/review` 调用当前 LLM Provider，返回 `is_reasonable`、问题清单、可编辑清洗稿和问题组草稿；草稿默认保存，**不会自动创建问题卡**。`POST .../audio/review/apply` 仅在草稿审核通过并经再次校验后，同一事务写入场次 `raw_text`/发言、问题组、问题、回答和每题初始复习任务，并把场次置为 `ready`；已有问题卡不覆盖，不自动触发 D053 诊断。`session_audios` 新增 8 个审核字段与迁移 `f8c2d4e6a1b3`（接 `e6a9c4b2d7f1`）；每次尝试受 D031 调用前硬上限保护，`ModelUsage(task_type="transcript_review")` 记录成功/失败（失败计次、估算费用 0），审核与应用均支持可选 `Idempotency-Key`。前端在音频下方展示审核编辑区、问题清单与“应用草稿到问题卡”按钮；应用后不可再次审核/应用，未应用的新审核覆盖旧草稿。新增 `test_session_audio_review_api.py` 4 项和 `test_bailian_provider.py` 4 项，全量 **157 passed, 3 warnings in 72.41s**，`ruff`、ESLint、`next build`（7 页）通过；`node e2e\run.mjs` **27/27 通过**（run `20261225170546-19672`）。默认 Mock 只验证流程，不等于真实 LLM 审核质量；未做多轮审核历史、逐条 diff、自动重试调度，真实付费 ASR/LLM 审核质量未验证。

## 演示视频

[![答辩错题本课程 MVP 演示视频封面](assets/demo/d045-mvp-cover.png)](assets/demo/d045-mvp-demo.mp4)

[播放演示视频](assets/demo/d045-mvp-demo.mp4)（3:55.09，1920×1080/30fps，H.264 + AAC） · [封面](assets/demo/d045-mvp-cover.png) · [13 段旁白稿](assets/demo/d045-demo-storyboard.json) · [素材说明](assets/demo/README.md)

这是**合成数据、本地 Mock、隔离 SQLite** 的讲解式状态走查：部分重答、反思和复习记录已预置，不是从空白开始的连续鼠标操作录播。成片已用 FFmpeg 完整解码并抽帧检查，11 张页面截图和 13 个分镜逐张查看；旁白由本地中文语音合成，未人工听审。它不能替代真实语义质量对照、真实物理麦克风录音质量评估或供应商账单；Docker 容器链路另由 D035 回填实测。详细验证与边界见 [D045 决策](docs/02-decision-log.md) 和 [交接第 32 节](docs/03-context-handoff.md#32-2026-12-24-课程两周-mvp-演示视频d045)。

## 第一次使用

第一次体验或验收，请从 [用户使用手册](docs/15-user-manual.md) 开始。它给出隔离 SQLite 启动命令、Mock LLM 下从新建复盘到复习、重答对比、导出恢复的逐步操作、预期页面结果和验收清单。文字导入、诊断和审核的 Mock 主线不需要真实 LLM，也不读取或修改 `backend/runtime/dev.db`。**Mock 不覆盖 ASR**：题内语音反思、复盘音频转写始终需要百炼密钥并会产生费用。

## 本地运行

本机 Node v26.15.1 与 `npm` 已在 PATH；Windows PowerShell 中当前未找到 `git`，本轮 Docker 验证使用 WSL Ubuntu 的 `git`（对 `/mnt/e/软件工程-ai面试` 显式设置 `safe.directory`）。已修复的 `backend/.venv` 可直接使用；精确解释器路径、命令和修复记录见 [docs/03-context-handoff.md](docs/03-context-handoff.md)。重建虚拟环境前先备份 `backend/runtime/dev.db`，不要删除或覆盖现有数据库。

后端：

```powershell
cd backend
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

没有 PostgreSQL 时，可以在本地 `backend/.env` 使用：

```text
DATABASE_URL=sqlite+aiosqlite:///./runtime/dev.db
```

### 可选：用 Docker Compose 启动

项目已有 [`infra/docker-compose.yml`](infra/docker-compose.yml)。在具备 Docker Engine 与 Compose v2 的机器上，从 `infra/` 运行：

```powershell
docker compose up --build
```

API 入口先执行 `alembic upgrade head`（默认最多重试 30 次、间隔 2 秒），迁移成功后才启动 uvicorn；Compose 等 PostgreSQL 和 API 健康后再启动 Web，Web 的 `NEXT_PUBLIC_API_URL` 在 `next build` 前通过构建参数传入。前后端 `.dockerignore` 排除 `.env*`、`*.enc` 和 `runtime`，不要提交本地密钥或运行数据库。具体命令和边界见 [`infra/README.md`](infra/README.md)。2026-12-24 已在 WSL2 Ubuntu 26.04.1 LTS 的 Docker Engine 29.1.3 + Compose 2.40.3+ds1 上完成一次三容器实测，详见 D035 回填与 `docs/13`；Windows 主机仍没有 Docker，构建使用从 HEAD 导出的 ext4 干净上下文。2026-12-25 D050 已补验并发、重启持久化、迁移失败重试和 30 分钟负载；更大规模/多实例并发与生产容量仍未验证。

如果只是在本机演示，也可以不解压源码或重新构建：下载 [v0.1.0 离线部署包](https://github.com/xqh300999/Interview-Reflection-AI/releases/tag/v0.1.0)，解压后运行包内 `start.ps1` / `start.sh`。`docker compose down` 保留数据库和复盘音频，`down -v` 会永久删除两者；只在本机回环地址演示，默认不含真实密钥。完整步骤和边界见 [离线部署说明](docs/17-offline-deployment.md)。开发/重建镜像仍用上面的源码 Compose 路径（`infra/docker-compose.yml`），开发 Compose 已为 D054 复盘音频持久挂载独立命名卷 `audio_data`。

### 可选：启用真实 LLM 提取

文字 LLM 默认使用 Mock，不要求密钥也不产生 LLM 费用；语音转写始终走百炼 ASR。真实提取的开关和模型参数在本地 `backend/.env` 设置（可参考 `backend/.env.example`；`.env` 已被忽略）：

```text
LLM_PROVIDER=bailian
LLM_MODEL=deepseek-v4.1-flash-1214
LLM_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
DASHSCOPE_API_KEY=本地密钥
LLM_INPUT_PRICE_PER_MILLION=2
LLM_OUTPUT_PRICE_PER_MILLION=8
```

密钥只放在本地环境，不要写进仓库或日志。默认超时 60 秒、最大输出 4096 tokens。真实 LLM 调用覆盖文字导入的结构化提取、用户主动诊断和转写审核；记录的是按配置单价估算的费用，不是供应商账单。调用前的配额与估算费用硬上限见下文，测试使用 Mock，不会因为本地有密钥而访问真实服务。

### 语音反思转写配置

语音反思转写复用本地 `DASHSCOPE_API_KEY`，并在 `backend/.env` 可选设置：

```text
ASR_MODEL=qwen3-asr-flash
ASR_TIMEOUT_SECONDS=90
ASR_MAX_AUDIO_BYTES=10000000
ASR_PRICE_PER_SECOND=0.00022
AUDIO_MAX_BYTES=100000000
AUDIO_CHUNK_SECONDS=200
AUDIO_MAX_CHUNKS=4
AUDIO_STORAGE_DIR=runtime/audio
```

只有用户上传反思音频或点击“开始录音”并停止转写，或提交音频复盘导入时，才会调用百炼；题内语音反思的音频仅在本次请求内存中使用，转写文本不会自动保存；D054 音频复盘会在响应后后台按段调用 ASR，并把原始音频保存在本机 `AUDIO_STORAGE_DIR` 以支持回放，JSON 备份不含音频本体，软删除隐藏、永久擦除后删除。D055 的“AI 审核转写”仅在用户点击后按当前 `LLM_PROVIDER` 调用模型（默认 Mock；改为百炼会真实计费，单次最大输出配置为 `LLM_TRANSCRIPT_REVIEW_MAX_OUTPUT_TOKENS=8192`），结果只是草稿，用户确认应用后才写入问题卡；草稿随音频行删除，JSON 导出不含审核草稿。浏览器录音需授权麦克风（localhost 或 HTTPS 可用），也可选择本地文件上传。任何密钥都不要写入文档、日志或仓库。

### 可选：配置调用前硬上限

在本地 `backend/.env` 可以覆盖以下非负阈值（默认值与用户确认的演示配置一致，不要提交 `.env`）：

```text
MAX_MODEL_CALLS_PER_SESSION=5
MAX_MODEL_COST_PER_SESSION=1
TOTAL_DEMO_BUDGET=20
```

达到阈值（`>=`）时，文字导入或语音转写返回 HTTP 429，且不调用上游 Provider。单场调用次数包含问题提取、成功转写和 D055 的转写审核（成功与失败均计入尝试次数）；全局估算费用含已软删除场次。成功 ASR 的 token 取上游 usage；D054 复盘音频按已确认的 0.00022 元/秒估算分段 ASR 费用，旧题内反思未传音频时长仍记 0。D055 审核的 tokens/估算费用按当前 LLM 配置记账，失败记 0 费用并计次。该机制不预付下一次调用，也不是供应商账单。场次详情会显示下一次调用是否允许和阻断原因，手动预算上限仍仅作观测。

前端：

```powershell
cd frontend
npm install
npm run dev
```

地址：

- Web（本地开发）: http://localhost:3000（Next.js 16 开发服务器可能拦截 `127.0.0.1` 的跨源开发资源；Docker/生产构建用 `127.0.0.1:3000` 也可以）
- API: http://127.0.0.1:8000
- API 文档: http://127.0.0.1:8000/docs

### 提取评估基线

在 `backend/` 执行：

```powershell
.\.venv\Scripts\python.exe -m app.evaluation
```

该命令运行固定的 3 样本离线提取回归，全部通过时退出码为 0；它只是 Mock 规则的回归基线，不是对真实模型或真实答辩质量的评测。只有有意更新期望或规则时才使用 `--write-baseline`，并审查生成的 `backend/evaluation/extraction_baseline.json`。

### 核心链路浏览器 E2E（D048–D055）

在项目根目录运行 `node e2e\run.mjs`。需要 `backend/.venv`、`frontend/node_modules` 和已安装的 Microsoft Edge；脚本自行启动并在结束时停止服务，每次在 Git 忽略的 `backend/runtime/e2e-runs/` 创建隔离 SQLite、执行迁移，使用 Mock 与动态端口。可通过 `E2E_PYTHON`、`E2E_BROWSER_PATH` 覆盖解释器和浏览器路径；成功时保留步骤截图、下载文件与语音/stub 证据，失败时保留错误、页面截图及前后端日志。D055 起共 27 步，覆盖首页数据区、新建/导入、问题组与问题编辑、复习与重答、删除恢复、真实下载与单场/全库导入、浏览器 fake microphone 与文件上传反思、模型调用/预算摘要、1600×900 与 390×844 布局、键盘创建、可访问名称、主动 AI 诊断，以及音频复盘文件上传、轮询转写中/完成、播放与点击时间片段，D055 再验证编辑转写并做 AI 审核、确认草稿不自动入卡后再应用。不覆盖全流程 Docker 浏览器 E2E、真实付费 AI/ASR、真实物理麦克风、并发或长时间运行。详见 [`e2e/README.md`](e2e/README.md)。PostgreSQL 16.16 上的 20 并发导入/复习、重启持久化、迁移失败重试与 30 分钟负载另由 D050 验证，见 `docs/02-decision-log.md`。

项目完成度和剩余工作见：

- [docs/13-project-status-and-roadmap.md](docs/13-project-status-and-roadmap.md)
