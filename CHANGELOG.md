# Changelog

本项目的重要变更记录在此文件中。

格式参考 Keep a Changelog，并使用语义化版本。

## [Unreleased]

### Added

- 项目章程、范围、风险和软件过程基线。
- 真实答辩样本分析。
- 22 张种子问题卡。
- 需求基线、数据模型和 API 与 AI 流程。
- 低保真页面原型。
- 技术架构和 Git 工作流。
- 建立公开 GitHub 仓库并完成首次推送。
- Sprint 1 前后端骨架、健康检查接口和文字问答预览流程。
- SQLAlchemy 会话数据模型、Alembic 迁移、MockLLM 问题提取和问题组详情页。
- 结构化问答记录解析、同一题号追问链合并和无结构发言相似去重。
- 问题组标题、问题文本和回答文本的人工编辑：原子 PATCH API、编辑标记与更新时间、补录与清空回答、前端问题卡编辑表单。
- 问题卡编辑迁移 `8d3f6a2b7c10`，以及 SQLite 旧数据升级、回滚和保留测试；现有开发库已原地升级并通过完整性检查。
- 问题组整组软删除与恢复（D017）：`QuestionGroup.deleted_at`、迁移 `b7e2c4d9a1f3`、幂等 DELETE 与 restore API、默认隐藏及 `include_deleted` 查询、前端删除确认和已删除区恢复；问题、回答和原始转写不变。
- 软删除切片的后端测试、迁移测试、隔离库真实 HTTP 验收和前端提示；该切片完成时为 29 项通过。
- 单题软删除与恢复（D018）：`Question.deleted_at`、显式 `parent_question_id` 自引用外键和迁移 `c9f4b7a2d6e1`；删除须先删活动追问、恢复须先恢复父题，单题 DELETE/restore 幂等，场次详情默认同时过滤已删除组和题，题目与问题组的更新时间及前端“已删除问题”区同步。
- 场次 Markdown 导出（D019）：只读导出当前活动的问题组与问题卡，已删除内容、原始转写与内部标识不进入正文；场次详情页提供下载链接，3 项 API 测试，全量后端 32 项通过。
- 待复习队列（D020）：新增 `ReviewTask`、唯一问题外键和迁移 `d2a7e5b91c44`，导入与旧题回填 `pending` 任务；实现带来源摘要和筛选的 `GET /api/v1/review-tasks` 以及状态/自评更新，`completed`/`skipped`/`pending` 的到期与自评规则有测试，软删除后隐藏并保留原任务。
- `/review` 页可从真实任务中筛选、随机抽题、标记已掌握/先跳过/重新待复习并提供可选 1–5 自评；首页“待复习问题”“本周已掌握”改读真实任务。全量后端 **37 passed**，前端 lint 和 build 通过。
- 文字重答与用户自评对比（D021）：新增 `RetryAnswer`、迁移 `e4b8c1d5f2a6`、工作区/创建/对比三个 API 和 `/review/[questionId]` 重答工作区；原回答不改写，多次重答独立保存，三维度自评与“更有帮助”标记由用户显式提交，并可从重答返回复习。全量后端 **40 passed**，前端 lint 和 build 通过。
- 整场复盘软删除与恢复（D022）：`DefenseSession.deleted_at`、迁移 `f5a1c3e7d9b2`、幂等 DELETE/restore API、默认隐藏与 `include_deleted` 列表、场次过期子资源统一 404；首页已删除场次区可恢复，场次详情页有删除二次确认。全量后端 **42 passed**，前端 lint 和 build 通过。
- Mock 模型调用统计（D023）：新增 `ModelUsage`、迁移 `a7c4e2f8b6d1` 和 `GET /api/v1/sessions/{session_id}/usage`；成功导入写一条 `mock-rule-v1` 提取记录（启发式 tokens、耗时和 0.000000 费用，不存正文/提示词/原始输出），场次详情与首页显示真实汇总；全量后端 **45 passed**，前端 lint/build 通过，并完成隔离库 HTTP 与 headless Edge 渲染检查。
- 单场完整 JSON 数据导出（D024）：在现有场次导出端点上支持 `format=json`，包含原始文本、组织化转写、全部问题组/问题（含软删除项的 `deleted_at`）、回答、复习任务、重答与三维度自评、Mock 调用统计；只允许活动场次，按显式字段白名单序列化且不含密钥或本机路径，Markdown 行为不变。场次详情页新增“导出 JSON 备份”并说明两种格式的范围；新增/更新导出测试共 5 项，全量后端 **47 passed**，前端 lint/build 通过。
- 提取规则离线评估基线（D025）：新增 3 份去标识化合成评估样本、`python -m app.evaluation` 入口、确定性指标报告及固定基线 JSON；覆盖问题召回/精确率、追问链、回答关联、意图和严重度，并修正 `数据库` 被误判为证据的规则、加入回归测试。新增 5 项评估测试和 1 项提取器回归测试，全量后端 **53 passed**，`ruff`、前端 lint/build 通过；不新增模型、迁移或 API。
- 跨场次高频主题汇总（D026）：新增只读 `GET /api/v1/review/topics`、响应 schema、聚合服务和 `/review` 页主题列表；只统计活动场次、问题组和问题下的 `intent_codes`，同题每个代码计一次，默认 `min_sessions=2`、`limit=6`，返回问题数、场次数并附非掌握度诊断说明。新增 2 项后端测试，全量后端 **55 passed**，`ruff`、前端 lint/build 通过，真实开发库只读查询和 headless Edge 渲染断言通过；不新增模型、迁移或依赖。
- 单场估算预算上限（D027）：新增 `DefenseSession.budget_limit`、迁移 `1d6e97460f73` 和 `PUT /api/v1/sessions/{session_id}/usage/budget`，可设置或清除预算并返回严格大于阈值的 `budget_exceeded`；场次详情页新增预算表单。仍只使用 Mock 估算费用，不是供应商账单，不做调用前硬性拦截。全量后端 **57 passed**，`ruff`、前端 lint/build、隔离库 HTTP 和 headless Edge DOM 断言通过。
- 全库只读 JSON 备份导出（D028）：新增 `GET /api/v1/export`，默认包含全部场次和已软删除场次，可传 `include_deleted=false` 只导活动场次；复用单场 JSON 的字段白名单，每个场次仍保留已软删除子项。首页“数据备份”区提供两个下载链接，并说明备份包含原始发言与已删除内容、仅用于本地存档。新增 4 项后端测试，全量后端 **61 passed**，`ruff`、前端 lint/build、开发库只读 HTTP 与首页 HTML 检查通过；不新增模型、迁移或依赖。
- 真实 LLM 结构化提取与用量（D029）：新增百炼 Provider、`LLM_PROVIDER` 开关、严格输出/来源校验和 502 失败语义；默认 Mock。真实导入记录实际 tokens、provider、模型、延迟和按本地单价估算的费用，并新增 7 项 Provider/路由测试。真实合成文字与隔离 SQLite HTTP 验收通过，全量后端 **68 passed**，`ruff`、前端 lint/build 通过；本轮共 5 次成功调用，估算约 0.009472 元，未写开发库；不新增模型或迁移。
- 语音反思上传与百炼 ASR 转写（D030）：新增 `Reflection`、唯一问题外键和迁移 `b97021ef319e`；每道活动问题可上传音频（≤10MB）转写为可编辑反思文字，并保存 1–5 自评、原因、下一步或删除。音频只在请求内存中使用，不保存；前端问题卡内新增反思表单。新增 `test_asr_provider.py` 4 项、`test_reflections_api.py` 4 项，真实合成音频经隔离 SQLite HTTP 路径转写成功（1032ms），全量后端 **76 passed**，`ruff`、前端 lint/build 通过；未实现浏览器麦克风直录、音频回放或 ASR 费用。
- 调用前配额与估算成本硬上限（D031）：为 `MAX_MODEL_CALLS_PER_SESSION=5`、`MAX_MODEL_COST_PER_SESSION=1`、`TOTAL_DEMO_BUDGET=20` 接入真正的调用前检查。导入在问题提取前检查全库估算费用，语音转写在 ASR 前检查本场次数、本场费用和全库费用；达到阈值返回 429 且不调用 Provider，全库统计包含已软删除场次，手动预算上限仍是观测阈值。成功 ASR 记录 `asr_transcription` 用量（token 取上游，费用暂记 0），usage 响应新增六个硬上限/下一次调用字段并在场次详情展示。新增 6 项预算 API 测试并补充 ASR token 断言，全量后端 **82 passed**，`ruff`、前端 lint/build 通过；未新增迁移，未做独立 HTTP 预览或浏览器点击。
- 失败模型调用观测（D032）：`ModelUsage.session_id` 改为可空，迁移 `d59b07b94084`；进入 Provider 调用后的提取/ASR 失败写入 `status="failed"` 的调用记录（tokens/费用为 0，不保存原始内容或密钥），调用前错误不记录。新增只读 `GET /api/v1/model-usage/failures?limit=5` 与首页“最近模型调用失败”面板；ASR 失败还关联当前场次。新增 3 项失败观测 API 测试和迁移升降级断言，更新预算测试。全量后端 **86 passed, 3 warnings in 16.41s**，`ruff`、前端 ESLint/build 通过；开发库备份后从 `b97021ef319e` 升级到 `d59b07b94084`，数据计数不变。未做独立 HTTP 预览、交互式浏览器点击或真实账单对账。
- 浏览器端语音反思录音（D033）：在现有反思面板中增加浏览器麦克风录音，支持用户点击后授权、计时、暂停、继续、停止转写、重录和放弃，并保留本地音频上传与现有转写接口；录音只在内存中使用，不新增后端表、字段、迁移或 API。后端全量 **86 passed, 3 warnings**，`ruff`、前端 ESLint/build 通过；在隔离数据库用 headless Edge + fake media device 验证录音状态机、仅停止后 1 次 multipart 上传、转写填充和权限拒绝路径。未测试真实物理麦克风录音质量或调用真实 ASR。
- 复习历史（D034）：新增只追加 `ReviewEvent`、迁移 `f7dc23021300` 和只读 `GET /api/v1/review/history?limit=20`；每次成功标记已掌握/先跳过/重新待复习写一条当次结果、自评、到期和间隔快照，`/review` 页显示最近记录并在标记后同页自动刷新。历史只从 D034 起记，不伪造旧动作，软删除父级会隐藏，恢复后仍可见。后端全量 **89 passed, 3 warnings in 19.44s**，`ruff`、前端 ESLint/build 通过；隔离 SQLite + headless Edge/CDP 点击验证历史从空变 1 条且未整页刷新；开发库备份后升级到 `f7dc23021300`，原有数据计数不变。未做历史分页、导出、删除或并发验证。
- Docker 启动路径加固（D035）：后端镜像补齐 Alembic 配置、迁移和入口脚本，入口在启动 uvicorn 前执行 `alembic upgrade head` 并有有界重试；Compose 等 PostgreSQL 和 API 健康后再启动 Web，前端构建期注入 `NEXT_PUBLIC_API_URL`，前后端构建上下文排除 `.env*`、`*.enc` 和 `runtime`。新增 4 项部署契约测试；后端全量 **93 passed, 3 warnings in 26.50s**，`ruff`、ESLint/build 通过；在隔离 SQLite 空库用真实 Alembic 入口验证迁移并执行命令成功。本机无 Docker 引擎，未验证镜像构建、容器启动或 PostgreSQL；开发库未改动。功能提交 `8bbedde`。
- PostgreSQL 时间戳兼容修复（D036）：19 个模型时间列统一显式声明 `DateTime(timezone=True)`；迁移 `2f8937f32558` 在 PostgreSQL 将旧 `timestamp without time zone` 按 UTC 转为 `timestamp with time zone`，降级反向转回 UTC naive，SQLite 上跳过。修复 D035 临时 PostgreSQL 16.6 导入时 `asyncpg` 报的 naive/aware 相减 500。后端全量 **94 passed, 3 warnings in 29.06s**，`ruff`、ESLint/build 通过；临时 PostgreSQL 16.6 从空库完成 13 个迁移到 head，验证 19 列带时区、mock 导入 201、复习 200 及降级/升级的 UTC 转换；未改开发库，未验证 Docker 容器、并发或真实 LLM/ASR，功能提交 `0f02ad8`。
- 完整 JSON 导出补全（D037）：单场与全库 JSON 的 `export_version` 升为 2，每道题新增 `reflection`（对象或 `null`）与 `review_events`（按 `reviewed_at`、`id` 升序），已软删除问题仍保留反思和复习历史；`_session_full_export_load_options` 增加两处 `selectinload`，无新表、迁移或接口。扩充既有单场/全库导出测试，覆盖完整字段、排序、软删除可见性与版本 2；后端全量 **94 passed, 3 warnings in 20.32s**，`ruff`、前端 ESLint/build 通过。未改开发库、未调用真实 LLM/ASR、未读取私有样本，未做导出导入恢复。功能提交 `632a7d2`。
- 问题卡考察方向与严重度纠错（D038）：扩展现有 `PATCH /api/v1/question-groups/{group_id}`，支持可选 `intent_codes`（非空、去重、7 个允许代码）与 `severity`（1–5 整数）；仅真实变化写库并置 `is_user_edited=True`，原值保存不误标。问题卡编辑态增加考察方向复选与严重度下拉，只读态展示严重度；无新表、迁移或接口。新增 2 项 API 测试（问题卡 API 测试共 9 项），后端全量 **96 passed, 3 warnings in 31.91s**，`ruff`、前端 ESLint/build 通过；隔离 SQLite + headless Edge/CDP 实际点击保存并刷新，验证考察方向、严重度与人工修改标记。未改开发库、未调用真实 LLM/ASR、未读取私有样本。功能提交 `e103352`。
- 跨场次模型调用与估算费用总览（D039）：新增只读 `GET /api/v1/model-usage/summary`，聚合全部 `ModelUsage`（含已软删除场次、失败调用和空场次失败），返回累计调用/成功/失败次数、场次数、tokens、估算费用、耗时、预算余额及按任务类型分组；首页新增总览卡片与进度条，单场摘要、失败面板和预算拦截不变。无新表、迁移或查询参数；新增 3 项 summary 测试，全量 **99 passed, 3 warnings in 20.78s**，`ruff`、前端 ESLint/build 通过；隔离 SQLite + Mock 的 HTTP 与 headless Edge DOM 断言通过，不是完整点击 E2E。未改开发库、未调用真实 LLM/ASR、未读取私有样本。功能提交 `9d58b03`。
- 整场永久擦除（D040）：新增 `POST /api/v1/sessions/{session_id}/purge`，仅允许已软删除场次且要求请求体 `confirm_title` 与当前标题完全一致；活动场次 409、未知场次 404、标题不一致 400、缺少/空白/超长标题 422。成功清理原始发言、转写、问题组、问题、回答、反思、重答、复习任务和复习事件（含已软删除子项），并把同场 `ModelUsage.session_id` 置空、清空 `error_message` 以保留全库费用口径；首页“已删除的场次”增加二次确认区和标题输入。无新表、迁移或依赖；新增 2 项 API 测试，后端全量 **101 passed, 3 warnings in 21.92s**，`ruff`、前端 ESLint/build 通过；隔离 SQLite + headless Edge/CDP 验证确认区、错标题禁用、原标题提交、行消失、`GET`/restore 404 与刷新后不可见。未改开发库、未调用真实 LLM/ASR、未读取私有样本。功能提交 `ad7728d`。
- 单场 JSON 备份导入（D041）：新增 `POST /api/v1/sessions/import-backup`，接收 `export_version=2` 的单场完整导出并创建独立新副本；逐层生成新 UUID 并重映射关联引用，不覆盖原场次、不调用 LLM/ASR。保留文本、人工修订标记、时间戳、预算、软删标记、反思、复习/重答历史与模型用量；未知字段、旧版/全库格式、已软删除场次、重复编号/ID、悬空/成环父链等返回 422 并回滚。首页“数据备份”区新增单文件 JSON 选择器，成功后显示新场次链接并刷新首页数据。无新表、迁移或依赖；新增 2 项 API 测试，后端全量 **103 passed, 3 warnings in 22.05s**，`ruff`、前端 ESLint/build 通过；隔离 SQLite HTTP 和 headless Edge/CDP 文件选择验证通过。未改开发库、未读取私有样本。功能提交 `a1b80c7`。
- 问题卡问题类型人工纠错（D042）：扩展 `PATCH /api/v1/question-groups/{group_id}`，问题卡更新项支持可选 `question_type`（`main` / `follow_up` / `clarification`），仅真实变化才更新该题、置 `is_user_edited=True`，不改变父子层级、`depth`、问题序号或原文；未知值/空白返回 422。`GET /api/v1/review-tasks?question_type=clarification` 与前端问题卡下拉、只读类型标签、复习队列筛选/标签同步支持澄清。无新表、迁移或接口；新增问题类型 PATCH/筛选与 no-op 测试，问题卡 API 共 10 项通过；后端全量 **104 passed, 3 warnings in 22.82s**，`ruff`、前端 ESLint/build 通过；隔离 SQLite + headless Edge/CDP 实际点击保存并刷新，复习筛选只显示澄清任务。未改开发库、未调用真实 LLM/ASR、未读取私有样本。功能提交 `78018e2`。
- 跨场次复习重点聚合（D043）：新增只读 `GET /api/v1/review/focus?limit=5`（1–20），按活跃任务和 `intent_codes` 聚合未掌握数（pending + skipped）、高严重度未掌握数、场次数、待复习数、跳过数和已完成数；只返回存在未掌握题的方向并按未掌握压力排序。`/review` 新增“复习重点”卡，标记已掌握后同页刷新重点、主题、队列与历史。无新表、迁移或依赖；新增 2 项 API 测试，后端全量 **106 passed, 3 warnings in 23.43s**，`ruff`、前端 ESLint/build 通过；隔离 SQLite + headless Edge/CDP 验证 79→78 未掌握、55→54 高严重度及整页刷新一致。未改开发库、未调用真实 LLM/ASR、未读取私有样本。功能提交 `2f3470c`。
- 全库 JSON 备份导入为独立新副本（D044）：新增 `POST /api/v1/export/import`（201），仅接收 `export_version=2` 全库备份（`exported_at` 可省略、`includes_deleted_sessions`、`session_count`、`sessions[]`）；每条场次复用 D041 的 `SessionBackupRecord`，全量生成新 UUID 并重映射父引用，保留人工标记、时间、预算、软删场次/子层、反思、复习历史、重答和模型用量历史，不覆盖、不合并、不自动恢复，不调用 LLM/ASR。未知字段、旧版/单场格式、计数不符、源 ID 重复、软删标记矛盾、重复编号/ID、悬空/成环父链、跨场引用均 422 整批无写入；先完整构造再一次提交，写入/提交异常全部回滚，空清单返回 0。首页新增独立“导入全库 JSON 备份”入口，浏览器本地解析，成功显示导入及保留已删除数量并刷新最近场次、已删除区、复习数字与模型总览；失败保留页面并重置文件输入。无新表、字段、迁移或依赖；新增 `test_library_backup_import_api.py` 5 项，后端全量 **111 passed, 3 warnings in 24.44s**，`ruff`、前端 ESLint/build 通过；隔离 SQLite 上以 `LLM_PROVIDER=mock` 和 headless Edge/CDP 文件选择导入 2 场（1 活跃、1 已删），验证总场次 2→4、题 79→158、转写 218→436、反思 1→2、复习任务 79→158、整页刷新后保持、旧场不变与源/副本 UUID 不相交。未改开发库、未读取私有样本。功能与测试提交 `66ba834`。
- 课程两周 MVP 演示视频（D045）：新增 `assets/demo/d045-mvp-demo.mp4`（3:55.09、1920×1080/30fps、H.264 High/yuv420p + AAC LC 单声道 48kHz、17,856,225 字节）、封面、13 段旁白稿和素材说明；11 个页面状态采集自隔离 SQLite 上的实际 Next.js 页面，覆盖首页、文字导入、场次、反思、重答与自评、复习和备份，部分学习状态预置，是合成数据、本地 Mock 的讲解式状态走查，不是连续鼠标操作录播。产物经 FFmpeg 全解码退出码 0、`volumedetect` 平均 -25.7 dB/峰值 -1.5 dB、抽 4 帧、逐张查看 11 截图和 13 分镜；封面 173,610 字节，旁白未人工听审。切片开始后端全量 **111 passed, 3 warnings in 34.96s**、`ruff` 通过（本轮不改后端/测试）；前端只修首页“最近复盘”空态文案，ESLint/build 通过（Next.js 16.4.6，7 页）；文档同步前最终复跑为 **111 passed, 3 warnings in 23.62s**，Ruff、ESLint、Next build 均再次通过。Pillow 13.0.0 与 imageio-ffmpeg 0.8.2 仅在本地 `.venv` 用于制作，未加入应用依赖；未改开发库、未调用真实 LLM/ASR、未读取私有样本、未 push。素材与文案提交 `eecbe2a`（5 files changed, 129 insertions(+), 1 deletion(-)）。
- Docker Compose 容器链路实测（D035 回填）：在 WSL2 Ubuntu 26.04.1 LTS 内安装 Docker Engine 29.1.3 与 Compose 2.40.3+ds1（Windows 主机仍没有 Docker）。用 `git archive HEAD` 将干净提交 `874a796` 导出到 ext4 的 `/tmp/d035-verify-context` 后构建 API（306 MB，Python 3.13-slim）和 Web（1.52 GB，Node 24-alpine）镜像；`docker compose -p d035verify up -d --wait --wait-timeout 240` 后 PostgreSQL 16.16、API、Web 三容器健康。空卷通过真实入口执行 13 个 Alembic 迁移到 `2f8937f32558 (head)`，健康检查与首页 200；Mock 导入 1 场/4 组/7 题/14 转写返回 201，首题复习与文字重答 200，数据库为 7 条复习任务、1 条复习事件、1 条重答、1 条 `ModelUsage`（702/1102 tokens、0.000000 费用），无真实 LLM/ASR 调用；headless Edge 首页确认导入场次与调用数字。后端复跑 **111 passed, 3 warnings in 27.13s**，Ruff、ESLint、Next build（7 页）通过；开发库未改，`down -v` 后容器/项目卷/网络已清理。直接构建 E: 目录时旧 `.pytest_cache` 的 Windows ACL 导致 BuildKit `xattr` 失败，导出干净上下文并配置 WSL Docker daemon 镜像源后成功；并发、长时间运行、迁移失败重试未验证，`npm ci` 报现有锁文件 2 个漏洞（1 low、1 critical）本轮未处理。未读取私有样本、未 push。

- 课程两周 MVP 验收（D046）：按 `docs/13-project-status-and-roadmap.md` 第 7 节九条逐项核对，D020–D045 的功能与 Docker/演示证据全部具备，课程两周 MVP 功能验收通过（9/9）；真实 AI 语义质量、真实物理麦克风、供应商账单/ASR 单价、完整交互 E2E、并发/长跑与迁移失败重试仍明确列为发布加固项，不据 D046 宣称已验证。

- 智能评审历史记录读取与导入（D047）：新增离线转换器 `backend/app/services/review_history_import.py` 与 17 项合成测试，将任课教师授权范围内正常登录读取的外部已完成记录详情转换为现有 `export_version=2` 单场备份，并复用 D041 导入为独立新副本。处理 `session.id` 与 `session_id` 短码差异、列表计数与详情不一致、未回答问题等；`aiReviews` 与源评分不导入；不新增表、迁移、API、依赖或前端，不调用真实 LLM/ASR。4 条隔离库验证合计 438 转写、70 组、123 题、110 答、13 未答、0 未匹配；后端全量 **128 passed, 2 warnings in 38.36s**（文档同步后复跑 **128 passed, 2 warnings in 31.99s**），`ruff check app tests alembic` 通过，未改开发库、未 push。脱敏说明见 `docs/14-review-history-import.md`。
- 可重复核心链路浏览器 E2E（D048）：新增 `e2e/run.mjs` 与 `e2e/lib/`、`e2e/README.md`，用纯 Node 和 headless Edge/CDP 启动隔离 SQLite、临时 API/Web 与 Mock，串起新建复盘导入、问题卡编辑、复习标记、重答与三维对比、单题/场次删除与恢复共 10 步；不新增产品接口、迁移或依赖，不读取私有样本、不调用真实 LLM/ASR、不改 `dev.db`。失败时保留截图和前后端日志，成功后保留 5 张关键截图。`node e2e\run.mjs` **10/10 通过**，`node --check` 通过；最终复跑后端全量 **128 passed, 2 warnings in 27.35s**，`ruff check app tests alembic` 通过，前端 ESLint 无输出、`next build` 成功（Next.js 16.4.6，7 页）；本轮未改后端/前端应用代码，未引入 Playwright/Puppeteer/npm install。
- E2E 扩展（D049）：在 D048 的 10 步上新增 5 步，共 15 步：删除并恢复已编辑的问题组、实际下载单场 JSON/Markdown 并导入下载的 JSON 为新场次、实际下载全库 JSON 并导入下载文件为新副本。`e2e/run.mjs` 增加真实下载目录与下载文件断言，`e2e/lib/cdp.mjs` 在文件输入上补触发 React `change`；不新增产品接口、表、迁移、依赖或应用代码。`node e2e\run.mjs` **15/15 通过**，成功产物含 10 张步骤截图与 3 个下载文件；`node --check` 通过，后端全量 **128 passed, 3 warnings in 27.94s**、`ruff check app tests alembic` 通过，前端 ESLint 无输出、`next build` 成功（Next.js 16.4.6，7 页）。未改开发库、未调用真实 LLM/ASR、未读取私有样本、未 push。
- PostgreSQL 并发、重启持久化、迁移失败重试与 30 分钟负载（D050）：在不改产品代码、测试、迁移和依赖的前提下，于隔离 WSL2 Ubuntu 26.04.1 / Docker Engine 29.1.3 / Compose 2.40.3+ds1 / PostgreSQL 16.16 项目 `d050verify` 实测。20 并发导入（136.1ms）与 20 并发复习（106.8ms）全部成功，计数均为 21；API 重启及保留卷的 `down`→`up` 后数据保持，去除 `exported_at` 的导出哈希均为 `05ae1ed90e04a2674ca71242a025ddb2ff105c7fcc35b03bac819d2700bc23d0`；入口注入临时坏迁移时重试 2 次后退出 1，回滚后版本 `2f8937f32558` 且临时表未残留，移走后入口正常；30 分钟 4-worker 负载共 27,043 次读与 66 次写请求全部成功，无错误，sessions/review_tasks/calls 21→54，读 P95 23.1–36.8ms、导入 P95 43.1ms。验证后已删除隔离容器、卷和网络；`dev.db` 哈希未变。更大规模/多实例并发、其他 PostgreSQL 版本和生产容量仍未验证。

- 发布加固收尾（D051，2026-12-25）：`e2e/run.mjs` 扩展到 24 步，覆盖浏览器 fake microphone 与音频上传反思、本地 ASR stub、首页模型调用/估算费用、预算阈值、单场调用摘要、1600×900 与 390×844 布局、按钮可访问名称、键盘新建、空状态和错误状态；`node e2e\run.mjs` 24/24 通过。修复 390×844 首页卡片横向溢出（`min-w-0`/`break-words`），关闭开发指示器；后端 **128 passed, 3 warnings in 37.81s**，`ruff check app tests alembic`、前端 ESLint、`next build` 通过。隔离 `d051verify` Docker Compose + PostgreSQL 16.16 上用本地 ASR stub 完成 API 级主链路（备份导入→编辑→转写/反思→重答→复习→预算/成本→导出→再导入→软删/恢复），未改 `dev.db`、未调用真实 LLM/ASR、未 push。Docker 内未跑浏览器 E2E；模型调用失败重试与幂等的最小安全方案未实现，保留为未决发布加固项。
- 模型调用失败后的手动重试与幂等（D052）：`POST /api/v1/sessions/import` 与 `POST /api/v1/questions/{question_id}/reflection/transcribe` 支持可选 `Idempotency-Key`（去空白后 1–200 字符、不得含空白），按操作作用域 + key 唯一；同 key + 同请求指纹的成功请求重放原响应，不调用 Provider、不重复扣预算，同 key 不同请求或 pending 返回 409。每次真实尝试仍先通过 D031 调用前硬上限，失败写 0 费用但计调用次数的 `ModelUsage`，失败后同 key 重试只增加 `attempt_count`；成功在事务中同时写调用记录与结果。新增 `idempotency_records` 表、迁移 `ccffdc0fbe4e` 和 `backend/app/services/idempotency.py`，导入表单与反思面板在同一输入/音频下复用 key 并允许手动重试。后端全量 **134 passed, 3 warnings**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 页）；隔离 SQLite + Mock/ASR stub 的 `node e2e\run.mjs` **24/24 通过**（未新增失败重试 E2E）。隔离 `d052verify` Docker Compose + PostgreSQL 16.16 API 全链路通过，导入与转写各重放一次且 upstream 调用数保持 1，同 key 不同请求 409，报告 `backend/runtime/d052-docker-fullchain-report.json`。未改 `dev.db`、未调用真实 LLM/ASR、未读取私有样本、未 push；代码提交 `4bfc292`。

- 导入复盘的用户主动 AI 诊断（D053）：新增 `POST /api/v1/sessions/{session_id}/diagnose`（200，可选 `Idempotency-Key`，作用域 `session_diagnosis`），只由用户主动触发，只读取活动场次的活动问题组与问题；Model/百炼 Provider 返回整场摘要、strengths、priority_gaps、next_actions 与逐题 `question_findings`，服务端严格校对问题引用、字段和长度。新增 `session_diagnoses` 表与迁移 `d4c7f9a1b2e3`，每场保存最新一份诊断；诊断成功与为缺失 `ReviewTask` 的活动问题补建任务同事务提交，不覆盖已有任务、自评、复习历史或人工修改，软删除题不参与。每次真实尝试前执行 D031 硬上限并写 `diagnosis` 的 `ModelUsage`（失败为 0 tokens/0 估算费用但计次）；同 key 成功重放/不同场次冲突 409，失败重试重新通过上限。首页最近复盘显示“已 AI 诊断”，场次详情可主动点击并查看整场和逐题发现；后端新增 8 项测试，全量 **142 passed, 3 warnings in 35.28s**，`ruff`、ESLint、`next build`（Next.js 16.4.6，7 页）通过；`node e2e\run.mjs` **25/25 通过**（run `20261225152954-35928`，新增诊断步骤）；文档同步后最终复跑 **142 passed, 3 warnings in 38.51s**，`ruff`、ESLint、`next build` 和 `node e2e\run.mjs` **25/25 通过**（run `20261225153902-36920`）；未改 `dev.db`、未调用真实付费 LLM/ASR、未读取私有样本、未 push。

- 新增 [“答辩错题本：第一次使用与验收手册”](docs/15-user-manual.md)，面向首次使用者和验收人员：给出隔离 `manual-demo.db` 的本地启动命令、Mock LLM 零费用主线、文字反思、重答与三维自评、复习状态与历史、调用与估算、导出/软删除/恢复的逐步操作及预期结果；附语音转写的真实费用边界、可选 WSL2 Docker 启动、重置命令和常见问题。已在隔离 `manual-demo.db` 验证迁移、真实启动和 Mock 文字导入；README 增加入口，并把本地开发地址改为 `http://localhost:3000`（Next.js 16 开发服务器可能拦截 `127.0.0.1` 的跨源资源请求）；不修改产品代码。

### Changed

- 以 `E:\软件工程-ai面试` 和当前 `feat/project-scaffold` 分支为准，修正 README、AGENTS、上下文交接和 Git 工作流中的旧路径、Sprint 0 阶段描述与计划目录。
- 同步数据模型、API 流程、项目状态路线图与交接文档；问题卡编辑、整组/单题/整场软删除与恢复、活动问题卡 Markdown/完整 JSON 导出、全库只读 JSON 备份、单场备份导入、全库 JSON 备份导入为独立新副本、待复习队列最小版、文字重答与用户自评对比、Mock/真实 LLM 调用统计、提取规则离线评估基线、跨场次高频主题汇总、单场估算预算上限、真实 LLM 结构化提取、语音反思上传/ASR 转写、调用前配额/估算成本硬上限、失败模型调用观测、浏览器端麦克风录音/暂停重录、复习历史、Docker 启动路径加固、PostgreSQL 时间戳兼容修复、完整 JSON 导出补全、问题卡考察方向与严重度纠错、问题卡问题类型人工纠错、跨场次模型调用与估算费用总览、整场永久擦除、跨场次复习重点聚合、可重复核心链路浏览器 E2E 和 15 步扩展 E2E 已闭环，课程两周 MVP 演示视频（D045）已交付，D035 的 Docker Compose 容器链路也已实测并回填；2026-12-24 已按 docs/13 第 7 节九条通过课程两周 MVP 功能验收（D046）。D050 已补验 PostgreSQL 16.16 并发、重启持久化、迁移失败重试和 30 分钟负载。保留期、覆盖/合并式还原、导入历史、自动语义对比、语音重答、真实账单对账、真实物理麦克风录音质量评估、真实 AI 质量评估、更大规模/多实例并发和其他 PostgreSQL 版本等仍待后续发布加固，不属于本次课程 MVP 的 blocker。
- 2026-12-25 发布加固继续完成 D051（24 步 E2E、隔离 Docker/PostgreSQL API 主链路）、D052（导入与语音转写失败后的手动重试与幂等）和 D053（活动场次主动 AI 诊断、已诊断标记与复习任务补齐）；D052 的幂等记录按请求指纹区分、以同 key 重放结果，不新增自动重试、pending 租约或清理任务；D053 不自动在导入后运行诊断。

### Security

- 原始答辩记录和老师平台截图放入私有目录并排除出 Git。
- 整场软删除只影响场次可见性，不清理原始文本、转写、重答或复习证据，不等同于隐私意义上的彻底擦除；D040 只支持人工确认后擦除已软删除整场的数据，保留期和自动清理尚未实现。擦除会清空该场所有子记录，ModelUsage 费用元数据保留且 session_id/error_message 置空。
- 单场 JSON 备份按设计包含原始转写、软删除内容和学习记录；它是本地备份载体，不应公开分享或上传到演示仓库。
- 全库 JSON 备份同样包含原始转写、已软删除场次/子项和学习记录；默认打包全部场次，不包含系统密钥或本机路径，应作为本地私有备份保存在可信位置。
- 语音反思音频只在转写请求的内存中使用，不写入 `dev.db` 或对象存储；反思表不保存音频引用/Base64。上传大小受 10MB 上限约束，失败响应不包含音频内容。该措施不是对供应商侧日志保留的保证。
- D035 的前后端构建上下文排除 `.env`、`.env.*`（保留 `.env.example`）、`*.enc` 和 `runtime`；镜像不打包本地密钥或运行数据库。
- D047 外部智能评审历史导入只在任课教师授权范围内用正常登录读取并跳过被回收账号；外部原始详情、Cookie、备份和隔离库仅存 Git 忽略的 `backend/runtime/history-import-private/`，文档与测试只用字段名、聚合计数和合成夹具。转换与导入不联网、不调用真实 LLM/ASR，不改开发库，不补录 `aiReviews` 或源评分。
- D048 浏览器 E2E 只用仓库内合成问答与本地 Mock，在 Git 忽略的 `backend/runtime/e2e-runs/` 创建隔离 SQLite；不读取私有样本，不调用真实 LLM/ASR，不改 `dev.db`，失败产物也可能包含页面状态，应按本地调试材料保管、不要提交。
- D049 的下载文件与页面截图同样只落在已忽略的 `backend/runtime/e2e-runs/`，测试只用合成备份；实际下载文件不包含系统密钥或本机路径，仍不应公开。
- D050 只在隔离 WSL2 Docker Compose 项目 `d050verify` 与隔离数据卷中运行合成验证，不连接 `backend/runtime/dev.db`，不读取私有样本，不调用真实 LLM/ASR，不 push；验证后已删除容器、项目卷与网络，报告写入已忽略的 `backend/runtime/d050-*.json`。
- D051 的 Docker/PostgreSQL 主链路使用隔离 `d051verify` 数据卷和本地 ASR stub，未调用真实付费 ASR；24 步浏览器 E2E 仍只用隔离 SQLite/Mock 与合成数据，产物留在已忽略的 `backend/runtime/e2e-runs/`。收尾后已停止隔离容器、WSL 保活与本地 stub。
- D052 的幂等记录保存请求指纹、状态、尝试次数和成功响应（反思转写结果可能包含转写文本），不保存音频本体、密钥或原始上传文件；记录应按复盘内容保护。幂等键不等于授权，未提供 key 时保持 D032 的行为；未实现自动重试或 pending 记录清理。
- D053 的诊断记录保存场次摘要、字段级逐题发现（含题面文本）与用量，不保存模型原始提示或完整响应，也不保存音频、密钥；软删除场次/题不参与诊断，整场永久擦除会清理诊断，随本地 SQLite 数据的备份与删除边界处理。

## 版本规划

- `v0.1.0`：文字导入、问题组提取、问题卡展示。
- `v0.2.0`：语音反思、重答和复习。
- `v0.3.0`：录音上传、异步 ASR 和局部修正建议。
