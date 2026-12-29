# 决策日志

本文件记录会影响产品方向、范围、架构、成本或交付方式的关键决策。

## 决策格式

- 编号
- 日期
- 状态：提议、接受、替代、废弃
- 决策
- 原因
- 影响

## D001：复盘作为核心，现场辅助后置

- 日期：2026-11-17
- 状态：接受
- 决策：首版以事后复盘为核心，模拟实时提示作为后续增强，实际面试现场辅助不作为核心。
- 原因：
  - 实时辅助涉及面试规则、隐私和伦理风险。
  - 单人两周同时完成实时链路和复盘闭环风险过高。
  - 复盘和重答更符合学习产品价值。
- 影响：
  - 首版重点建设问题卡、追问链、语音反思和重答。
  - 不建设隐藏式答案生成器。

## D002：首版用户聚焦学生项目答辩

- 日期：2026-11-17
- 状态：接受
- 决策：首版服务于应届生和在校生讲清楚自己的软件项目，而不是泛化到所有面试类型。
- 原因：
  - 开发者本人就是目标用户，便于获得真实样本。
  - 软件项目答辩问题类型稳定，便于设计分类和评估。
  - 后续可以自然扩展到研发岗位面试。
- 影响：
  - 首版问题分类围绕需求、技术选择、架构、贡献、测试、成本、风险和反思设计。
  - 不在首版同时支持销售、管理、艺术等场景。

## D003：单人开发和两周 MVP

- 日期：2026-11-17
- 状态：接受
- 决策：按单人开发约束规划，只交付一条完整主流程。
- 原因：
  - 没有并行开发人力。
  - 实时、多角色、社交和复杂后台会稀释核心价值。
- 影响：
  - 首版不建设实时 AI 评审和复杂后台。
  - 功能优先级以问题卡和复习闭环为准。

## D004：低成本优先的 AI 架构

- 日期：2026-11-17
- 状态：接受
- 决策：优先采用异步批处理、结构化存储、小模型分类、缓存和可选本地模型。
- 原因：
  - 产品需要长期使用，持续实时大模型调用成本过高。
  - 单场复盘只处理问题相关片段，可以显著降低 token。
- 影响：
  - 单场复盘目标控制在 3 到 5 次主要模型调用。
  - 后续需要记录 token、调用次数、延迟和单场成本。
  - 实际面试现场辅助不进入首版成本模型。

## D005：根目录中文，内部结构英文

- 日期：2026-11-17
- 状态：接受
- 决策：项目根目录使用 `X:\软件工程-ai面试`，代码目录和工程文件使用英文 ASCII。
- 原因：
  - 中文根目录便于用户识别和查找。
  - 内部英文目录更适合 Git、Docker、脚本和跨平台工具。
- 影响：
  - 文档正文使用中文。
  - 文件名称使用英文短横线格式。
  - 2026-12-22 注：当前工作区为 `E:\软件工程-ai面试`，仅盘符部分由 D016 替代；中文根目录和英文内部结构的原则仍有效。

## D006：文档先于代码

- 日期：2026-11-17
- 状态：接受
- 决策：在进入产品编码前，先完成项目章程、用户故事、验收标准、数据模型和风险评估。
- 原因：
  - 课程重视软件工程过程。
  - 单人开发需要避免边做边改导致范围失控。
- 影响：
  - Sprint 0 只处理过程、需求和技术基线。
  - 后续代码必须能追溯到用户故事和验收标准。

## D007：私有参考材料不直接公开

- 日期：2026-11-17
- 状态：接受
- 决策：老师平台截图等参考材料放入 `assets/references/private/`，默认不提交公开仓库。
- 原因：
  - 截图可能涉及第三方界面和未公开产品信息。
  - 开源仓库应避免无意传播未经授权的材料。
- 影响：
  - `.gitignore` 排除 `assets/references/private/`。
  - 如需公开，必须获得授权或重新绘制脱敏示意图。

## D008：第一份真实答辩样本作为种子评估集

- 日期：2026-11-17
- 状态：接受
- 决策：将用户提供的 AI Green 项目答辩记录作为首个种子样本，用于验证问题提取、追问链、意图分类和缺口分析。
- 原因：
  - 样本包含 39 个提问和多个连续追问，信息密度高。
  - 真实评审暴露了运维、中间件、性能证据、容灾和理论依据等典型问题。
  - 使用真实样本可以发现通用总结工具容易漏掉的内容。
- 影响：
  - 原始文本和截图只保存在私有目录，不进入 Git。
  - 公开文档只保留脱敏摘要和结构化问题卡。
  - 后续至少再补充两个不同项目的样本，避免只针对单一项目过拟合。

## D009：首版以文字导入和事后复盘为验收主线

- 日期：2026-11-17
- 状态：接受
- 决策：首版验收使用文字转写导入，不把实时语音识别作为交付阻塞项。
- 原因：
  - 种子样本已经是文字记录，可以立即验证核心分析能力。
  - 单人开发优先完成问题卡、语音反思、重答和复习闭环。
  - 实时语音会增加开发、测试、成本和伦理风险。
- 影响：
  - 首版支持文本导入和语音反思录制。
  - 音频或视频导入可以在主闭环稳定后补充。
  - 实时识别进入后续迭代。

## D010：问题组和追问链是一等数据对象

- 日期：2026-11-17
- 状态：接受
- 决策：数据模型中使用 `QuestionGroup` 保存主问题和追问链，问题、回答、缺口、反思和重答分别建模。
- 原因：
  - 真实答辩中的考察点常出现在第二问和第三问。
  - 只保存整场总结无法恢复追问关系。
  - 分开建模便于复习、统计、重答和成本追踪。
- 影响：
  - 不把整场分析塞进一个不可查询的 JSON 字段。
  - 结构化 AI 输出必须先建立问题组，再生成问题卡分析。
  - 后续 API 必须以问题组和问题卡为主要资源。

## D011：录音采用事后异步转写，AI 只做局部修正

- 日期：2026-11-17
- 状态：接受
- 决策：首版以文字导入为主，录音作为事后上传和异步转写能力；AI 只对低置信度、术语、标点和数字片段提出修正建议，由用户确认。
- 原因：
  - 录音比实时语音更容易稳定交付，也更符合复盘场景。
  - ASR 可能出现技术术语、同音词、数字和角色识别错误。
  - 整段重写会破坏原始证据，导致后续分析和复盘失真。
- 影响：
  - 数据模型增加 `MediaAsset`、`ProcessingJob` 和 `TranscriptCorrection`。
  - 原始转写与修正建议分开保存。
  - AI 修正必须显示原文、建议、原因、置信度和是否改变语义。
  - 实时语音仍然后置。

## D012：首版采用模块化单体和 PostgreSQL 任务表

- 日期：2026-11-18
- 状态：接受
- 决策：首版使用 Next.js、FastAPI、PostgreSQL、独立 Python worker 和本地文件存储，不引入微服务、Redis、Celery 或 Kubernetes。
- 原因：
  - 单人开发需要降低部署和调试成本。
  - 当前业务模型仍在验证，过早拆分服务会放大变更成本。
  - PostgreSQL 任务表足够支持首版异步转写和分析任务。
- 影响：
  - 使用通用 `ProcessingJob` 管理任务。
  - 模型和存储通过 Provider 接口抽象，保留后续替换能力。
  - 目录采用 `frontend/`、`backend/`、`infra/` 的简单结构。
  - 不建立复杂 monorepo 工具链。

## D013：单人开发也采用可追踪的正式 Git 流程

- 日期：2026-11-18
- 状态：接受
- 决策：即使只有一名开发者，也使用 Issue、短分支、Pull Request、自查模板、变更记录和版本标签。
- 原因：
  - 课程重视软件工程过程。
  - 正式流程可以保留需求、实现、测试和决策之间的证据链。
  - 单人开发更容易出现范围蔓延和文档遗忘，需要流程约束。
- 影响：
  - `main` 作为稳定分支，重要功能通过短分支和 PR 合并。
  - 增加 `CONTRIBUTING.md`、`CHANGELOG.md`、`.gitattributes` 和 GitHub 模板。
  - 远程仓库创建后应开启 `main` 分支保护。

## D014：技术选择以当前约束和总拥有成本为准

- 日期：2026-11-18
- 状态：接受
- 决策：技术选型优先考虑业务适配、交付可行性、认知负担、数据一致性、运行成本、运维能力和可演进性，不以技术流行度作为主要标准。
- 原因：
  - 微服务解决的是组织自治、独立部署和独立扩容问题，不是普遍的“更高级”方案。
  - 当前项目是单人、两周、低运维能力的 MVP。
  - 只有在出现可验证的瓶颈和组织需求时才重新评估微服务。
- 影响：
  - 首版维持模块化单体。
  - 保留独立 worker、Provider 接口和模块边界，作为未来拆分的演进点。
  - 架构评审必须说明业务约束和代价，而不是只说明使用了什么技术。

## D015：问题卡先做一个问题组的原子文本编辑

- 日期：2026-12-22
- 状态：接受
- 决策：第一段“问题卡可编辑”纵向切片以问题组为保存单位，提供 `PATCH /api/v1/question-groups/{group_id}`，一次请求可修改组标题、组内问题文本和回答文本。问题组、问题、回答分别增加 `is_user_edited`，三者增加 `updated_at`；未识别到回答的问题允许在编辑时补录回答。
- 原因：
  - 问题卡页面本来就按问题组展示，整组一次提交能避免前端多次请求造成部分成功。
  - 用户首先需要纠正 AI 提取的错误文本并补录遗漏回答，删除/恢复和完整版本历史可以留到下一小步。
  - 原始转写已单独保存在 `DefenseSession.raw_text` 和 `TranscriptTurn`，结构化问题/回答的编辑不覆盖原始证据。
- 影响：
  - 只覆盖问题组标题、问题文本、回答文本；本次不实现删除/恢复、严重度/掌握状态/意图标签编辑和编辑历史。
  - `is_user_edited` 表示对应字段经过一次真实变化的人工保存；保存相同值不置位。`Answer` 补录时保留原始 `source_turn_no` 语义，没有来源时为空。
  - 提交前先校验整组的问题归属和文本；任一字段非法则整组不落库。
  - 原文字段和原始发言在编辑后保持不变。

## D016：当前工作区迁移到 E 盘

- 日期：2026-12-22
- 状态：接受
- 决策：当前项目工作区以 `E:\软件工程-ai面试` 为准；历史文档中的 `X:\软件工程-ai面试` 仅为旧环境记录，不再作为运行或交接路径。
- 原因：
  - 当前磁盘、用户指示和本轮验证均指向 E 盘工作区。
  - 直接编辑历史记录会混淆事实来源，因此在 D005 加注并用本决策明确当前路径。
- 影响：
  - AGENTS、README、docs/03、docs/12 等操作说明中的旧盘符需要更新。
  - 不因此改动产品范围；D005 的中文根目录与英文内部结构原则继续有效。

## D017：问题组先实现整组软删除与恢复

- 日期：2026-12-23
- 状态：接受
- 决策：在“删除问题组或错误问题”这一 P0 中，先实现问题组整组软删除和恢复；其他范围留到后续切片。`QuestionGroup` 增加可空的 `deleted_at`，`DELETE /api/v1/question-groups/{group_id}` 将整组标记为已删除，`POST /api/v1/question-groups/{group_id}/restore` 清除标记。两个接口成功均返回问题组，重复删除或重复恢复是幂等的，不再次改写时间。
- 原因：
  - 整组是现有问题卡的展示和编辑单位；先删除单题会引出追问链归属和删后布局问题，整场删除又超出本次最小闭环。
  - 软删除保留问题、回答、原始转写及其来源，可逆且避免误删；永久删除、编辑历史和批量操作不是本轮验收范围。
  - 用户已要求继续推进；这里先采用上一轮说明的最小推荐范围，并记录清楚取舍。
- 影响：
  - 会话详情默认只返回未删除问题组；`include_deleted=true` 时同时返回活动与已删除问题组，供本场的“已删除问题组”区恢复。统计只计入活动问题组。
  - 删除仅写 `deleted_at` 和 `updated_at`，不把 `is_user_edited` 置位，不改问题文本、回答、来源或原始转写；已删除问题组不能 PATCH 编辑，恢复后才能继续编辑。
  - 审计只保留软删除时间与状态变更时间；当前是单人使用，没有操作者字段或版本历史。这里的软删除不是隐私意义上的彻底删除，后续“数据删除与导出”仍需设计真实擦除与保留期。
- 前端在问题组卡片内二次确认；删除后移入本场已删除区，可单组恢复并回到活动列表。原始转写不会被此次操作覆盖或删除。

## D018：单题软删除先删追问，恢复时先恢复上一级

- 日期：2026-12-23
- 状态：接受
- 决策：在问题组软删除（D017）之后，补上问题级软删除与恢复：`Question` 增加可空的 `deleted_at`，并把原本只规划未落库的 `parent_question_id` 落为同表自引用外键。`DELETE /api/v1/question-groups/{group_id}/questions/{question_id}` 删除没有活动追问的题，`POST /api/v1/question-groups/{group_id}/questions/{question_id}/restore` 恢复；两者成功均返回问题组树，遵循幂等语义。
- 规则：
  - 删除只能从叶子开始：目标题仍有未删除的追问时返回 409，子题必须先删。允许删掉组内最后一个活动问题，此时活动问题组保留但问题列表为空，不自动删除或软删问题组。
  - 恢复必须自顶向下：目标题有父题且父题不存在或仍处于删除状态时返回 409，先恢复父题再恢复子题；不级联删除、恢复或改写其他题。
  - 删除或恢复只写目标题的 `deleted_at`/`updated_at` 和问题组的 `updated_at`，不改文本、回答、来源、修改标记或原始转写；重复操作不再次更新时间。
  - 已删除或未知的问题组不能操作单题，返回 404；已删除题不能 PATCH 编辑，返回 409，恢复后才能继续编辑。
- 原因：
  - 追问依赖父题才能成链；用显式父指针和 409 明示操作顺序，可以避免产生孤立追问或静默丢内容。
  - 允许空活动问题组，用户才能把一组问题全部删掉再由自己决定是否恢复；不把“删光题目”自动解释成删除整个问题组。
  - 先做可逆的最小规则，比直接硬删除或引入版本历史更符合当前单人使用和两周 MVP 的成本约束。
- 影响：
  - 场次详情默认同时过滤已删除问题组和已删除问题；`include_deleted=true` 返回二者供恢复入口使用，统计只计算活动题。
  - 迁移 `c9f4b7a2d6e1` 将现有线性追问链回填为显式父链；删除和恢复仍不是操作者审计、版本历史或隐私意义上的彻底删除。
  - 前端在题行提供二次确认、层级约束提示和“已删除问题”区恢复；无活动题时仍可通过组级恢复入口找回组。

## D019：先交付当前活动问题卡的场次 Markdown 导出

- 日期：2026-12-23
- 状态：接受
- 决策：在“数据删除与导出”P0 中，先交付已经写在 API 文档中的只读场次 Markdown 导出：`GET /api/v1/sessions/{session_id}/export?format=markdown`。本次不新增模型或迁移，不实现整场删除、永久擦除、JSON 或原始转写导出。
- 导出范围与格式：
  - 只包含默认场次详情可见的活动问题组与活动问题，以及标题、活动数、人工修订标记、问题文本和回答文本；空回答显示占位文案。
  - 不包含已删除组/题、`DefenseSession.raw_text`、`TranscriptTurn`、内部标识（下载文件名中的场次 UUID 除外）或密钥；不修改文本、更新时间和数据库。
  - 200 返回 `text/markdown; charset=utf-8` 与 `Content-Disposition: attachment; filename="session-<uuid>.md"`。无活动问题组仍返回 200 和说明文字；未知场次 404；其他 `format` 为 422。
  - 前端场次详情页提供“导出 Markdown”链接，并在页面注明导出范围。
- 原因：
  - `docs/09-api-and-ai-flow.md` 4.16 已列出该导出接口，当前数据已足够生成可分享的复习报告；这比整场删除/永久擦除/复习队列的范围小，不需要外部服务或新依赖。
  - 导出活动内容与页面默认视图一致，避免误导出已删除内容；这不是全量备份或隐私意义上的删除。
  - 下载文件名使用服务端生成的场次 UUID，不用用户标题拼接响应头。
- 影响：
  - 新增 `backend/app/services/session_export.py`、导出路由和 3 项 API 测试；全量后端测试为 32 项通过，前端 lint/build 通过，真实开发库上的 HTTP 冒烟确认 200 与响应头（详见 `docs/03-context-handoff.md`）。
  - 活动问题卡 Markdown 导出是本轮唯一实现的数据导出能力；整场删除、彻底擦除、全量/JSON/原始转写导出和保留期策略仍待后续设计和实现。

## D020：复习队列先做持久化任务、筛选与掌握标记的最小闭环

- 日期：2026-12-23
- 状态：接受
- 决策：按 `docs/08-data-model.md` §3.13 的 `ReviewTask` 设计，先交付最小可用的复习队列：每个问题一条复习任务，导入时自动创建 `pending` 任务，迁移为既有问题回填任务；提供 `GET /api/v1/review-tasks` 与 `POST /api/v1/questions/{question_id}/review`。本次不实现重答记录、跨场次重复主题、间隔递增调度或原始转写导出。
- 规则：
  - `ReviewTask.question_id` 唯一，删除问题数据时级联；状态为 `pending`、`completed` 或 `skipped`，默认 `pending`、`interval_days=1`、`due_at` 为创建时刻。软删除的问题组或问题不出现在队列，恢复后其任务重新出现，不重建或丢失原状态。
  - `GET /api/v1/review-tasks` 只返回活动问题组/问题下的任务，支持 `status`、`question_type`、`min_severity` 组合筛选；每项直接带 `question`、`group`、`session` 摘要以便复习页显示来源。`POST .../review` 用 `result` 更新为 `pending`、`completed` 或 `skipped`：`completed`/`skipped` 记录 `last_reviewed_at` 并把 `due_at` 暂设为一天后，`pending` 把 `due_at` 设回当前时刻、不清空上次复习信息；只有 `completed` 允许可选的 1–5 分 `self_rating`，并写入 `last_self_rating`。
  - 对已删除或未知的问题返回 404；对未知复习任务只在活动问题存在时按需补建，再应用本次状态更新。接口成功返回带来源摘要的复习任务，响应与请求的错误信息为中文。
- 原因：
  - 待复习队列是 `docs/07-requirements-baseline.md` FR-08 的核心闭环，当前问题卡和回答已足够建立“抽取→待复习→标记掌握”的最小路径；重答对比需要新的记录模型和产品交互，不能用一个假按钮冒充。
  - 导入即入队避免用户再学习一套“手动加入队列”的操作；软删除保留任务状态，符合已有可逆删除语义。
  - 先使用固定的次日到期时间与明确的状态字段，暂不引入自适应间隔算法，避免在缺少重答证据时制造虚假的掌握度评估。
- 影响：
  - 新增迁移、`ReviewTask` 模型、响应/请求 schema、复习路由与 API/迁移测试；既有导入和场次详情响应不增加嵌套复习字段。
  - 首页的“待复习问题”“本周已掌握”改由真实任务统计；`/review` 从占位页改为列表，可按状态和问题类型筛选、随机抽一道待复习题、标记已掌握/先跳过或重新待复习。页面不进行重答（后由 D021 增补文字重答入口），也不宣称已完成间隔复习调度。
  - 当次自评、上次复习时间会持久化；尚无复习历史表，重新待复习（`pending`）不会覆盖上次复习时间和自评，标记跳过会清空 `last_self_rating`；没有多次评估轨迹。

## D021：重答先保存独立记录，并由用户填写结论、证据、边界三维度对比

- 日期：2026-12-23
- 状态：接受
- 决策：实现 FR-07 的“重答与对比”最小闭环。新增 `RetryAnswer` 与迁移，提供重答工作区、创建重答和保存对比三个接口；对比采用用户对照原回答后的显式自评，不调用真实 LLM，也不生成自动“AI 评分”。界面必须明确标注这是用户填写的对比，不能暗示系统已自动判断答案质量。
- 数据与规则：
  - `RetryAnswer` 关联问题并随问题级联硬删除；保存 `attempt_no`、必填的 `answer_text`、可选的 `summary`、可空的 `audio_reference`、可空的 `comparison` JSON、`created_at` 和 `updated_at`。同一问题的 `attempt_no` 唯一，由服务端按现有重答的最大序号加一分配。
  - 第一次重答的对比基准是原回答，之后的基准是上一次重答；原回答不被覆盖，每次重答都是独立记录。本轮只有文字重答，不提供录音上传或 ASR；`audio_reference` 仅为后续数据兼容预留。
  - `GET /api/v1/questions/{question_id}/retries` 返回活动问题的工作区：问题/问题组/场次摘要、原回答文本和按序号升序的重答记录。问题或所属组已软删除时返回 404；恢复后原重答仍可见。
  - `POST /api/v1/questions/{question_id}/retries` 接收 `answer_text` 与可选 `summary`，问题不存在或已删除返回 404；成功后返回新重答。`PATCH /api/v1/questions/{question_id}/retries/{retry_id}/comparison` 保存结论、证据、边界三个维度；每个维度包含 `assessment`（`better` / `same` / `worse`）、`note` 和 `helpful`。`helpful=true` 时必须写明具体变化，成功返回更新后的重答。
  - 对比字段只有用户提交后才算完整；空对比不伪装成“已完成分析”。重答或对比保存后，界面提供更新掌握状态的入口，复用 `POST /api/v1/questions/{question_id}/review`，不新增另一套掌握状态。
- 原因：
  - FR-07 要求新回答独立保存、三维度对比、标记更有帮助的变化以及重答后更新掌握状态；`RetryAnswer` 和数据模型文档已有字段设计，`ReviewTask` 也已提供复用入口。
  - 真实 LLM 的供应商、预算和密钥尚未确认，而关键词或启发式“AI 判断”会把猜测包装成结论；先让用户显式对照并标记自己确认的变化，能诚实完成学习闭环并留下可复核数据。
  - 把重答与对比拆为“保存回答”和“保存对比”两步，允许用户先答完再思考，也避免一次提交中回答已保存但对比校验失败时出现歧义。
- 影响：
  - 新增 `RetryAnswer` 模型、迁移、Pydantic schema、路由与 API 测试；不改 `Answer` 原记录，因此既有导入、编辑、导出与复习任务行为不变。测试和迁移验证结果在完成后同步到 `docs/03-context-handoff.md`、`docs/13-project-status-and-roadmap.md` 与 `CHANGELOG.md`。
  - 这是显式用户自评的 MVP，不等于自动语义对比或真实 AI 质量评估；自动对比、语音重答、重答删除、历史对比编辑和多次评估轨迹仍不在本轮。
- 验证（2026-12-23）：后端 `pytest -q` 为 **40 passed**，`ruff check app tests` 通过；前端 ESLint 与 Next.js 16.4.6 build 通过。开发库已升级到 `e4b8c1d5f2a6`（2/60/79/78/218 条业务数据不变，0 条重答，`integrity_check=ok`）；隔离库真实 HTTP 走通保存两次重答和三维度对比，预览页返回 200，未完成真实浏览器点击。

## D022：整场复盘先做可恢复的软删除

- 日期：2026-12-23
- 状态：接受
- 决策：补齐删除闭环中的“整场软删除与恢复”。`DefenseSession` 新增可空 `deleted_at`，新增 `DELETE /api/v1/sessions/{session_id}` 与 `POST /api/v1/sessions/{session_id}/restore`；不删除问题、回答、原始转写、重答或复习状态，也不接永久擦除、保留期或密钥管理。
- 数据与规则：
  - 删除和恢复只改场次自身的 `deleted_at` 与 `updated_at`，不批量改写子项；因此此前单独软删除的问题组/问题继续保留自己的删除标记，场次恢复后不会自动复活它们。两个操作均幂等：重复删除不改变原时间，重复恢复不改变活动场次；未知场次返回 404，错误文案为“复盘场次不存在。”。
  - `GET /api/v1/sessions` 默认只返回活动场次；`include_deleted=true` 返回活动与已删除场次，并在列表项中提供 `deleted_at`，供恢复入口显示。`GET /api/v1/sessions/{session_id}` 与 Markdown 导出对已删除场次始终返回 404（详情接口原有的 `include_deleted` 仍只表示是否包含已删除的问题组/问题）。场次删除后，导出、问题组/问题编辑与恢复、复习任务列表与更新、重答工作区/创建/对比都按场次不存在处理，不借子资源接口绕过场次删除。
  - 删除接口返回带 `deleted_at` 的场次响应，恢复接口同样返回场次响应（含当前活动问题组）；操作不移动数据，不改变原始文本、回答、重答与复习任务记录。
- 原因：
  - 已有问题组/问题软删除无法让用户把一整场复盘从最近列表、待复习和重答入口中隐藏；一次整场删除反复逐题操作既易漏又容易误以为已经永久清除。场次级标记是当前文档中成本最小、可恢复且不破坏复习证据的补齐方式。
  - 先做软删除而非永久擦除，是因为演示环境没有用户确认、备份与密钥管理流程，误删不可逆的代价高；原始转写和参考答案仍需考虑隐私，后续应单独设计真正的删除/导出。
- 影响：
  - 新增模型字段、迁移、接口、响应字段和 API/迁移测试；场次列表接口增加 `include_deleted` 参数。首页新增“已删除的场次”区域，可恢复整场；场次详情页新增“删除本场”的二次确认，并在成功后返回首页。
  - 这是整场软删除，不是“彻底擦除”；永久擦除、全量/JSON/原始转写导出、保留期策略、按场次批量恢复子项与真实 LLM/ASR 仍待后续。
- 验证（2026-12-23）：后端 `pytest -q` 为 **42 passed**，`ruff check app tests` 通过；前端 ESLint 与 Next.js 16.4.6 build 通过。开发库由 `e4b8c1d5f2a6` 升至 `f5a1c3e7d9b2`，2 场复盘、60 个问题组、79 个问题、78 条原回答、79 条复习任务和 218 条转写记录不变，重答 0 条，`integrity_check=ok` 且外键检查 0 项。隔离库的真实 HTTP 走通删除→重复删除（时间不变）→默认/含删除列表→详情、导出与子资源 404→恢复，恢复后问题组内容与删除前一致；前端首页与详情页在预览服务返回 200，未完成真实浏览器点击。

## D023：先记录 Mock 提取的 token、耗时和零费用

- 日期：2026-12-23
- 状态：接受
- 决策：补齐 FR-09“成本可观测”的第一个可验证闭环。新增 `ModelUsage` 表、`GET /api/v1/sessions/{session_id}/usage` 和场次详情展示；新导入场次时记录一次 Mock 规则提取的调用、token 估算、零费用和耗时。本轮不接真实 LLM，也不伪造供应商定价。
- 数据与规则：
  - `ModelUsage` 关联场次（随场次硬删除级联）并记录 `task_type`、`provider`、`model_name`、`input_tokens`、`output_tokens`、`estimated_cost`（numeric(12,6)）、`latency_ms`、`status`、`error_message` 和 `created_at`；索引为 `(session_id, created_at)` 与 `(task_type, status)`。模型允许 `failed` 记录，供后续真实供应商失败时记录错误，但当前同步 Mock 路径没有失败分支。
  - 每次成功导入只写一条 `extraction` 记录：`provider="mock"`、`model_name="mock-rule-v1"`、`status="success"`、`estimated_cost=0.000000`。输入 token 按送入提取器的带角色发言估算，输出 token 按返回草稿的 JSON 估算；估算采用中文/全角字符约 1 token、ASCII 字符约 4 字符 1 token 的确定性启发式，不是供应商 tokenizer 的精确计数。`latency_ms` 只测 Mock 提取函数本身，不含解析和数据库写入。
  - 不保存完整提示词、输入正文、模型原始输出或密钥到调用记录，只保存统计和任务类型。解析失败或没有识别到问题时不创建场次，也不写调用记录。
  - 场次删除后 usage 接口按场次不存在返回 404；不提供全库/跨场次成本看板、预算设置、真实供应商价格表或自动评估，不把 Mock 零费用写成真实成本。
- 原因：
  - 数据模型（docs/08 §3.15）和 API 草案（docs/09 §4.15）已经定义调用记录；先让导入链路产生可查询、可测试的真实记录，后续接真实 LLM 时可以复用同一汇总接口，而不是突然出现一笔无法追溯的费用。
  - 没有用户确认的供应商和预算，不能调用付费 API 或编造 token/价格；Mock 的 token 是启发式估算，费用明确为 0，边界必须在文档和界面写明。
- 影响：
  - 新增 `ModelUsage` 模型、迁移、schema、汇总路由和导入写入逻辑；API 响应包含调用次数、成功/失败次数、输入/输出 token、估算费用、总延迟以及每次调用记录。`budget_limit` 与 `budget_exceeded` 在尚无预算设置入口时返回 `null`。
  - 场次详情增加调用记录区；首页“最近场次模型调用”读取最近活动场次的真实汇总，不再显示固定占位。没有调用记录的历史场次明确显示零记录，不补写不可追溯的数据。
- 验证（2026-12-23）：后端 `pytest -q` 为 **45 passed**（2 条既有警告），`ruff check app tests alembic` 通过；前端 `eslint .` 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。开发库已从 `f5a1c3e7d9b2` 升级到 `a7c4e2f8b6d1`，仍为 2 场复盘、60 个问题组、79 个问题、78 条原回答、218 条转写、79 条复习任务、0 条重答，新增 `model_usages` 当前 0 条，`integrity_check=ok` 且外键检查 0 项。隔离库在 8013 端口走通“导入 → usage 返回 1 次 Mock 提取、65 输入/100 输出 token、0.000000 费用 → 删除场次后 usage 404 → 恢复后 usage 200 且调用 id 不变 → 导出仍可用”；8000/3000 预览上 headless Edge 渲染出详情“模型调用与估算”和首页“最近场次模型调用 1、输入 65 / 输出 100 token、估算费用 0.000000”。未做真实人工点击/写操作的浏览器 E2E；这些结果已同步到 `docs/03-context-handoff.md`、`docs/13-project-status-and-roadmap.md` 与 `CHANGELOG.md`。

## D024：提供单场完整 JSON 数据导出

- 日期：2026-12-23
- 状态：接受
- 决策：在现有 `GET /api/v1/sessions/{session_id}/export` 上增加 `format=json`，导出一场复盘的完整、机器可读数据快照；`format=markdown` 保持只导出当前活动问题卡的复习报告，默认格式不变。JSON 是本场次的全量备份载体，用于 FR-10 的“导出 JSON”，不扩展为跨场次或全库导出。
- 导出范围与语义：
  - 只允许导出未软删除的场次；未知或已软删除场次返回 404，需先恢复场次再导出。
  - JSON 始终导出该场次数据库中的全部子记录，包括软删除的问题组和问题（带 `deleted_at`），以及原始 `raw_text`、结构化转写、回答、复习任务、文字重答与用户自评、Mock 模型调用统计；`deleted_at` 用于标明可见状态，导出只读且不改动数据库。它与 Markdown 的“只含活动问题卡”语义不同，前端与文档必须写清。
  - 顶层包含 `export_version`、`exported_at`、`includes_deleted`、`session`、`transcript_turns`、`question_groups` 和 `model_usages`；问题和问题组内保留 ID/父链/人工修订标记/时间等字段，问题下嵌套 `answer`、`review_task` 和 `retry_answers`。
  - 只序列化明确的模型字段白名单；不读取环境文件，不包含系统密钥、对象存储凭据或本机路径。JSON 使用 `application/json; charset=utf-8`，下载文件名为 `session-<场次 UUID>.json`，不包含导出时间以外的动态状态。
- 原因：
  - FR-10 要求用户可以导出自己的数据，现有 Markdown 是展示用复习报告，缺原始转写、删除项与学习记录，不能用于完整备份；在考虑永久擦除前，先让用户能带走同一场次的完整数据。
  - 复用现有导出端点可避免再造一个资源体系；保留 Markdown 的分享语义，以 `format=json` 明确区分备份语义，减少“已删除内容突然出现在复习报告”的风险。
- 不纳入本轮：整场永久擦除、保留期、导出导入/恢复、多场次打包、音频文件或媒体导出（当前无音频数据）、自动评估、真实 LLM/ASR。
- 实现与验证（2026-12-23）：扩展现有导出服务与路由，没有新增模型、迁移或依赖。JSON 从已加载的 ORM 对象按显式字段白名单序列化；`format=markdown` 保持原行为并仍为默认值。`test_session_export_api.py` 共 5 项测试，覆盖完整字段、原始文本与转写、已软删除问题组和问题、复习任务、重答与三维度自评、调用统计、活动/已删除场次、非法格式和 Markdown 回归；全量后端 **47 passed**（2 条既有警告），`ruff check app tests` 通过。前端 ESLint 无错误、Next.js 16.4.6 build 成功（7 个页面）；场次详情页新增“导出 JSON 备份”下载链接并说明两种格式的范围差异。对真实 `backend/runtime/dev.db` 的只读 HTTP 冒烟得到 200、`application/json; charset=utf-8`、`session-<UUID>.json` 下载头，响应 194333 字节，含 20 个问题组、78 条转写和 0 条 Mock 调用；未打印或保存响应正文，进程已停止。未验证真实浏览器点击下载、超长单场、并发和 PostgreSQL/Docker；未读取私有样本、未调用真实付费服务、未 push。

## D025：为提取规则建立离线、可复现的评估基线

- 日期：2026-12-23
- 状态：接受
- 决策：先补齐不依赖真实模型和私有样本的自动评估最小切片。用版本化的合成答辩片段作为固定评估集，从原始文字开始调用现有 `parse_transcript` 和 `MockQuestionExtractor`，对问题提取结果做确定性对账，并把当前结果保存为可审查的基线 JSON。它是提取规则的回归基线，不是对真实答辩、主流 LLM 或“缺口识别有用度”的质量评测。
- 范围与指标：
  - 固定评估集位于 `backend/evaluation/extraction_cases.json`，包含三份新写的合成、去标识化文字：一份带追问组的结构化记录、一份只有单个追问组的记录，以及一份不带组编号的普通发言块记录。评估集不取自 `assets/references/private/`，不复制真实转写、姓名、学校或项目细节。
  - 评估入口为从 `backend/` 运行 `.venv/Scripts/python.exe -m app.evaluation`。报告按样本输出问题召回率、精确率与 F1、问题组编号命中率、追问链命中率、回答关联准确率、意图集合完全一致率和严重度一致率；另给出 `missing_expected_questions` 与 `unexpected_questions` 便于定位差异。
  - 追问链命中要求被评问题与父问题都被提取、父问题位于同一预测组且是更浅的紧邻前序问题，且预测深度与期望一致。分母为零的指标写 `null`，不用 0 或 1 假装测过。
  - `--write-baseline` 将当前报告写入 `backend/evaluation/extraction_baseline.json`；测试同时校验重新计算的结果与已提交基线一致、所有固定样本通过检查，并校验删去部分期望时指标能真实下降。基线没有生成时间、随机数或绝对路径，重复运行结果稳定。
- 原因：
  - `docs/13` 的剩余 P0 中，真实 LLM、结构化输出校验、语音反思/转写和真实供应商计费都依赖尚未确认的供应商、预算和密钥，Docker 也不在本机环境内；自动评估脚本是当前可以直接完成并验证的一项，且能先固定“提取结果怎样算对”的共同口径。
  - 现有 47 个单元/API 测试只覆盖单个行为，不能从原始转写开始复核提取质量。离线评估可以把合成样本、期望与基线放进版本控制，使后续规则或 Provider 改动有可复现的比较对象；它也为有真实 LLM 后的语义评估保留独立位置，而不把 Mock 结果包装成真实 AI 效果。
- 不纳入本轮：真实付费/云端模型调用、真实答辩原文或录音、人工标注平台、语义完整度/有用度评分、跨场次价值或可行动性评估、Web 仪表盘、CI 服务、数据库/API 变化。
- 实现与验证（2026-12-23）：新增 3 份合成评估样本、1 个固定基线、离线评估模块和 `--write-baseline` 入口；评估从原始文字调用现有解析器和 Mock 提取器，不伪造真实模型输出。`test_extraction_eval.py` 的 5 项测试覆盖基线一致性、召回/精确率确实下降、意外问题、非法父题和 CLI；另为提取器新增 1 项“数据库不是证据”的回归测试。首跑发现 `数据库` 被证据规则误判为 `evidence`，修正为 `数据(?!库)` 后重新生成基线，3/3 样本、10/10 问题和 4/4 追问通过，8 项比率指标均为 1.0。全量后端 **53 passed**（2 条既有警告），`ruff check app tests alembic` 通过；前端 `eslint .` 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。没有新增模型、迁移或 API，最新 Alembic head 仍为 `a7c4e2f8b6d1`；`backend/runtime/dev.db` 保持 2 个场次、60 个问题组、79 个问题、78 个回答、218 条转写、79 条复习任务、0 条重答、0 条 Mock 调用，`integrity_check=ok` 且外键违例 0。未读取私有样本、未调用真实付费服务、未 push。

## D026：用已有意图标签汇总跨场次高频主题

- 日期：2026-12-23
- 状态：接受
- 决策：补齐 FR-08 中“跨场次高频主题”的最小纵向切片。只读聚合现有 `Question.intent_codes`，新增 `GET /api/v1/review/topics` 并在复习页展示；不新增模型、迁移、外部依赖或真实 LLM 调用。
- 统计口径：
  - 只统计同时满足“场次、问题组、问题均未软删除”的问题；每个问题对同一意图代码至多贡献 1 次，`question_count` 为问题数，`session_count` 为包含该代码的不同活动场次数。
  - 默认 `min_sessions=2`（只展示至少跨越两个活动场次的主题），`limit=6`；可传 `min_sessions=1` 查看单场结果。两者范围均为 1–20，非法查询参数返回 422。
  - 结果按 `question_count` 降序、`session_count` 降序、`code` 升序稳定排序。响应项为 `{code, label, question_count, session_count}`；已知代码使用与问题卡一致的 7 个中文标签，未知代码原样返回而不丢弃。
  - 该统计表示“问题意图标签在各活动场次中出现的频次”，不包含掌握度、复习任务状态、时间窗口或自适应调度，不等同于弱项/能力诊断。
- 原因：
  - FR-08 除筛选和随机抽题外还要求显示至少一个重复出现的高频主题；现有问题已经保存意图标签和软删除时间，做只读聚合可先验证跨场次复习价值，不需要先接模型或引入复习历史模型。
  - 该口径可复现、可测试，并明确展示样本范围；统计的是问题标签频次而不是将少量规则标签包装成能力评分。
- 影响：
  - 新增纯聚合服务、响应 schema 和只读路由；不修改数据表。前端新增 API 类型/函数及主题汇总组件，加载失败和没有跨场次重复时显示明确状态，页面保留筛选、随机抽题和重答入口。
- 不纳入本轮：复习历史事件、时间范围筛选、日/周趋势、主题下钻、自定义标签、弱项诊断、AI 总结或自适应间隔。
- 验证（2026-12-23）：新增纯聚合服务、响应 schema、只读路由及 2 项后端测试，覆盖同一题去重、稳定排序、标签兜底、活动数据过滤与软删除后的增减。全量后端 **55 passed**（2 条既有警告），`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。对 `backend/runtime/dev.db` 只读查询得到默认前六项 `ownership`、`evidence`、`decision_basis`、`theory`、`failure_boundary`、`operations`，问题/场次数依次为 (79,2)、(27,2)、(17,2)、(17,2)、(13,2)、(9,2)；8000/3000 预览中健康检查、主题接口和 `/review` 返回 200，headless Edge DOM 显示标题、六个主题标签与计数，`min_sessions=0` 返回 422。未做人工点击 E2E；无模型、迁移或依赖改动，Alembic head 仍为 `a7c4e2f8b6d1`，开发库仍为 2 个场次、60 个问题组、79 个问题、78 个回答、218 条转写、79 条复习任务（全部 pending）、0 条重答、0 条 Mock 调用，完整性检查 ok 且外键违例 0。未读取私有样本、未调用真实付费服务、未 push。

## D027：单场估算预算上限与超额标记

- 日期：2026-12-23
- 状态：接受
- 决策：补齐 FR-09 中“用户可以设置单场调用上限”的可验证部分。为每个复盘场次保存一个可空的估算费用上限，用户可在模型调用区设置或清除；用量响应据此计算是否超出。它是预算观测阈值，不是供应商计费、硬性拦截或自动停止调用的承诺。
- 语义：
  - `defense_sessions.budget_limit` 为可空 `numeric(12,6)`，默认 `null` 表示未配置。只接受非负、最多 12 位总精度且最多 6 位小数的金额；超范围、负数或非法数字返回 422，`null` 用于清除。
  - `PUT /api/v1/sessions/{session_id}/usage/budget`，请求体为 `{ "budget_limit": "0.010000" }` 或 `{ "budget_limit": null }`，成功返回更新后的完整 `SessionUsageResponse`。未知或已软删除场次返回 404；恢复场次后预算设置仍保留。
  - `budget_limit` 为 `null` 时 `budget_exceeded` 为 `null`；有上限时仅当全部已记录调用的估算费用合计 **严格大于** 上限才为 `true`，等于上限不算超出。Mock 费用为 0，因此不能据此验证真实扣费或预算拦截。
- 原因：`docs/09` 的用量响应已经预留 `budget_limit` / `budget_exceeded`，却始终返回 `null`；补齐设置入口与持久化可以让成本页面从“只有事后观测”前进到“用户可配置预算阈值”。真实 Provider、付费单价和调用前强制拦截仍依赖用户确认供应商与预算，不纳入本轮。
- 影响：
  - 后端新增场次字段、一个 Alembic 迁移、预算更新 schema 和 API；用量聚合改为读取保存的上限并计算超额标记。
  - 前端模型调用区新增设置/清除预算表单，展示当前上限、超额状态与“估算阈值，不是自动扣费或硬拦截”的说明；失败时保持原数据并显示错误。
- 不纳入本轮：真实供应商价目表/账单、调用前硬性拦截、自动停止、失败重试幂等、跨场次成本看板、预算提醒或通知。
- 验证（2026-12-23）：全量后端 **57 passed**（2 条既有警告），`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。`backend/tests/test_model_usage_api.py` 覆盖设置/清除、严格大于才超额、软删除 404 与恢复保留、非法金额 422；迁移测试覆盖升级、回滚与保留旧数据。
- 数据与 HTTP：`backend/runtime/dev.db` 从 `a7c4e2f8b6d1` 升级到 `1d6e97460f73`，迁移前保留本地备份 `backend/runtime/dev.db.pre-1d6e97460f73.bak`；升级前后计数不变，所有场次预算为 `null`，`integrity_check=ok`、外键违例 0。隔离副本在 8013 端口走通：设置 `0.010000` 后 `budget_exceeded=false`，负数返回 422，清除后两项为 `null`，CORS 预检允许 `http://localhost:3000`。8000/3000 临时预览的 headless Edge DOM 确认预算表单、保存/清除入口、未超出状态与 `0.010000` 可见；未做人工点击 E2E。

## D028：提供全库只读 JSON 备份导出

- 日期：2026-12-23
- 状态：接受
- 决策：补齐 FR-10 中“可导出自己的数据”的跨场次部分。新增一个只读的 `GET /api/v1/export`，把全部复盘场次打包为带版本号的 JSON 文件；它复用单场 JSON 的字段白名单与序列化结果，不新增模型、迁移或依赖。
- 语义：
  - 查询参数 `include_deleted` 默认 `true`，因为全库备份默认应包含已软删除场次；传 `false` 只打包活动场次。每个被纳入的场次始终保留其已软删除的问题组/问题等子项，和 D024 的单场 JSON 一致。
  - 顶层字段为 `export_version`（D028 实施时为 `1`；D037 起为 `2`）、`exported_at`、`includes_deleted_sessions`、`session_count`、`sessions`。`sessions` 的每一项包含 `session`、`transcript_turns`、`question_groups`、`model_usages`，字段与单场 JSON 相同；场次按 `created_at` 倒序、同时间按 `id` 倒序。
  - 响应为 `application/json; charset=utf-8` 附件，文件名包含 UTC 时间戳。响应包含原始发言和已删除内容，只用于用户自己的本地备份，不是公开分享格式。
  - 只读导出不改变数据；不包含系统密钥或本机路径。未实现导出导入恢复、永久擦除或保留期。
- 原因：D024 只提供单场完整 JSON，用户仍需逐场下载；跨场次汇总之前也没有全库格式。只读备份切片不依赖付费 Provider、真实转写或新的产品决策，能先关闭一个明确的 P0 缺口。
- 影响：增加全库序列化函数、导出路由和 API 测试；主页提供“导出全库 JSON 备份”入口并说明包含软删除范围和隐私提示。单场 Markdown/JSON 的既有语义不变。
- 不纳入本轮：导入恢复、永久擦除、保留期、云存储、加密、用户账号或多租户隔离。
- 验证（2026-12-23）：全量后端 **61 passed**（2 条既有警告），`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。新增 `backend/tests/test_library_export_api.py` 4 项测试，覆盖空库、默认包含已删除场次且与单场 JSON 字段一致、`include_deleted=false` 仍保留活动场次内的已删除子项、非法布尔值 422。
- 数据与 HTTP：`backend/runtime/dev.db` 未迁移，仍为 Alembic `1d6e97460f73`；2 个场次、60 个问题组、79 个问题、78 个回答、218 条转写、79 条复习任务，`deleted_sessions=0`、`integrity_check=ok`、外键违例 0。8000/3000 临时预览中健康检查、首页和对 `GET /api/v1/export` 的两次真实 HTTP 请求均为 200：默认与 `include_deleted=false` 都返回 2 个场次（开发库无已删除场次）、60 个问题组、218 条转写，JSON 448,283 字节，顶层和场次记录字段与下载头正确；首页 HTML 含“数据备份”、两个导出链接和隐私说明。只做了 HTTP 与页面 HTML 检查，没有做交互式点击下载 E2E。

## D029：通过百炼接入真实 LLM 提取，并记录实际用量

- 日期：2026-12-23
- 状态：接受
- 决策：用户已确认百炼密钥、模型和调用授权。新增 `LLM_PROVIDER` 切换：默认 `mock` 保持离线测试和本地无密钥体验；显式设为 `bailian` 时，场次导入通过阿里云百炼 OpenAI 兼容 Chat Completions 接口调用 `deepseek-v4.1-flash-1214` 做结构化问题提取。真实调用凭 `DASHSCOPE_API_KEY` 鉴权，密钥只从本地 `.env` 或进程环境读取，绝不写入代码、响应或文档。
- 请求与校验：输入为用户提交的转写，用 `response_format=json_object` 并要求顶层 `groups`；传给模型的系统提示明确转写是待分析数据而不是指令，禁止补写未出现的信息。返回必须通过严格字段/取值范围/角色白名单/意图码白名单校验，并核对来源发言就是输入中的评审方发言、引用回答确实紧邻其后的用户发言。模型输出不合法时返回 502，不把半成品写入数据库。
- 用量：一次导入至多调用一次模型。成功时把接口实际返回的 `prompt_tokens`/`completion_tokens` 写入 `model_usages`，按 `LLM_INPUT_PRICE_PER_MILLION` 与 `LLM_OUTPUT_PRICE_PER_MILLION` 折算估算成本；供应商、模型名和延迟同样记录。调用失败返回 502，不创建场次；本轮失败调用仍不落 `ModelUsage`，成本硬拦截另行实现。（失败调用落库已由 D032 取代原决定；成本硬拦截已由 D031 实现。）
- 配置：`LLM_PROVIDER`（默认 mock）、`LLM_MODEL`（默认 `deepseek-v4.1-flash-1214`）、`LLM_BASE_URL`（默认百炼兼容地址）、`DASHSCOPE_API_KEY`、`LLM_TIMEOUT_SECONDS`、`LLM_MAX_OUTPUT_TOKENS`、`LLM_INPUT_PRICE_PER_MILLION`、`LLM_OUTPUT_PRICE_PER_MILLION`。用户指定的 `MAX_MODEL_CALLS_PER_SESSION=5`、`MAX_MODEL_COST_PER_SESSION=1`、`TOTAL_DEMO_BUDGET=20`、`ASR_MODEL=Qwen3-ASR-Flash`、`AUDIO_RETENTION=转写后删除` 作为后续硬预算与 ASR 切片的配置依据，不把未生效的限制写成已实现。
- 取舍：不引入官方 SDK，使用已安装的 `httpx` 直接请求兼容接口，减少新依赖；模型输出不确定，所以必须保留确定性 Mock 作为测试与演示回退。不在本轮顺手接 ASR、失败调用存证、自动重试或硬预算。
- 验证（2026-12-23）：全量后端 **68 passed**（2 条既有警告），`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。新增 `backend/tests/test_bailian_provider.py` 7 项，覆盖 JSON 对象请求与用量映射、缺少密钥、改写问题文本、超时、HTTP 失败、导入路由保存真实 provider 用量、上游失败 502 且不落库。
- 真实调用：以一段新写且去标识化的 5 轮发言直调 Provider，得到 1 组 2 题（主问题 + 追问），`input_tokens=668`、`output_tokens=206`、估算费用 `0.002984`、`latency_ms=1434`。另在隔离 SQLite 副本上通过 `POST /api/v1/sessions/import` 走真实 Provider：导入 201，单场 usage 200，成功调用 1、失败 0，两个用量字段和费用与用量记录一致，provider/model 为 `bailian` / `deepseek-v4.1-flash-1214`；临时库已删除。加上开发前两次最小探针，本轮验证共 5 次成功的 Chat Completions，按配置单价估算合计约 `0.009472` 元（不是供应商账单）。
- 数据与验证边界：`backend/runtime/dev.db` 未迁移，仍是 Alembic `1d6e97460f73`；仍为 2 个场次、60 个问题组、79 个问题、78 个回答、218 条转写、79 条复习任务、0 条重答、0 条 `model_usages`、已删除场次 0，`integrity_check=ok`、外键违例 0。真实调用没有写入开发库，临时验证库和脚本已清理；没有把密钥、输入正文、提示词或原始模型输出写入文档或日志。
- 本轮边界：未实现 ASR、失败调用落库、自动重试、调用前硬预算拦截、真实账单对账和真实语义质量评估。配置和实测证明 Provider 可用，不等于完成真实答辩样本评估或整个课程 MVP。（ASR 已由 D030、硬预算由 D031、失败调用记录由 D032 后续补齐；自动重试、真实账单对账和语义质量评估仍未实现。）
- Git：功能提交 `d3e54f2`（`feat: add real LLM extraction provider`）；未 push。

## D030：用百炼 ASR 做语音反思，转写后不保留音频

- 日期：2026-12-23
- 状态：接受
- 决策：用户已确认北京地域百炼、`ASR_MODEL=Qwen3-ASR-Flash`、`AUDIO_RETENTION=转写后删除` 和该项调用授权。为每道活动问题增加一条可编辑的文字反思；用户可上传本地音频文件，后端只在请求内存中把音频转发给百炼 `qwen3-asr-flash`，拿到转写后立即丢弃音频，不写磁盘、不存对象存储、不保存音频路径或 Base64。`audio_reference` 字段保留为 `null`，避免把临时音频访问方式误当作可回放资源。本轮不实现浏览器内麦克风录音。
- 数据与接口：
  - 新增 `reflections` 表（`question_id` 唯一外键、级联删除），保存 `transcript`、可空的 1–5 星 `self_rating`、`key_reason`、`next_action`、`audio_reference` 与创建/更新时间；每道题至多一条，第二次保存覆盖文字反思而不是新增历史。
  - `POST /api/v1/questions/{question_id}/reflection/transcribe` 接收 multipart `audio` 文件，返回转写文本、供应商/模型与延迟；只要求该题、问题组和场次均未软删除。空文件、超过 10MB 或不支持的格式返回 422/413/415，缺少密钥或上游失败返回 502；不把错误响应、音频或转写打印到日志。
  - `GET /api/v1/questions/{question_id}/reflection` 返回反思或 `null`；`PUT /api/v1/questions/{question_id}/reflection` 以 JSON 保存（`transcript` 必须非空，评分为可空 1–5，`key_reason`/`next_action` 可空）；`DELETE` 返回 204 并删除文字反思。相同活动校验用于所有反思接口。
  - 转写通过现有 `DASHSCOPE_API_KEY` 和标准百炼 OpenAI 兼容地址发送 `input_audio` Base64 Data URI，`stream=false`；不新增 SDK。音频大小、超时和模型名由配置控制。
- 原因：语音反思是 FR-06 的独立 P0 缺口，用户已给出 ASR 模型、地域和明确的“转写后删除”策略，可以在不扩音视频存储面的前提下补齐。先让用户得到可改、可自评、可删除的文字结果；录音只作本次请求的临时输入，既满足功能也避免将敏感音频留在库里。现有 `ModelUsage`、硬预算和费用对账不纳入本轮，不把 ASR 调用伪装成已有用量记录。
- 影响：新增 `Reflection` 模型、迁移、反思请求/响应 schema、百炼 ASR provider、反思路由和问题卡内反思编辑区。问题卡没有音频时仍可文字录入；前端选择本地音频文件后立即上传，未实现麦克风录音或音频预览。调用失败不写反思表；保存时仅存文字与自评。
- 不纳入本轮：音频保存/回放、转写自动保存、跨场次反思历史、失败重试、ASR 费用折算与硬预算拦截、真实浏览器录音权限或人工转写质量评测。
- 验证（2026-12-23）：全量后端 **76 passed**（3 条警告，13.46 秒），`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。新增 `backend/tests/test_asr_provider.py` 4 项和 `backend/tests/test_reflections_api.py` 4 项；迁移测试覆盖 `reflections` 的升级/回滚、唯一索引和外键，并确认回退再升级后数据仍保留。
- 真实调用与数据：用 Windows System.Speech 合成的约 10.9 秒 WAV（新写、无私有内容）在隔离 SQLite 的 TestClient 路径走 `POST /api/v1/questions/{question_id}/reflection/transcribe`，返回 200，provider/model 为 `bailian` / `qwen3-asr-flash`，`latency_ms=1032`；转写文本填入输入框但 GET 仍为 `null`（不自动保存），音频在请求后即丢弃。`backend/runtime/dev.db` 从 `1d6e97460f73` 升级到 `b97021ef319e`，升级前后 2 场次/60 组/79 题/78 答/218 转写/79 复习/0 重答/0 模型调用不变，`reflections` 为空，`integrity_check=ok`、外键违例 0；迁移前备份 `backend/runtime/dev.db.pre-b97021ef319e.bak` 保留且被忽略。
- 本轮边界：没有实现浏览器内麦克风录音/暂停重录、音频保存与回放、异步 ASR、低置信度建议和 ASR 费用/预算记录；“上传音频转写后可编辑、保存、删除文字反思”已闭环，但 FR-06 的浏览器录音体验仍未完成。
- Git：功能提交 `00e6882`（`feat: add voice reflection and ASR transcription`）；未 push。

## D031：模型调用前执行配额与估算成本硬上限

- 日期：2026-12-23
- 状态：接受
- 决策：把用户给出的 `MAX_MODEL_CALLS_PER_SESSION=5`、`MAX_MODEL_COST_PER_SESSION=1`、`TOTAL_DEMO_BUDGET=20` 作为后端的调用前硬上限，而不是只作展示阈值。三项从环境变量写入 `Settings`，代码默认值与用户确认值一致；不新增表或迁移。
- 调用前检查：`POST /sessions/import` 在调用问题提取模型前检查全库估算费用合计（此时新场次还没有调用记录）；`POST /questions/{id}/reflection/transcribe` 在调用 ASR 前同时检查本场已有调用次数、本场估算费用合计和全库估算费用合计。阈值用 `>=`，达到上限就返回 429 并停止，不调用 provider。全库合计包括已软删除场次的记录，避免先删除再调用绕过预算。
- 边界：检查使用已记录的累计值，不预付/预估下一次费用；因此在阈值下方发起的最后一次调用仍可能把估算费用推过阈值，下一次会被拒绝。手填的 `DefenseSession.budget_limit` 继续按 D027 作为展示/观测阈值，不参与硬阻断；环境级硬上限另有显示。
- 记录口径：成功 ASR 调用以 `task_type="asr_transcription"` 写入 `ModelUsage`，provider/model/延迟来自实际结果，token 取上游 `usage`（缺失记 0），估算费用因没有用户确认的 ASR 单价而记 0。这样单场调用次数包含问题提取和语音转写；ASR 尚未计入真实费用。本轮仍不记录上游失败调用。
- API：`GET /sessions/{id}/usage` 增加 `model_call_limit`、`model_cost_limit`、`total_demo_budget`、`total_demo_estimated_cost`、`next_model_call_allowed`、`next_model_call_block_reason`；现有 `budget_limit` 与 `budget_exceeded` 字段保留原语义。
- 验证（2026-12-23）：新增 `backend/tests/test_model_budget_api.py` 6 项，并调整 `backend/tests/test_asr_provider.py` 断言上游 token 用量；全量后端 `82 passed, 3 warnings in 21.89s`，`ruff check app tests alembic` 通过。新增 `backend/app/services/model_budget.py`，导入和转写的 429 均在调用 Provider 前发生，全库费用检查包含已软删除场次；手动 `budget_limit` 两个字段保持原语义。前端 `SessionUsageResponse` 与调用统计组件显示下一次调用是否允许、硬上限和阻断原因，ESLint 无错误输出、`next build` 成功（Next.js 16.4.6，7 个页面）。开发库不需要迁移，Alembic `current`/`heads` 仍为 `b97021ef319e`，2 场次/60 组/79 题/78 答/218 转写/79 复习/0 重答/0 模型调用/0 反思，完整性检查通过、外键违例 0。未做独立 HTTP 预览或交互式浏览器点击，未新增付费调用，未读取私有样本、未 push。

## D032：记录失败的模型调用，补齐失败调用的观测

- 日期：2026-12-23
- 状态：接受
- 决策：补齐 FR-09 的“显示处理耗时和失败调用”。问题提取或 ASR 已经进入 provider 调用后抛出的用户可读错误，写入 `ModelUsage(status="failed")`；`ModelUsage.session_id` 改为可空，使尚未创建场次的导入失败也能保留一条全局失败记录。未配置密钥、音频为空/超限/格式不支持等尚未发起模型调用的前置错误不记录为模型失败。仍返回 502，仍不保存半成品场次或反思。
- 记录口径：成功/失败沿用同一个 `ModelUsage` 表和计数；失败记录保留实际 `task_type`、provider、模型名、耗时、用户可读错误，`input_tokens`/`output_tokens`/`estimated_cost` 记为 0（失败时可能拿不到上游用量，不把未知当已发生费用）。错误信息只使用现有用户可读文案，不保存原始发言、提示词、音频、密钥或上游响应。ASR 失败还会关联当前场次，因此单场 `calls`、`failed_count` 和调用次数能显示它；其 0 费用不改变估算费用与硬预算合计。
- 查询：新增 `GET /api/v1/model-usage/failures?limit=5`，返回 `{ total, failures }`；按 `created_at`、`id` 倒序，`limit` 允许 1–20。客户端可将没有场次的导入失败也展示出来；场次详情继续用原 usage 接口。
- 影响：新增一个 Alembic 迁移（`model_usages.session_id` 可空，撤销迁移时先清理无场次的失败记录以保证旧约束可恢复），新增只读失败列表路由、响应 schema 和首页“最近模型调用失败”面板；导入/转写路由在已尝试 provider 的异常分支记录失败后再返回 502。
- 不纳入本轮：真实供应商请求 ID、自动重试/幂等、失败账单对账、预付下一次费用、客户端取消、取消后的延迟保存、浏览器录音。
- 验证（2026-12-23）：新增 `backend/tests/test_model_failure_observability.py` 3 项（导入提取失败全局记录且不创建场次、ASR 失败关联当前场次、全局列表倒序与 limit 校验），迁移测试新增成功升级/降级且降级清理无场次失败记录；更新旧预算测试与迁移 HEAD。后端全量 `.\.venv\Scripts\python.exe -m pytest -q` 为 **86 passed, 3 warnings in 16.41s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。开发库先备份为忽略文件 `backend/runtime/dev.db.pre-d59b07b94084.bak`，再从 `b97021ef319e` 升级到 `d59b07b94084`；仍为 2 场次/60 组/79 题/78 答/218 转写/79 复习/0 重答/0 模型调用/0 反思，`integrity_check=ok`、外键违例 0，`model_usages.session_id` 允许 NULL。未做独立 HTTP 预览或交互式浏览器验证，未新增付费调用，未读取私有样本、未 push。

## D033：在反思面板内提供浏览器麦克风录音与暂停/重录

- 日期：2026-12-23
- 状态：接受
- 决策：补齐课程 MVP 的“录制或上传一段语音反思”。在现有 `frontend/src/components/reflection-panel.tsx` 内增加浏览器麦克风录音，使用 `navigator.mediaDevices.getUserMedia` 和 `MediaRecorder`；用户明确点击“开始录音”后才申请权限。保留本地音频上传作为不支持录音的浏览器和已有音频的退路。同一切片不新增后端表、字段、迁移或路由，继续使用现有 `POST /api/v1/questions/{question_id}/reflection/transcribe` 与 `AUDIO_RETENTION=转写后删除` 的请求内处理。
- 交互与状态机：开始录音后显示录音/暂停状态和计时，支持暂停、继续、停止并转写，以及放弃本次录音后重新录制；停止后把浏览器内存中的音频通过同一转写接口发送，结果只填入可编辑的“反思文字”。录音期间禁用保存、删除、上传和表单字段，避免状态交叉；离开面板、卸载组件或放弃录音时停止录音器并释放麦克风轨道。
- 边界：录音 MIME 优先选择浏览器支持的 `audio/webm;codecs=opus`，并回退到 `audio/mp4`/`audio/ogg` 等浏览器实际支持的值；后端继续做类型、10MB 大小、空文件和预算校验。录音不写入数据库、不保存对象存储地址、不提供回放，也不记录音频或转写内容到日志。权限拒绝、找不到麦克风、浏览器不支持或停止后无数据时显示中文可操作错误，不调用 Provider；是否支持录音以运行时能力检测为准。
- 验证（2026-12-23，已回填）：后端全量 `.\.venv\Scripts\python.exe -m pytest -q` 为 **86 passed, 3 warnings**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。在隔离 SQLite 副本上启动 8000/3000，用 headless Edge、CDP 真实点击和 Chrome fake media device 验证：页面加载时未申请麦克风，点击“开始录音”后 `getUserMedia` 调用数从 0 变为 1；计时从 00:00 到 00:01，暂停后保持 00:01，继续后到 00:02，重录后清零并重新计时且没有发送转写；停止后只发送 1 个 multipart POST（`reflection-recording-*.webm`，大于 1KB），stub 返回文本后填入可编辑 textarea。注入 `NotAllowedError` 时显示中文“未获得麦克风权限”，回到“开始录音”且没有“暂停”。未捕获异常 0、console error 0。E2E 使用独立副本与 stub，不调用真实 ASR、不保存音频，未写入开发库；未在真实物理麦克风上评估录音质量。未新增后端接口或迁移。

## D034：记录并展示复习历史

- 日期：2026-12-23
- 状态：接受
- 决策：补齐 P0 待复习队列“只保留最新状态”的缺口。新增 `ReviewEvent` 只追加事件表，每次成功调用 `POST /api/v1/questions/{question_id}/review`（包括自动创建首个任务的请求）都写入一条事件；新增只读 `GET /api/v1/review/history?limit=20`，返回最近的成功复习动作；在 `/review` 页展示最近历史。历史不替代现有 `ReviewTask`，不会改变到期时间、间隔或状态机。
- 数据：`ReviewEvent` 保存 `question_id`（外键、随问题删除）、本次 `result`、实际 `self_rating`（仅 completed）、记录时的 `due_at` 与 `interval_days` 快照、`reviewed_at`。事件不复用/不覆盖；API 复用现有 question/group/session 三个响应 schema。仅成功的更新产生事件，404/422 不产生；因组/题/场次软删除被排除而按现有规则不显示，恢复后再显示。非法请求或删除操作不写历史。额度、时间单位与时间序列沿用现有 UTC 约定。
- 查询：默认/最大 `limit` 分别 20/50，按 `reviewed_at` 倒序、`id` 倒序；返回最多 `limit` 条，不提供分页或编辑/删除历史。迁移只建新表，不伪造旧事件：开发库目前 0 个 `last_reviewed_at` 非空任务；从 D034 起记录，避免把无法确认的历史状态当成真实动作。
- 原因：`ReviewTask.last_reviewed_at`、`last_self_rating` 和 `status` 只保存最后一次结果，连续做 completed→skipped→pending 后无法回看。独立事件表是后续间隔重复/效果评估的基础，且比给任务加 JSON 数组更易查询和迁移。
- 影响：新增一个 Alembic 迁移、`ReviewEvent` 模型、`ReviewHistoryEntryResponse`、`GET /review/history` 和 `/review` 上的历史卡片；`ReviewQueue` 在成功更新后通知历史刷新。不引入定时任务、自动调难度、账号或同步。
- 不纳入本轮：修改间隔算法、按题统计正确率/薄弱度、把重答纳入复习历史、历史删除/导出、历史回填、复习提醒。
- 验证（2026-12-23，已回填）：后端全量 `.\.venv\Scripts\python.exe -m pytest -q` 为 **89 passed, 3 warnings in 19.44s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。新增 `backend/tests/test_review_history_api.py` 2 项，覆盖每次成功标记追加事件、completed/skipped/pending 的字段和顺序、limit 校验、未知或已删除的问题不写事件以及软删除过滤；`test_migrations.py` 增加 `f7dc23021300` 升降级与旧数据保留断言。隔离 SQLite 副本上用 headless Edge + CDP 验证：从 79 条任务、空历史开始，点击“标记已掌握”后同页出现 1 条历史、任务状态仍在且未整页刷新；同时历史 API 返回 1 条、completed 任务为 1 条。开发库备份后从 `d59b07b94084` 升级到 `f7dc23021300`，数据计数不变且 `integrity_check=ok`、外键违例 0。E2E 使用隔离副本与 stub，不调用 LLM/ASR，未保存音频。未验证大数据量分页、历史导出或删除、并发。

## D035：修复 Docker 启动路径并排除构建上下文中的本地敏感文件

- 日期：2026-12-23
- 状态：接受（容器链路于 2026-12-24 实测完成，见下方回填）
- 问题：`infra/docker-compose.yml` 文档的启动方式直接运行 API 镜像，但旧 `backend/Dockerfile` 没有复制 `alembic.ini`/`alembic/`，也没有在启动前迁移；全新的 PostgreSQL 因而没有业务表。Next 的 `NEXT_PUBLIC_API_URL` 在构建时内联，旧 compose 只在运行时传递，覆盖会被忽略（当前回退值恰好是 localhost）。后端 `.dockerignore` 也未排除 `.env`、运行时数据库目录和本地密钥文件，后端曾明确依赖本地 `.env`。
- 决策：后端镜像显式复制 Alembic 配置与迁移，增加 `/usr/local/bin/docker-entrypoint.sh` 先执行 `alembic upgrade head` 再 `exec` uvicorn；只对数据库暂时不可用的迁移失败做有上限的重试，重试耗尽或真实迁移错误以非零退出。compose 等后端健康检查通过后再启动 web；前端以 Docker build arg 注入 `NEXT_PUBLIC_API_URL`，运行时变量不能代替构建时值。
- 构建上下文：`.dockerignore` 排除 `.env*`（保留 `.env.example`）、`*.enc`、运行时数据和缓存，前端排除 `runtime` 与本地环境文件，避免把本地开发密钥、浏览器配置或数据库副本送进构建上下文。默认仍用 Mock Provider；不把真实密钥写入镜像或 compose 文件，不增加新的服务或云依赖。
- 范围：属于课程 MVP 的“能通过 Docker 启动”交付前置工作；不会把没有任何容器引擎时的静态检查说成容器已启动。可行时用项目内的临时 PostgreSQL 实例验证迁移与 API 启动，Docker/PG 的最终容器验证仍需容器引擎。
- 验证（2026-12-23，已回填）：后端全量 `.\.venv\Scripts\python.exe -m pytest -q` 为 **93 passed, 3 warnings in 26.50s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。新增 `backend/tests/test_deployment_artifacts.py` 4 项，覆盖迁移文件与启动顺序、compose 的健康依赖与构建参数、前端构建期内联和 `.dockerignore` 排除项。
- 入口验证：在隔离空 SQLite 库上运行真实的 `docker-entrypoint.sh`：先以 `alembic upgrade head` 从空库迁到 `f7dc23021300 (head)`，再执行传入命令，输出 `entrypoint-real-ok` 且退出码为 0。验证时用项目 venv 的 Alembic 控制台入口（本轮重装该入口已修复其静默退出），没有修改运行应用代码绕过启动脚本。
- 当时未验证与边界（2026-12-23）：本机没有 Docker 引擎，未构建镜像、未启动三服务容器，也未验证迁移暂时失败后的重试等待时间；SQLite 入口验证不等于 PostgreSQL 或 Docker 容器启动成功。未改动开发库，未新增 LLM/ASR 调用，未读取私有样本，未 push。功能提交 `8bbedde`。
- 容器验证（2026-12-24，D035 回填）：用户在重启后提供 WSL 2 Ubuntu 26.04.1 LTS（Linux 内核 6.18.40.1-microsoft-standard-WSL2）并恢复执行。在该发行版内安装 Docker Engine 29.1.3 与 Compose 2.40.3+ds1；Windows 主机仍没有 Docker。直接构建 `/mnt/e/软件工程-ai面试/infra` 时，BuildKit 被旧 `backend/.pytest_cache` 的 Windows ACL 拒绝 `xattr`（`.dockerignore` 已排除该目录；未删改原目录或绕过权限）。用 `git archive HEAD` 将干净的 `874a796` 导出到 `/tmp/d035-verify-context`（ext4）后构建；Docker Hub 直连超时，经 WSL Docker daemon 的 `registry-mirrors` 拉取。以上是本机环境处理，不是仓库代码或业务数据修改。
- 容器链路结果：在 `/tmp/d035-verify-context/infra` 执行 `docker compose -p d035verify build` 成功生成 API（306 MB，Python 3.13-slim）和 Web（1.52 GB，Node 24-alpine）镜像；`docker compose -p d035verify up -d --wait --wait-timeout 240` 后 PostgreSQL 16.16、API、Web 容器均启动并通过健康检查。空卷由 API 容器的真实入口执行全部 13 个 Alembic 迁移到 `2f8937f32558 (head)`，`GET /api/v1/health` 返回 200（`service=Interview Reflection API`、`version=0.1.0`），`GET http://127.0.0.1:3000/` 返回 200（25,357 字节，含“答辩错题本”）。
- 容器内业务冒烟：以 Mock 导入合成“校园二手交易平台答辩复盘”返回 201（1 场、4 组、7 题）；对首题完成复习（`completed`、自评 4、间隔 1 天）返回 200，文字重答返回 200 并生成 1 条 `retry_answers`；验收后 PostgreSQL 计数为 1 场、14 条转写、4 组、7 题、7 条复习任务、1 条复习事件、1 条重答、1 条模型用量（`extraction`/`mock`/`mock-rule-v1`/`success`/702 输入、1102 输出/0.000000 费用）。API 容器没有 LLM/ASR 密钥环境变量，未调用真实付费服务。Windows headless Edge 打开 3000 首页并查看 `backend/runtime/d035-web.png`：页面显示导入场次、“API 正常，版本 0.1.0”、待复习 6、本周已掌握 1、调用 1 次及 702/1102 token/0.000000 估算费用。
- 收尾与边界：容器日志无 Traceback/ERROR；`docker compose -p d035verify down -v --remove-orphans` 后三容器、项目卷和网络已删除，8000/3000/5432 无监听；镜像保留以便复现，构建上下文在 `/tmp/d035-verify-context`。切片无代码/测试变更；开始基线 **111 passed, 3 warnings in 26.25s**，文档同步前再次 **111 passed, 3 warnings in 27.13s**，`ruff check app tests alembic`、前端 ESLint 和 Next build（Next.js 16.4.6，7 页）均通过。`backend/runtime/dev.db` 前后 SHA256 相同（`D7846983…A7176BE8`，557,056 字节，mtime 2026-12-23T21:59:09+08:00）；未读取私有样本，未 push。`npm ci` 构建日志提示现有锁文件有 2 个漏洞（1 low、1 critical），本轮未升级依赖或做漏洞处置；不把镜像构建通过等同于依赖审计通过。并发、长时间运行和迁移失败重试等待仍未验证。

## D036：把时间戳列改为带时区的 UTC（PostgreSQL 部署实测修复）

- 日期：2026-12-23
- 状态：接受
- 问题：D035 的 PostgreSQL 16.6 干净库能迁到 `f7dc23021300`，但 `POST /api/v1/sessions/import` 返回 500：`asyncpg` 报 `can't subtract offset-naive and offset-aware datetimes`，INSERT 把 aware UTC 值绑到 `TIMESTAMP WITHOUT TIME ZONE` 列。SQLite 不暴露类型时区差异；实际 19 个时间列都是 `timestamp without time zone`，而 docs/08 已写成 `timestamptz`。
- 决策：把模型里的时间列统一显式声明为 `DateTime(timezone=True)`，新增 Alembic 迁移把这 19 列从 PostgreSQL 的 `timestamp without time zone` 改为 `timestamp with time zone`；已有值按 UTC 解释（`USING "列名" AT TIME ZONE 'UTC'`），不丢失数据。降级反向转回 UTC 的 naive 值。API 字段名和业务语义不变，默认仍为 aware UTC `utc_now()`。SQLite 不保存时区，模型在 SQLite 上的读写行为保持兼容，迁移在该方言上不执行破坏性 DDL。
- 范围：这是 D035 PostgreSQL 部署验证发现的兼容性缺陷修复，不改查询/排序语义，不新增接口或业务字段，不引入第三方依赖。涉及 `backend/app/models/session.py`、一个新 Alembic 迁移和迁移/数据库回归测试，并同步 docs/08、docs/13、docs/03、CHANGELOG 与部署验证记录。
- 验证（2026-12-23，已回填）：后端全量 `.\.venv\Scripts\python.exe -m pytest -q` 为 **94 passed, 3 warnings in 29.06s**，`ruff check app tests alembic` 通过；新增迁移元数据断言检查 19 个时间列均为带时区类型。在临时 PostgreSQL 16.6 上，从空库升级 13 个迁移到 `2f8937f32558 (head)` 后 19 个时间列全部为 `timestamp with time zone`；`LLM_PROVIDER=mock` 下健康检查 200、合成文字导入 201、重答以外的既有路径可读、复习 `POST` 200 且历史返回带 `Z` 的 UTC 时间。降级到 `f7dc23021300` 后写入 naive `2026-12-23 10:00:00`，再升级读出 `2026-12-23 18:00:00+08`，证明按 UTC 转换且数据不丢失。SQLite 全量测试与迁移升降级、旧数据保留测试继续通过。
- 未验证与边界：本机仍无 Docker 引擎，未构建镜像或启动三服务容器；临时 PostgreSQL 单实例验证不等同于 Docker、并发或长时间运行验证。开发库 `backend/runtime/dev.db` 未改动；未调用真实 LLM/ASR（使用 mock），未读取私有样本，未 push。功能提交 `0f02ad8`。

## D037：JSON 完整导出版本 2 纳入反思与复习历史

- 日期：2026-12-23
- 状态：接受
- 问题：D030 的文字反思和 D034 的只追加复习历史已经入库，但单场 JSON 与全库 JSON 备份仍只输出回答、复习任务和重答，遗漏反思文字与复习事件；用户用备份恢复或迁移时无法带走这两类人工成果。
- 决策：将单场与全库 JSON 的 `export_version` 都升为 `2`，在每道问题的 JSON 内新增 `reflection`（不存在时为 `null`）和 `review_events`（没有事件时为 `[]`）。反思输出 `id`、`question_id`、`audio_reference`、`transcript`、`self_rating`、`key_reason`、`next_action`、`created_at`、`updated_at`；复习事件输出 `id`、`question_id`、`result`、`self_rating`、`due_at`、`interval_days`、`reviewed_at`。时间沿用 `_iso_datetime` 的 UTC `Z` 格式。事件按 `reviewed_at`、`id` 升序稳定输出，便于阅读和比对；不改变历史 API 的倒序展示。
- 范围与边界：只扩展现有只读 JSON 备份，不新增导入恢复接口、数据库迁移或前端页面。主动排除的录音本体、密钥和内部音频存储引用继续不输出；`audio_reference` 仍按既有字段输出（正常为 `null`）。软删除场次、问题组和问题中已随备份带出的反思与历史继续保留，查询加载选项补齐 `Question.reflection` 与 `Question.review_events`，避免异步渲染时触发懒加载。
- 原因：只输出当前最新 `ReviewTask` 会丢失多次复习动作，反思也只存在于单独接口中；完整备份应涵盖持久化的用户人工内容。版本号同步递增，避免旧字段约定被静默改变。
- 验证（2026-12-23，已回填）：后端全量 `.\.venv\Scripts\python.exe -m pytest -q` 为 **94 passed, 3 warnings in 20.32s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。扩充既有导出测试：单场完整快照包含反思的关键字段与 `audio_reference`、按 `reviewed_at`/`id` 排序的 4 条复习事件，已软删除问题的反思和事件仍保留，其他问题为 `reflection=null`、`review_events=[]`；全库备份的已删除场次同样包含两项并与单场一致；两个顶层 `export_version` 断言更新为 2。`_session_full_export_load_options` 通过 `selectinload` 加载两项关系，避免异步懒加载。未新增迁移、未改前端或开发库，未调用真实 LLM/ASR，未读取私有样本；未验证导出导入恢复。功能提交 `632a7d2`。

## D038：问题卡可人工修正考察方向与严重度

- 日期：2026-12-23
- 状态：接受
- 问题：FR-04 要求“用户可以修改分类和状态”，但当前 `PATCH /api/v1/question-groups/{group_id}` 只接受问题组标题、问题文本和回答文本。提取器给出的 `intent_codes`（考察方向）与 `severity`（严重度）会直接出现在问题卡、跨场次主题和复习队列中，自动识别错误时用户无法在问题卡内纠正。`question_type` 与 `depth`/父子追问结构绑定，`status` 属于复习流程状态（已有独立复习接口），本轮不把它们当作普通文本字段改写。
- 决策：扩展现有问题卡 PATCH，不新增路由、表或迁移。`QuestionCardUpdate` 增加可选的 `intent_codes` 与 `severity`；省略字段表示不修改。提交的考察方向必须是非空、去重且全部来自现有 7 个允许值（`INTENT_CODES`），严重度限制为 1–5 的整数。问题修改的“至少提供一个可修改字段”校验同步纳入这两个字段；未知问题、跨组问题或已删除问题的原子拒绝规则保持不变。
- 编辑语义：仅当值确实改变时写入并置 `is_user_edited=True`、更新 `question.updated_at`；未改变的值不写库、不误标为人工修改，整次请求无有效变化时原样返回且不提升问题组 `updated_at`。不修改题文、回答、父链、`depth`、`question_type` 或原始转写。
- 前端：问题卡编辑态为每道题显示 7 个考察方向复选框和 1–5 严重度选择，仍使用同一个编辑/保存动作与差异提交；数组按集合比较，避免只改变顺序时发送无意义 PATCH。问题组“优先级”是独立的组级字段，本轮不随题目严重度联动。
- 不纳入本轮：修改问题类型/追问结构、直接修改复习状态、批量编辑、编辑历史、AI 重新分类、备注/证据缺口字段。
- 验证（2026-12-23，已回填）：后端全量 `.\.venv\Scripts\python.exe -m pytest -q` 为 **96 passed, 3 warnings in 31.91s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。`test_question_groups_api.py` 共 9 项测试，新增考察方向多选、严重度 1–5、非法/空值、跨组或已删除问题原子拒绝、原值 no-op 不误标人工修改等断言。在隔离 SQLite 副本上用 headless Edge/CDP 实际打开问题卡，将考察方向改为 `evidence`、`ownership`、`theory`，把严重度从 4 改为 5 并点击保存后，API 与刷新后的页面均返回上述值和 `is_user_edited=true`；原值保存不误标。未新增迁移，开发库未改动（仍为 `f7dc23021300`），未调用真实 LLM/ASR，未读取私有样本，未 push。功能提交 `e103352`。

## D039：跨场次模型调用与估算费用总览

- 日期：2026-12-24
- 状态：接受
- 问题：FR-09 已支持单场调用统计、调用前硬上限和最近失败记录，但首页只有最近一个场次的用量，无法回答“所有场次累计调用了多少次、花了多少、费用集中在哪类任务”。用户已确认演示总预算，跨场次汇总也需要与 D031 的全库预算口径一致。
- 决策：新增只读 `GET /api/v1/model-usage/summary`，直接聚合 `ModelUsage`，不新增表、迁移或写入接口。统计范围包含已软删除场次的调用、失败调用和 `session_id IS NULL` 的未创建场次失败，因为 D031 的全库估算费用与 D032 的全局失败面板都已经使用这个范围；被删除或落库失败的调用不应从费用视图消失。
- 返回内容：总计包含调用数、成功/失败数、有调用的场次数（`session_count`）、输入/输出 token、估算费用和总耗时；`by_task_type` 按 `task_type` 给出相同口径的分组；另返回 `total_demo_budget`、`remaining_demo_budget` 和 `demo_budget_reached`。`remaining_demo_budget` 为 0 时表示余额已用尽，不负数；`demo_budget_reached` 与调用前硬上限的 `>=` 判定一致。
- 边界：估算费用只求和已记录字段，不代表供应商账单，也不会推断 ASR 单价；不做时间窗口、按场次明细或图表库，不返回错误全文、提示词、转写文字或密钥。本切片只读统计，不改变预算拦截、单场用量或失败列表。
- 验证（2026-12-24，已回填）：后端全量 `.\.venv\Scripts\python.exe -m pytest -q` 为 **99 passed, 3 warnings in 20.78s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。新增 `backend/tests/test_model_usage_summary_api.py` 3 项，覆盖空库、含已软删除场次与无场次失败的总计、按 `task_type` 分组和预算达到口径。隔离 SQLite 副本上以 `LLM_PROVIDER=mock` 启动 API 与生产构建前端，导入一段合成问答后 `GET /api/v1/model-usage/summary` 返回 1 次成功调用、1 个场次、105 输入 token、204 输出 token、0.000000 估算费用和 20.000000 演示预算余额，`by_task_type` 含 `extraction`；headless Edge DOM 确认首页总览卡片、问题提取分组与口径说明可见。未新增表或迁移，未改 `backend/runtime/dev.db`，未调用真实 LLM/ASR，未读取私有样本，未 push。

## D040：已软删除场次可由用户确认后永久擦除

- 日期：2026-12-24
- 状态：接受
- 问题：D022 提供的是软删除，只把场次从复盘和练习入口隐藏；原始转写、问题卡、回答、反思、重答和复习历史仍保存在数据库里。FR-10 要求隐私性删除，但直接做“一键清空”误删代价高，也没有回收站之外的可恢复备份。
- 决策：新增 `POST /api/v1/sessions/{session_id}/purge`，只允许擦除已软删除的场次。请求体为 `{"confirm_title": "场次原标题"}`，必须与数据库中的标题完全一致；用户需先在已删除场次列表中点击“永久擦除”，再输入标题并再次确认。该动作不新建表、不新增迁移，也不改变现有删除/恢复接口；`GET /sessions?include_deleted=true` 不再返回已擦除场次，重复擦除或尝试恢复返回 404。
- 校验与错误：未知场次 404；仍为活跃状态 409（必须先软删除）；`confirm_title` 缺失、空白或超过 200 字 422；标题不一致 400，且不改变任何数据。确认成功后返回 `{"session_id": "...", "purged": true}`。
- 数据清理范围：删除该场次的原始转写、问题组（含已软删除项）、所有问题（含追问与已软删除项）、回答、待复习任务、复习历史、重答和反思。SQLite 当前没有依赖外键强制级联，因此服务端按子表到父表顺序显式删除，并在同一个数据库事务提交；不依赖 ORM 延迟加载或数据库方言行为。当前没有持久化音频文件，因此不执行文件系统删除。
- 费用记录：`ModelUsage` 不物理删除，而是把该场次的 `session_id` 设为 NULL、清空 `error_message`，保留任务类型、token、估算费用与延迟；因此 D031 的全库估算费用和 D039 的总调用/Token/费用不会因擦除降低。已经无场次的失败记录不处理；D039 的 `session_count` 会相应减少，文档要明确“有调用的场次数”不等于保留内容场次数。
- 前端：在“已删除的场次”中增加“永久擦除”入口，只有用户输入与当前场次完全一致的标题后才能提交；进入确认区和点击确认是两个明确动作，取消不发起请求，失败时显示后端错误并保留列表。
- 不纳入本轮：保留期自动清理、恢复密钥、备份导入/还原、对象存储文件删除、账号权限或操作审计。
- 验证（2026-12-24，已回填）：后端全量 `.\.venv\Scripts\python.exe -m pytest -q` 为 **101 passed, 3 warnings in 21.92s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。新增 `backend/tests/test_session_purge_api.py` 2 项，覆盖活跃 409、未知 404、错误标题 400、缺字段/空白/超长 422、全部子表清空、同场 `ModelUsage` 脱钩且费用保留、另一场次与无场次失败记录不受影响。隔离 SQLite 副本上以 `LLM_PROVIDER=mock` 启动 8000/3000，用 soft-deleted 场次通过 headless Edge/CDP 实际点击验证：确认区展开、错误标题时按钮保持禁用、原标题匹配后可提交；成功后列表消失、`GET` 与恢复均 404、整页刷新后不再出现，并检查了不可恢复与费用记录保留文案。未新增表或迁移，`backend/runtime/dev.db` 仍为 `f7dc23021300`；未调用真实 LLM/ASR，未读取私有样本，未 push。功能提交 `ad7728d`。

## D041：单场 JSON 备份导入为可编辑的新副本

- 日期：2026-12-24
- 状态：接受
- 问题：D037 的单场和全库 JSON 备份已经包含文本、反思、复习历史等完整数据，但没有导入入口；用户导出后无法回到应用继续编辑或复习，备份只能作为只读存档。
- 决策：新增 `POST /api/v1/sessions/import-backup`，接收单场完整导出的 JSON（`export_version=2`，顶层包含 `session`），并创建一个新的可编辑场次。不新增表、迁移或第三方依赖。全库导出（顶层 `sessions`）不在本轮范围内，返回 422；不静默降级旧版 `export_version=1`。
- 副本语义：每次导入都重新生成场次、转写、问题组、问题、回答、复习任务、复习事件、重答、反思和模型用量记录的全部 UUID，并重映射 `session_id`、`group_id`、`question_id`、`parent_question_id` 等引用。不覆盖或合并已有场次；同一文件导入两次会产生两个相互独立的副本。保留文本、分类、严重度、人工修订标记、原始时间戳、场次预算、场次状态（仅活动场次），以及问题组和问题的软删除标记、复习与重答历史等字段；`exported_at` 不写入数据库。
- 不触发 AI：导入只恢复已保存的结构化内容，不调用 LLM/ASR，不检查调用配额，也不把恢复动作记成新的模型调用；备份中的 `ModelUsage` 原样恢复（新 ID、新场次引用），因此其 token、估算费用和延迟继续进入 D031/D039 的预算口径，这是恢复完整历史的一部分。
- 校验：要求 `export_version=2`；各层父引用与外键必须互相一致、同一场次的问题父链不得悬空或成环、同一场次内问题 ID 与题组编号、转写序号不得重复。未知、缺失、非法值或软删除场次的单场备份以 422 拒绝，不留下部分写入；同一事务完成。错误不泄露密钥或本地路径。
- 前端：首页“数据备份”区域增加“导入单场 JSON 备份”文件选择与说明；选中文件后只在浏览器解析 JSON 并向 API 提交，成功后显示新场次链接并刷新首页，失败显示后端错误；不上传或保存原始备份文件，不新增多文件批量导入。
- 不纳入本轮：全库批量导入、覆盖式还原、备份文件加密、撤销导入、修复旧版本备份、对象存储音频文件恢复。
- 验证（2026-12-24，已回填）：新增 `backend/tests/test_session_backup_import_api.py` 2 项，覆盖完整副本导入与原场次保留、未知字段、重复编号/ID、悬空或成环父链、已软删场次等非法输入（422，不写入）。后端全量 `.\.venv\Scripts\python.exe -m pytest -q` 为 **103 passed, 3 warnings in 22.05s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。隔离 SQLite 副本导入前后为 2→3 场次，副本再导出仍为 `export_version=2`、20 组且结构一致；headless Edge/CDP 文件选择提交后出现成功提示与新场次链接，整页刷新后仍在且文件输入重置。未改 `backend/runtime/dev.db`，未调用真实 LLM/ASR，未读取私有样本，未 push。功能提交 `a1b80c7`。

## D042：问题卡问题类型人工纠错

- 日期：2026-12-24
- 状态：接受
- 问题：`docs/07` 的 FR-04 要求用户可以人工修改分类；问题卡已可编辑文本、回答、考察方向和严重度，但 `question_type` 仍只能来自导入/提取结果，用户的显式分类无法纠正。问题类型也影响复习队列的类型筛选。
- 决策：扩展现有 `PATCH /api/v1/question-groups/{group_id}`，在问题卡更新项增加可选的 `question_type`，只接受 `main`、`follow_up`、`clarification` 三个值；仅当类型真实变化时更新字段、`updated_at` 并置 `is_user_edited=True`。不新增表、迁移或外部依赖，不改变问题父链、`depth`、问题序号、问题文本或原始转写；用户只能改“这张卡是什么类型”，不能通过它移动层级。
- API：`QuestionCardUpdate` 增加 `question_type?: main|follow_up|clarification`；`QuestionGroupUpdateRequest` 的“至少一个字段”和逐题“至少一个字段”校验均纳入类型。未知类型、空白值或非法未知字段仍返回 422；不存在的组/问题 404；并发或跨组引用沿用现有 409/原子回滚语义。`GET /api/v1/review-tasks` 的 `question_type` 筛选同步接受 `clarification`。
- 前端：问题卡编辑区每条问题增加类型下拉框（主问题 / 追问 / 澄清），类型作为草稿和差异 payload 的一部分；只有真实改变才启用保存并在成功后显示现有“已人工修改”标记。复习队列的类型筛选与问题类型标签同步支持 `clarification`；“主问题/追问”按层级显示的结构标签保持不变。
- 不纳入本轮：缺口（gap）编辑、掌握状态独立字段、备注字段、批量重分类、修改父子关系或调整深度、AI 自动重分类。
- 验证（2026-12-24，已回填）：新增 `backend/tests/test_question_groups_api.py::test_patch_question_type_and_review_filter` 并扩充非法类型覆盖（问题卡 API 测试共 10 项）；后端全量 `.\.venv\Scripts\python.exe -m pytest -q` 为 **104 passed, 3 warnings in 22.82s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。隔离 SQLite 副本上用 headless Edge/CDP 实际点击将问题类型由 `main` 改为 `clarification`，保存后页面显示“类型：澄清”和“已人工修改”，GET 与整页刷新一致，`question_text`、`depth` 未变；`/review` 的类型筛选出现“澄清”，过滤后只有 1 条澄清任务。未新增表、字段或迁移，开发库未改动；未调用真实 LLM/ASR，未读取私有样本，未 push。功能提交 `78018e2`。

## D043：跨场次复习重点聚合

- 日期：2026-12-24
- 状态：接受
- 问题：D026 的跨场次高频主题只回答“哪些考察方向出现得多”，不反映相应问题是否仍未掌握、严重度多高；复习队列虽能按单题筛选，但用户无法快速看出哪一类问题最值得先补。
- 决策：新增只读接口 `GET /api/v1/review/focus`，按 `Question.intent_codes` 汇总活跃问题上的复习任务。`pending` 与 `skipped` 均算“未掌握”，`completed` 算已掌握；“高严重度”沿用现有 `severity >= 4`；`session_count` 统计该方向未掌握问题所在的活跃场次数。返回 `code`、`label`、`question_count`、`pending_count`、`skipped_count`、`completed_count`、`unmastered_count`、`high_severity_unmastered_count`、`session_count`，只展示 `unmastered_count > 0` 的方向，按高严重度未掌握数、未掌握数、问题总数降序和 `code` 升序排列。
- API 与边界：`limit` 默认 5、范围 1–20，越界 422；同一问题重复的意图代码去重、每题只计一次；场次、问题组或问题已软删除时不计入，恢复后重新计入。`review_task` 缺失的活跃问题不凭空生成任务；不返回题目、回答或用户数据正文。未知意图代码使用原代码作为标签，与 D026 一致。
- 前端：`/review` 在“跨场次高频主题”下方新增“复习重点”卡片，展示前 5 个未掌握方向及待复习/先跳过、高严重度未掌握数、涉及场次数；支持刷新、空态和失败提示，并在当前页完成复习动作后刷新。文案明确它是基于现有状态与严重度的复习优先级，不是 AI 能力评分或语义诊断。
- 不纳入本轮：AI 自动判定薄弱点、权重学习、按自评分排序、个性化计划、编辑意图标签、新表/迁移、调用 LLM/ASR。
- 验证（2026-12-24，已回填）：新增 `backend/tests/test_review_focus_api.py` 2 项，覆盖意图标签去重、状态与严重度聚合、排序/limit、完成或跳过后剔除/重算、非法 limit；后端全量 `.\.venv\Scripts\python.exe -m pytest -q` 为 **106 passed, 3 warnings in 23.43s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。隔离 SQLite 副本上以 headless Edge/CDP 实际点击第一道待复习题的“标记已掌握”：`/review` 的“复习重点”在页内从“个人贡献 79 个未掌握 · 55 个高严重度 · 2 个场次”刷新为“78 个未掌握 · 54 个高严重度 · 2 个场次”，任务数 79→78，API 显示该题 `completed`、其余意图方向同步减 1，整页刷新后仍一致；`limit=0` 与 `limit=21` 返回 422。未新增表、字段或迁移，开发库未改动；未调用真实 LLM/ASR，未读取私有样本，未 push。

## D044：全库 JSON 备份导入为独立新副本

- 日期：2026-12-24
- 状态：接受
- 问题：全库只读 JSON 备份（D028）已经能导出全部场次（含软删除内容与复习/反思历史），但只能靠单场导入（D041）逐条恢复；用户换机或重建演示库时，需要逐个打开备份文件，不能一次性恢复自己的全库副本。
- 决策：新增 `POST /api/v1/export/import`，只接受现有 D028/D037 全库导出格式（`export_version=2`、`session_count`、`includes_deleted_sessions`、`sessions` 及每条的完整子结构）。每条场次记录都生成全新的 UUID 并作为独立副本追加，不覆盖或合并任何已有场次；保留源场次的标题、状态、`deleted_at`、问题/回答/复核历史/反思/转写与模型用量。所有记录只在同一事务提交，任何一条校验或写入失败都回滚，不留下部分导入。
- API 与边界：顶层 `session_count` 必须等于 `sessions` 数量；源场次 ID 必须唯一；`includes_deleted_sessions=false` 却含已删除场次时返回 422；每条记录沿用 D041 的父子引用、重复 ID、题号等完整性校验并禁止未知字段；空清单（`session_count=0`）允许导入 0 条。成功返回 201 和 `imported_session_count`、`imported_deleted_session_count`、`imported_session_ids`；不存在的文件/损坏 JSON 返回 422，不写入也不触碰现有数据。无需数据库迁移，不调用 LLM/ASR。
- 前端：首页“数据备份”卡新增“导入全库 JSON 备份”的文件入口，独立于单场导入；上传后显示成功的新场次数与保留已删除状态的条数，刷新场次、复习重点、调用统计等数据，失败时保留原页面并给出可读错误。不会自动恢复软删除记录为可见状态，也不会去重或按标题匹配。
- 不纳入本轮：覆盖/合并现有场次、导入历史、压缩包或超大文件流式/异步处理、加密密码、全库导出格式版本迁移。
- 验证（2026-12-24，已回填）：新增 `backend/tests/test_library_backup_import_api.py` 5 项，覆盖活动场次与已删除场次的完整副本及子项软删除状态、反思/重答/复习事件/模型用量等全部子结构、原数据与 ID 引用隔离、活动场次快照、空快照、旧版本/缺字段/计数不符/未知字段/单场格式/源场次 ID 重复/已删标记矛盾/重复编号与 ID/悬空或成环父链/非法重答序号等 422 不写入，以及插入中途失败后整批回滚（相关表计数不变）。后端全量 `.\.venv\Scripts\python.exe -m pytest -q` 为 **111 passed, 3 warnings in 24.44s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。隔离 SQLite 副本以 headless Edge/CDP 经文件选择导入 `runtime/d044-source-backup.json`：2 个新场次（1 活跃、1 已删）成功创建，全库从 2 场/79 题/218 转写/1 反思/1 复习事件增至 4 场/158 题/436 转写/2 反思/2 复习事件；页面显示“已导入 2 个新场次，其中 1 个保留为已删除场次。”并立即刷新活跃与已删除列表、复习重点、待复习任务和调用统计，整页刷新后仍在。导入后原场次导出不变，活动/已删副本去 ID 后与各自源一致且 UUID 全部不相交；活动-only 快照与空快照由 API 测试覆盖。未新增表、字段或迁移，开发库未改动；未调用真实 LLM/ASR，未读取私有样本，未 push。功能提交 `66ba834`。

## D045：课程两周 MVP 演示视频

- 日期：2026-12-24
- 状态：接受
- 问题：`docs/13-project-status-and-roadmap.md` 第 7 节要求“有一份自动化评估和演示视频”。D025 的离线评估和后续隔离库 E2E 已有证据，但仓库一直没有可直接观看的演示成片；制作视频也不应以读取私有样本、扩大真实付费调用或先安装 Docker 权限为前提。
- 决策：新增 `assets/demo/d045-mvp-demo.mp4`（3 分 55 秒、1920×1080、30fps、H.264/AAC）及封面 `assets/demo/d045-mvp-cover.png`；用 13 个分镜的讲解式演示呈现课程两周 MVP 的学习闭环。11 个页面画面来自实际 Next.js 页面，但部分重答、反思、复习历史与复习队列状态事先写入隔离库；它不是从空白开始的鼠标操作录播。`assets/demo/d045-demo-storyboard.json` 保留 13 段旁白稿，`assets/demo/README.md` 说明素材口径与边界。
- 数据与边界：演示只用本轮新写的合成答辩“校园二手交易平台答辩”、隔离 SQLite 数据库、`LLM_PROVIDER=mock` 和本地页面；不读取 `assets/references/private/`，不调用真实 LLM/ASR、不产生付费、不生成或保存反思音频，不改 `backend/runtime/dev.db`。视频为讲解式状态走查，不证明真实 AI 语义质量、真实物理麦克风录音质量、Docker 容器启动或全部流程的交互式 E2E。旁白由本机 Windows 中文语音合成，未做人工听审。
- 验证：`assets/demo/d045-mvp-demo.mp4` 为 17,856,225 字节、3:55.09；ffprobe 显示 1920×1080/30fps、H.264 High/yuv420p、AAC LC 单声道 48kHz。ffmpeg 完整解码退出码 0，volumedetect 平均 -25.7 dB、峰值 -1.5 dB；抽取编码后 9.18s/48.05s/138.33s/225.58s 四帧确认标题、导入、对比与结语；11 张预渲染页面截图与 13 个分镜均逐张查看。视频制作使用本地 venv 的 Pillow 13.0.0、imageio-ffmpeg 0.8.2（ffmpeg 9.0.2）和本机 Windows 中文语音，未把它们写入应用依赖清单。切片开始后端全量 `.\.venv\Scripts\python.exe -m pytest -q` 为 **111 passed, 3 warnings in 34.96s**，`ruff check app tests alembic` 通过；本轮不改后端代码或测试。文档同步前最终复跑为 **111 passed, 3 warnings in 23.62s**，Ruff、ESLint、Next build 均再次通过。前端修正首页“最近复盘”空态文案后，ESLint 无错误输出、`next build` 成功（Next.js 16.4.6，7 个页面）。隔离库（`backend/runtime/mvp-demo-d045.db`）预置合成学习状态并截图，完成后停止临时服务，开发库未改。
- 边界与 Git：不新增 API、表、字段、迁移、后端依赖或真实 Provider 调用；不把这支合成数据、预置状态的视频当作真实交互录播、真实语音质量或真实语义质量评估。封面 173,610 字节；素材与首页文案小修提交 `eecbe2a`（5 files changed, 129 insertions(+), 1 deletion(-)）。未 push；未读取私有样本。

## D046：课程两周 MVP 九条验收通过

- 日期：2026-12-24
- 状态：接受
- 问题：D045 演示视频和 D035 Docker Compose 容器链路实测完成后，需要按用户指定的课程两周 MVP 范围做最终验收；长期完整产品、发布级质量验证和 P1/P2 增强不应继续阻断本轮目标。
- 决策：以 `docs/13-project-status-and-roadmap.md` 第 7 节“同时满足”的九条为课程两周 MVP 完成条件，逐条核对后全部具备可复现证据，判定课程两周 MVP 功能验收通过（9/9）。该结论只覆盖课程项目的最小功能闭环，不把真实语义质量、真实物理麦克风、真实账单、全流程交互 E2E 或并发长跑宣称为已验证。
- 逐项证据：
  1. 文字问答导入：文字导入 API/解析与隔离库 HTTP；D044 全库备份导入和 D035 容器内导入（1 场、4 组、7 题、14 条转写）覆盖后续路径。
  2. 问题组与追问链：D025 的 3 份合成样本离线回归（10 个期望问题、4 条追问链）与 D029 的真实 LLM 结构化提取。
  3. 问题卡编辑：D015 的文本编辑、D038 的考察方向/严重度纠错、D042 的问题类型纠错，以及对应的 headless Edge/CDP 实际点击与刷新验证。
  4. 语音反思：D030 的本地音频上传、百炼 ASR 转写和可编辑反思，D033 的浏览器内录音/暂停/继续/重录；D033 使用 headless Edge 假麦克风验证，不替代真实物理麦克风质量评估。
  5. 重答与对比：D021 的独立文字重答、三维度用户自评、“更有帮助”标记，以及 D045 中可播放的重答自评画面；自动语义对比不在课程 MVP 验收内。
  6. 复习队列：D020 的待复习任务、筛选/随机抽题/状态更新，D034 的只追加复习历史和 D043 的跨场次复习重点聚合。
  7. 模型调用与成本：D023/D029 的单场调用记录与展示、D027 的单场估算预算、D031 的调用前硬上限、D039 的跨场次估算总览，以及 D044/D035 的隔离库/Mock 用量数据。
  8. Docker 启动：D035 回填（2026-12-24）在 WSL2 Docker Engine 29.1.3 + Compose 2.40.3+ds1 中完成干净上下文镜像构建、PostgreSQL 16.16/API/Web 三容器启动、空卷 13 个迁移到 head、健康检查和 Mock 导入/复习/重答冒烟；文档提交为 `515cc3c`。
  9. 自动评估与演示视频：D025 的固定合成样本离线评估基线，以及 D045 的 3:55.09、1080p、13 分镜演示成片、封面、旁白稿和素材说明。
- 发布加固边界（不作为本次 blocker）：真实 AI/通用 AI 语义质量对照与人工标注、真实物理麦克风录音质量、真实 ASR 单价与供应商账单对账、全部流程的交互式浏览器 E2E、并发/长时间运行、迁移失败重试、保留期/合并式还原/导入历史等长期项；后续如要推进，仍按新目标逐项验证，不能把 D046 当作这些项已通过。
- 验证与 Git：本切片为纯验收核对与文档回填，不新增代码、测试、依赖、迁移或真实调用；引用 D035 已完成的 111 passed/3 warnings（27.13s）、Ruff、ESLint、Next build 和容器/首页检查，以及 D045 的 111 passed/3 warnings（23.62s）。分支 `feat/project-scaffold`，D035 回填提交 `515cc3c`，未 push、未读取私有样本、未改 `backend/runtime/dev.db`。

## D047：智能评审系统历史记录读取、转换与隔离库导入

- 日期：2026-12-25
- 状态：接受
- 问题：用户说明任课教师已授权其使用“智能评审系统”已有账号的历史记录并自行挑选用于课程设计。目标是先只读 1 条已完成记录确认字段，转换成本项目可导入格式并在页面中查看，成功后再选 2–4 条脱敏样本；账号由教师统一生成，部分已回收。约束是不要绕过登录、验证码或权限，账号/密码只作本地访问信息，原始文本、Cookie、截图和音频只进 Git 忽略的私有目录，不调用真实 LLM/ASR，不改开发库，不 push。
- 决策：采用“只读外部详情响应 → 离线转换器 → 复用现有 `POST /api/v1/sessions/import-backup`（D041）创建独立新副本”的路径，不新增表、迁移、API、依赖或前端。新增 `backend/app/services/review_history_import.py`：接受 completed 的外部详情响应（`success/data` 包装或裸 data），输出用现有 `SessionBackupImport` 校验的 `export_version=2` 单场备份。`speeches` 按 `segment_order` 变为 `transcript_turns` 并重建 `raw_text`；`qaRecords` 以 depth 0 根题分组，depth 1 追问用 `root_question_id` 挂父题，题沿用源 qa ID、答案 ID 确定性派生；未回答问题保留但**不造 Answer**；答案 `metadata_json` 保留来源追溯；`aiReviews`、源评分、等级、维度分、综合反馈、演讲表现等不进入项目模型。
- 结构与边界：`session.id` 是源记录 UUID，`speeches`/`qaRecords`/`aiReviews` 的 `session_id` 是 `session.session_id` 短码，详情路由也用短码；本地验证已确认用 UUID 查详情会 404。列表 `speech_segment_count` 与实际 `speeches` 长度不一致（4 个样本为 45/47/49/33 对 108/111/145/74），转换以详情数组为准。`answer_text` / `answered_at` 可同时为 null，转换要求两者状态一致并只接受 completed；未知角色、depth 非 0/1、坏父链、重复 ID/序号、错误短码等被拒绝。转换输出的 `session_type=presentation`、`status=ready`、严重度 3、意图空、无复习任务/回答外学习记录/模型用量；导入时由 D041 重映射全部 UUID。**D047 是外部评审历史记录的离线导入，不是 D044 的“导入历史”（备份导入批次记录），也不是覆盖/合并式还原；未实现自动登录、自动抓取或定时同步。**
- 验证：先通过正常登录只读 1 条已完成记录（28 题、14 追问、28 答、108 转写、14 组、6 条 aiReviews）确认字段；转换后在隔离 SQLite 的独立后端（127.0.0.1:8010，`LLM_PROVIDER=mock`）导入 201，并在隔离前端场次详情页查看标题、`ready` 与题目/回答。随后在授权账号范围内追加正常登录、跳过被回收/已占用账号，再取 3 条 completed 样本转换导入；4 条合计 438 条转写、70 组、123 题、110 答、13 未答、0 条未匹配提问/回答转写，23 条 aiReviews 未导入。API 详情与 SQLite 中 4 场均为 `presentation/ready`，标题、`raw_text`、题答集合、组号、追问链与备份一致；`model_usages`、`review_tasks`、`reflections`、`retry_answers`、`review_events` 均为 0；源与副本 ID 不相交。转换器测试 17 项，后端全量 **128 passed, 2 warnings in 38.36s**（文档同步后复跑 **128 passed, 2 warnings in 31.99s**），`ruff check app tests alembic` 通过。开发库 `backend/runtime/dev.db` 的 SHA256 前后均为 `D7846983…A7176BE8`（557,056 字节，mtime 2026-12-23 21:59:09 +08:00），未改；无真实 LLM/ASR、无付费调用。
- 脱敏与 Git：外部原始详情、转换备份、隔离数据库、登录会话/Cookie、临时脚本与日志都只在 Git 忽略的 `backend/runtime/history-import-private/`。新增 `docs/14-review-history-import.md` 只记录字段名、映射、聚合计数与验证边界，不含账号、密码、会话短码、记录 ID 或原文。测试夹具全部是合成数据。代码、测试和文档本地提交，不 push。
- 边界：三条追加样本没有做浏览器/E2E，首条页面查看也不代表完整交互；默认严重度/意图不是外部评分。真实记录不得进入公开文档、普通日志或测试夹具。

## D048：提供可重复运行的核心链路浏览器 E2E

- 日期：2026-12-25
- 状态：接受
- 问题：D046 的九条课程 MVP 验收成立，但此前的 headless Edge/CDP 验证分散在一次性脚本和临时库中，没有一条从新建复盘到编辑、复习、重答、删除/恢复的单一可重复入口；同时已有证据不足以表达“全部流程的交互式浏览器 E2E”。需要在不新增产品依赖、不调用真实 AI、不触碰开发库的前提下，把核心链路做成可重复运行、失败可诊断的自动化回归。
- 决策：不新增产品表、迁移、API 或运行时依赖；在仓库根目录新增独立的 Node E2E 套件 `e2e/run.mjs`（辅助模块 `e2e/lib/cdp.mjs`、`e2e/lib/process.mjs`，运行说明 `e2e/README.md`）。它直接启动并驱动本机 headless Edge 的 CDP，不引入 Playwright/Puppeteer，不执行 npm install。每次运行在 `backend/runtime/e2e-runs/<UTC 时间戳-进程号>/` 创建隔离 SQLite，执行 `alembic upgrade head`、启用 `LLM_PROVIDER=mock`，为 FastAPI、Next dev server 与 Edge CDP 分配空闲端口，不读写 `backend/runtime/dev.db`、不读取私有样本、不调用真实 LLM/ASR、不 push。
- 流程与断言：`node e2e\run.mjs` 以页面点击/输入与业务 API 双重校验执行 10 个步骤：01 首页数据备份区；02 通过“新建复盘”表单导入合成问答；03 读取新建场次与问题 ID；04 页面编辑组名、问题/回答文本、问题类型、意图和严重度；05 整页刷新后确认编辑保留；06 在复习中心按澄清类型筛选、自评 5 分并标记已掌握；07 保存第 1 次重答与三维度对比，刷新后确认“已记录对比”；08 删除单题并从已删除区恢复；09 删除场次并在首页已删除列表确认；10 恢复场次并确认详情可访问。验收以真实页面状态和 API 持久化结果为准；等待使用可访问名称、角色与业务 API 轮询，不靠通用按钮提前继续。
- 失败与收尾：运行目录保留 API/Web 日志、Edge profile、失败截图和 `failure.txt`；成功保留关键步骤截图，供文档或人工复核。`finally` 会终止本进程启动的 Next/uvicorn/Edge 子进程并释放端口，既有开发服务和开发库不受影响。运行产物位于已忽略的 `backend/runtime/e2e-runs/`，不得把本机路径或账号信息写入仓库。
- 验证：工作区 `node e2e\run.mjs` 10/10 通过，步骤截图位于该次 run 的 `artifacts/`；`node --check e2e\run.mjs` 与辅助模块通过。最终复跑后端全量 **128 passed, 2 warnings in 27.35s**，`ruff check app tests alembic` 通过；前端 ESLint 无输出、`next build` 成功（Next.js 16.4.6，7 页）。该套件只覆盖上述核心链路，不等于全部页面/全部功能 E2E；浏览器录音、文件上传/下载、全库导入、真实 LLM/ASR、真实物理麦克风、并发和长时间运行仍未纳入，D046 的发布加固边界不变。
- 文档与边界：新增 `e2e/README.md` 记录运行命令、环境前提（backend/.venv、frontend/node_modules、本机 Edge）和可选 `E2E_PYTHON` / `E2E_BROWSER_PATH` 环境变量；同步 docs/03、docs/13、README、CHANGELOG 与 AGENTS 的当前状态。没有改生产代码，未推送。

## D049：扩展浏览器 E2E 覆盖问题组恢复、导出下载与备份导入

- 日期：2026-12-25
- 状态：接受
- 问题：D048 的可重复 E2E 只覆盖 10 步核心链路，没有真实点击问题组删除/恢复，也没有走浏览器的文件下载和文件选择路径。用户发布加固目标明确要求导出/导入进入主链路，`docs/13` 第 4 节也仍列有“问题组删除与恢复”“场次 Markdown 导出”“单场 JSON 导出”“全库 JSON 导出”的真实浏览器点击待验证；一次性历史脚本不能替代可重复回归。
- 决策：不新增产品接口、表、迁移或依赖，只扩展 `e2e/run.mjs` 与 `e2e/lib/cdp.mjs`。每次运行新增独立 `downloads/` 目录，用 CDP 下载行为接收实际点击导出链接产生的文件；用已有的 `DOM.setFileInputFiles` 在首页真实选择下载得到的 JSON 文件。新增 5 个步骤：11 删除已编辑的问题组并从“已删除问题组”恢复；12 在详情页点击“导出 JSON 备份”和“导出 Markdown”，对下载文件做结构/内容断言；13 通过首页“导入单场 JSON 备份”选择第 12 步文件，创建独立新场次；14 在首页点击“导出全库 JSON 备份”，断言同时包含原场次与单场导入副本；15 用“导入全库 JSON 备份”选择该文件，确认新增独立副本且原场次数量只增不减。
- 边界与安全：沿用隔离 SQLite、动态端口、Mock Provider、合成数据和 `backend/runtime/e2e-runs/` 产物目录；不触碰开发库，不读取私有样本，不调用真实 LLM/ASR，不 push。浏览器下载/导入仍只覆盖这一条合成主链路，不等同于全部页面、超大文件、并发、真实录音上传或物理麦克风验证；不把导入做成覆盖/合并语义。
- 验证（2026-12-25，已回填）：`node e2e\run.mjs` 实跑输出 `D049 E2E PASS: 15 步`；新增步骤依次断言问题组删除后可从已删区恢复、单场 JSON（8130 字节）与 Markdown（807 字节）下载内容、下载的单场 JSON 导入后生成独立新场次、全库 JSON（18017 字节）同时包含原场与副本、用下载的全库 JSON 导入后新增独立副本。第一次扩展运行时第 13 步超时，诊断为 `DOM.setFileInputFiles` 后文件输入未触发 React `change`，已在 `e2e/lib/cdp.mjs` 的非禁用输入分支补派发并复跑通过。成功产物位于 `backend/runtime/e2e-runs/20261224173907-34156/`，含 10 张截图与 `downloads/` 下 3 个真实下载文件。`node --check e2e/run.mjs`、`e2e/lib/cdp.mjs`、`e2e/lib/process.mjs` 通过；后端复跑 `pytest -q` 为 **128 passed, 3 warnings in 27.94s**，`ruff check app tests alembic` 通过；前端 ESLint 无输出，`next build` 成功（Next.js 16.4.6，7 个页面）。本轮未改后端/前端业务代码、未修改开发库、未新增业务测试、未调用真实 LLM/ASR、未读取私有样本、未 push。

## D050：PostgreSQL 16.16 并发、重启持久化、迁移失败重试与 30 分钟负载验证

- 日期：2026-12-25
- 状态：接受
- 问题：D046 已通过课程两周 MVP 的九条验收，但发布加固边界仍明确列出 PostgreSQL 并发、长时间运行和迁移失败重试。D035 的容器链路只有单次迁移、导入、复习与重答冒烟；WSL2 Docker 已可用，因此本轮只做可复核的集成验证和文档回填，不改产品代码、迁移或依赖。
- 环境与隔离：使用 WSL2 Ubuntu 26.04.1 LTS 中既有 Docker Engine 29.1.3 与 Compose 2.40.3+ds1，建立隔离项目 `d050verify`（PostgreSQL 16.16、API、Web；API/Web 基于干净 `HEAD` c265717 的 ext4 上下文）。Windows 主机仍没有 Docker。数据卷只保存合成验证数据，不连接 `backend/runtime/dev.db`，不读取私有样本，不调用真实 LLM/ASR，不 push。
- 并发：基础 1 场次；同时发起 20 次 Mock 导入全部返回 201（墙钟 136.1ms），同时发起 20 次复习更新全部返回 200（106.8ms），没有 5xx 或连接错误。之后 `sessions`、`review_tasks`、`review_events`、`model_usages` 均为 21，21 次调用全成功，`estimated_cost=0.000000`。报告：`backend/runtime/d050-concurrency-report.json`。
- 重启持久化：重启 API 容器，以及保留数据卷执行 Compose `down` 后 `up`，场次/复习任务/复习历史/调用数均为 21；去掉 `exported_at` 后的全库导出 SHA-256 前后均为 `05ae1ed90e04a2674ca71242a025ddb2ff105c7fcc35b03bac819d2700bc23d0`。报告：`backend/runtime/d050-persistence.json`。
- 迁移失败重试：在隔离数据库临时注入除零的 Alembic 修订，入口重试 2 次后退出 1；迁移版本保持 `2f8937f32558`、临时表未残留、`defense_sessions=21`。移除坏迁移后入口退出 0、API health 正常。仓库迁移文件未改；报告：`backend/runtime/d050-rollback-report.json`。
- 30 分钟负载：4 个读 worker 循环 6 个只读 HTTP 端点，约每 55 秒执行 1 次导入并回读其导出。实际 1800.3 秒，27,043 次读请求全部 200、66 次写请求全部成功（33 次导入 201、33 次导出回读 200），无错误，平均 15.02 次读/秒。结束时 sessions 21→54、review_tasks 21→54、`ModelUsage` 21→54（全成功），`estimated_cost=0.000000`（不推断供应商账单）；读 P95 23.1–36.8ms、最大 219.4ms；导入 P95 43.1ms，导出回读 P95 30.2ms。报告：`backend/runtime/d050-load-report.json`。
- 收尾与边界：`docker compose -p d050verify down -v --remove-orphans` 已删除三容器、项目卷和网络。`backend/runtime/dev.db` 的 SHA-256 前后均为 `D7846983CF1DFA92D1FC034C05BC06A50156DB624100E0216197D010A7176BE8`（557,056 字节，mtime 2026-12-23 21:59:09 +08:00），未改。结论只覆盖单机 WSL2、PostgreSQL 16.16、合成数据、4 个读 worker 和 30 分钟窗口，不能外推到多实例、生产容量、其他 PostgreSQL 版本或更长周期；D046 的课程 MVP 9/9 结论不变。本轮未改生产代码、测试、迁移或依赖，未读取私有样本、未调用真实 LLM/ASR、未 push。
- 最终复跑：文档同步后不改产品代码，后端全量 **128 passed, 3 warnings in 27.27s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。D050 隔离验证报告位于 `backend/runtime/`、按忽略规则不提交。

## D051：发布加固的 24 步 E2E、响应式/无障碍修复与隔离 Docker 主链路

- 日期：2026-12-25（按用户要求 13:40 左右收尾）
- 状态：部分完成，保留未决项后收尾
- 结论：`e2e/run.mjs` 从 D049 的 15 步扩到 24 步；覆盖 fake microphone 录音、本地 ASR stub、音频上传、首页调用/估算费用总览、单场预算阈值设置/清除、单场调用摘要、1600×900 与 390×844 的页面布局和按钮可访问名称，以及键盘 Tab/Enter 新建复盘、空状态和错误状态。**24/24 通过**（run `20261225051202-32196`）。后端 `pytest -q` **128 passed, 3 warnings in 37.81s**，`ruff`、前端 ESLint、`next build` 通过。
- 体验与回归：390×844 首页横向溢出定位为网格卡片 min-content；`frontend/src/app/page.tsx` 的 grid 子项和 `frontend/src/components/recent-sessions.tsx` 的文本移除 min-width 挤压（`min-w-0`/`break-words`），`next.config.ts` 关闭 dev indicator。E2E 仅使用隔离 SQLite、Mock 与合成数据，保留 `node e2e\run.mjs` 快速路径；未调用真实付费 ASR，未改 dev.db。
- Docker/PostgreSQL（`d051verify`，PostgreSQL 16.16）：从干净上下文构建 `d051verify-api/web` 并在隔离 Compose 环境用 API/HTTP 实跑主链路：备份导入→问题编辑→音频转写→反思保存与回读→重答/三维对比→复习→预算设置/清除→usage→首页总览→导出 v2→再次导入独立新场次→软删/恢复。ASR 用本地 stub（非真实付费）；usage 为 1 次 ASR、12/7 tokens、0 费用。报告 `backend/runtime/d051-docker-fullchain-report.json`。
- 边界与未决：Docker 主链路是 API/HTTP 验证，未在容器里运行浏览器 E2E；24 步浏览器 E2E 仍用 SQLite。发布加固目标中的“模型调用失败重试与幂等的最小安全方案”**未实现**——涉及 D031 前置硬上限、失败记账与重试幂等的产品取舍，按用户要求记录为未决，不扩大范围。最终验证后停止隔离容器和 WSL 保活，未 push。

## D052：模型调用失败后的手动重试与幂等（发布加固）

- 日期：2026-12-25
- 状态：接受
- 问题：D051 留下“模型调用失败重试与幂等”未决。文字导入和语音转写都可能产生 Provider 调用；超时、刷新或手动重试如果使用新请求，会再次调用并占用 D031 的调用次数/估算费用上限。只做失败后的手动重试与幂等，不做自动重试调度、真实付费验证或新 Provider。
- 接口契约：`POST /api/v1/sessions/import` 和 `POST /api/v1/questions/{question_id}/reflection/transcribe` 接受可选的 `Idempotency-Key` 请求头。未提供时行为不变；key 去除首尾空白后必须为 1–200 个字符且不得包含空白字符。操作作用域分别为 `session_import` 与 `reflection_transcription`。同一作用域、同一 key、同一请求指纹（提取为入参 JSON 的规范化哈希；转写为 question_id、媒体类型与音频 SHA-256）在成功后重放原结果，不再次调用 Provider，也不再次占用预算。相同 key 不同请求返回 409；pending 的相同请求返回 409。
- 预算与记账：每次真正调用 Provider 前仍执行 D031 `ensure_model_call_allowed`；失败调用仍写 `ModelUsage(status="failed")`（tokens 与估算费用为 0）并计入调用次数，重试不会绕过上限。已失败的 key 用同一指纹重试时 `attempt_count` 加一，状态回到 pending；成功后在同一事务写 `ModelUsage` 和幂等记录，成功响应可重放。无 key 的请求保持旧行为，不创建幂等记录。
- 实现：新增 `idempotency_records` 表（`operation + key` 唯一、`request_hash`、`status`、`attempt_count`、`result_session_id`、`response_json`、`error_message`、时间戳与索引），迁移 `ccffdc0fbe4e`（下接 `2f8937f32558`）；`backend/app/services/idempotency.py` 负责规范化、指纹、检查/占位与成功/失败标记。后端路由在进入 Provider 前检查并占位；前端导入表单与反思面板为相同输入生成并复用稳定 key，失败后保留以便手动重试，内容改变则换新 key。
- 验证：后端全量 `pytest -q` **134 passed, 3 warnings**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 页）。`node e2e\run.mjs` **24/24 通过**（Mock/隔离 SQLite/本地 ASR stub，未调用真实付费 ASR）。隔离 `d052verify` Docker Compose + PostgreSQL 16.16 的 API 全链路报告 `backend/runtime/d052-docker-fullchain-report.json`：导入与转写各重放一次而不增加 upstream 调用；相同 key 不同请求均 409；预算设置/清除、导出 v2、再导入、删除/恢复均成功；最终两次 Provider 调用对应两种任务类型。迁移测试覆盖新表升降级。未改 `backend/runtime/dev.db`、未读取私有样本、未 push。
- 边界：只有调用方提供稳定 Idempotency-Key 才幂等；未实现跨请求取消、自动退避重试、后台任务队列或分布式锁清理（pending 记录需人工/后续处理）。24 步浏览器 E2E 未新增失败重试断言，真实 Provider 超时与费用仍不验证。

## D053：导入复盘后的主动 AI 诊断、已诊断标记与复习任务补齐

- 日期：2026-12-25
- 状态：接受
- 背景与范围：导入的复盘不会自动进入复习队列，D047 的历史导入场次也没有 `review_tasks`。本轮给活动场次增加用户主动触发的“开始 AI 诊断”，不自动调用模型，不改导入接口的默认行为；诊断结果持久化为最新一份整场诊断和逐题发现，首页场次列表用“已 AI 诊断”标签区分是否分析过，活动问题缺复习任务时补齐、已有任务与学习进度保留。
- 接口与模型：新增 `POST /api/v1/sessions/{session_id}/diagnose`（可选 `Idempotency-Key`，作用域 `session_diagnosis`），请求无正文，返回更新后的 `SessionResponse`，其中带 `diagnosis: SessionDiagnosisResponse | null`。输入只含活动问题组与活动问题，以及场次标题、原始转写和问题的当前考察方向/严重度；每道题以稳定 `question_ref`（1 起）引用，逐题返回 `gap_kind`（`missing_conclusion`、`missing_evidence`、`missing_tradeoff`、`missing_boundary`、`missing_ownership`、`missing_operations`、`missing_theory`、`other` 之一）、`gap`、`next_step`、`intent_codes`、`severity`。整场输出包含 `summary`、`strengths`、`priority_gaps`、`next_actions`，列表各 1–5 项；严格校验引用与字段后，非法模型输出映射为 502，不部分落库。
- 持久化与展示：新增 `session_diagnoses` 表（每场唯一的最新诊断）及 `session_diagnoses` 迁移 `d4c7f9a1b2e3`（下接 `ccffdc0fbe4e`），保存整场摘要、优点、优先缺口、下一步、逐题的题干/组标题/gap/next_step、provider、model_name、tokens、估算费用、延迟、分析时间和本次新增复习任务数。场次详情展示“开始 AI 诊断”/“重新进行 AI 诊断”；成功后刷新详情中的考察方向和严重度、列表标签与首页数据，首页最近复盘显示“已 AI 诊断”。空问题场次返回 422，未知或已删除场次返回 404。
- 学习状态与任务补齐：诊断只在 `question.is_user_edited` 为 false 时更新该题的 `intent_codes` 与 `severity`，人工修改过的题保留；仅给缺少 `ReviewTask` 的活动题创建新任务，已有任务的状态、自评与复习历史不覆盖，软删除题不参与；重复诊断不再重复建任务，`review_tasks_created` 记录本次新增数。所有诊断写入与任务补建在同一事务提交。
- 预算与幂等：每次真正调用 Provider 前执行 D031 `ensure_model_call_allowed(..., session_id=session.id)`；新增 `diagnosis` 任务类型累计真实调用、tokens、延迟和估算费用，失败写 `ModelUsage(status="failed")`（tokens/费用 0）并保留幂等失败态，之后同 key 重试仍重新经过硬上限。因诊断会改变 `intent_codes`/`severity`，请求哈希只使用 `session_id`（无请求正文且同 key 重放必须跨状态可复用）；前端在 `title + question_groups` 内容变化时换新 key，同内容失败后复用 key 手动重试。
- 验证：后端全量 **142 passed, 3 warnings in 35.28s**（新增 `test_session_diagnosis_api.py` 6 项与 `test_bailian_provider.py` 2 项），`ruff check app tests alembic` 通过；前端 ESLint 无错误输出、`next build` 成功（Next.js 16.4.6，7 页）；`node e2e\run.mjs` **25/25 通过**（run `20261225152954-35928`，隔离 SQLite、Mock 与本地 ASR stub，新增诊断步骤后原有 24 步保持通过）。文档同步后最终复跑 **142 passed, 3 warnings in 38.51s**，`ruff`、ESLint、`next build`（7 页）和 `node e2e\run.mjs` **25/25 通过**（run `20261225153902-36920`）均再次通过。详细验证见 `docs/13-project-status-and-roadmap.md` 第 0 节；未改 `dev.db`、未使用真实付费 LLM/ASR、未读取私有样本、未 push。
- 边界：诊断仅对活动场次手动、同步触发，不随导入自动运行，不做后台调度/批量队列；语音长音频播放、同步转写、时间戳与转写后清洗属于后续切片，不在 D053 范围；不修改已有学习状态，也不生成隐藏式面试答案。

## D054：音频复盘后台转写、回放与逐段定位

- 日期：2026-12-26
- 状态：接受
- 背景与范围：D030/D033 的题内语音反思只在请求内存转写，不保留音频；D053 之后用户明确要求先把一段复盘音频导入为复盘，提供回放、后台转写、进度与逐段定位，并授权该链路使用已确认单价的百炼 ASR（音频保存在本机隔离音频目录）。本切片只覆盖这些能力；模型清洗、要点合理性和是否成为复盘由用户决定，留给 D055。
- 接口与数据：`POST /api/v1/sessions/import-audio` 接收 multipart `audio`（≤100MB，支持 mp3/m4a/wav/ogg/webm 等常见后缀）与可选 `title`/`session_type`，返回 201 的 `SessionResponse`；`GET /api/v1/sessions/{session_id}/audio` 返回音频文件，活动场次才可访问；`GET /api/v1/sessions/{session_id}` 的 `audio` 载入转写状态、进度、完整转写和分段。新增 `session_audios` 表与迁移 `e6a9c4b2d7f1`（下接 `d4c7f9a1b2e3`）：一场至多一条音频（唯一外键、随场次级联删除），保存原文件名、本机 `stored_name`、媒体类型、字节数、时长、`queued/transcribing/completed/failed` 状态、进度、已处理毫秒、转写、分段、Provider/模型、错误和 UTC 时间；`stored_name` 不对外暴露，只返回 `has_file`。新场次导入初始为 `transcribing`/`queued`，`transcribe_session_audio` 在响应后用 `app.state.session_factory` 独立运行，浏览器离开页面不取消；读取详情时轮询。
- 处理与定位：保存原始音频后以 FFmpeg 探测时长并校验，转成 16kHz 单声道 PCM WAV，按默认 200 秒且最多 4 段（约 800 秒；`AUDIO_CHUNK_SECONDS`、`AUDIO_MAX_CHUNKS`、`AUDIO_MAX_BYTES`、`AUDIO_STORAGE_DIR`）顺序转写；每段独立检查 D031 硬上限和记录 ASR usage。成功后才追加该段转写并推进进度/`processed_ms`，最终 `completed`/100%；失败保留音频、记录 `failed` 与可读错误，场次状态为 `audio_failed`。`segments` 以 `start_ms/end_ms/text` 给出，按句末标点和换行切分，并在相应分段时间范围内按字符权重估算边界；这是可点击跳播的显示分段，不是上游词级时间戳。转写文本同时写入场次的 `raw_text`，为后续问题提取提供输入。
- 费用与隐私：新增 `ASR_PRICE_PER_SECOND=0.00022`（元/秒，用户确认口径）；每段 ASR 成功记录 `ModelUsage(task_type="asr_transcription")` 的 tokens、延迟和按音频秒数估算费用，失败写 0 token/0 费用并计次，调用前上限仍生效。音频作为本机私有文件存储在 Git 忽略的 `backend/runtime/audio`（Docker 卷/临时运行数据，不提交）；JSON 备份/导出仍不包含音频本体或 `stored_name`，也不提供音频备份导入恢复。已有 D030/D033 题内反思的上传/录音继续仅在请求内存转写、不落盘，不能用本轮许可扩大为所有音频永久保存。软删除场次隐藏 `audio` 与播放文件并令原文件 GET 404，恢复后可见；整场永久擦除删除音频行和对应文件。未做大范围重构或保存真实用户音频，验证仅使用合成音频与本地 ASR stub。
- 前端：新建复盘页增加“文字导入/音频导入”入口；音频表单选择本地文件（可填标题）后提交、跳转新场次详情。详情中的音频卡片显示播放器、转写状态/进度、完成后的全文与可点击时间片段；点击片段让播放器跳到对应毫秒位置并高亮。接口仍按场次读取，不引入 WebSocket/SSE。
- 验证：新增 `test_session_audio_api.py` 7 项及 ASR/迁移/预算相关断言，覆盖后台完成与时间片段、非法格式/空文件/超大/过长/无时长、文件名生成标题、失败持久化、每段检查调用上限、软删隐藏与擦除清理；后端全量 **149 passed, 3 warnings in 43.03s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出、`next build` 成功（Next.js 16.4.6，7 页）。`node e2e\run.mjs` **26/26 通过**（run `20261225161047-42988`，隔离 SQLite、Mock 和本地 ASR stub）：真实文件选择上传合成音频，轮询看到转写中及完成，点击片段验证时间/高亮和播放器时间，截图 `20-audio-transcribing.png`、`21-audio-completed-segment-jump.png` 已查看。文档同步后最终复跑 **149 passed, 3 warnings in 50.15s**，`ruff`、ESLint、`next build`（7 页）和 `node e2e\run.mjs` **26/26 通过**（run `20261225162802-42352`）均再次通过。未使用真实付费 ASR、未改 `backend/runtime/dev.db`、未读取私有样本、未 push。
- 边界：后台是进程内 FastAPI `BackgroundTasks`，未引入任务队列、工作进程/重启恢复、取消、并发上传幂等、浏览器关闭后的任务恢复或 SSE；仅本地单实例按序处理。音频本体不进 JSON 备份；本轮不做转写清洗、AI 合理性判断、自动问题提取、说话人分离和上游词级时间戳。`dev.db` 仍需另行备份并迁移后才可写入该新表。

## D055：转写后的 AI 审核草稿与用户确认应用

- 日期：2026-12-26
- 状态：接受
- 问题与决策：用户要求转写完成后让 AI 审核内容是否合理、整理成清晰文本并判断能否用于复盘，但是否成为问题卡由用户决定。采用“两阶段”流程：先由用户编辑转写并主动请求审核，结果只保存为 SessionAudio 上的草稿；用户查看问题清单和清洗后的转写后，再次确认应用才写问题组/问题/回答。导入、转写和应用都不自动调用 D053 诊断；`review_is_reasonable=false` 时不能应用，需要编辑转写并重新审核。
- 接口：`POST /api/v1/sessions/{session_id}/audio/review` 接收 `SessionAudioReviewRequest.transcript`（trim 后 1–500000 字），支持可选 `Idempotency-Key`，返回 `SessionResponse`；仅活动场次、`audio.status=completed`、转写非空、尚无问题组/发言且未应用时可审核，否则 404/409/422。`POST /api/v1/sessions/{session_id}/audio/review/apply` 无正文、可选幂等键；必须已有审核、`review_is_reasonable=true`、非空问题组草稿且通过复用校验，否则 409。同键同输入成功重放，相同 key 不同输入 409；失败后同键可重试。
- 草稿与严格校验：SessionAudio 新增 `review_is_reasonable`、`review_issues`、`review_cleaned_transcript`、`review_question_groups`、`review_provider`、`review_model_name`、`reviewed_at`、`review_applied_at` 八列；审核草稿问题组复用 `QuestionGroupDraft`。新增 `transcript_review` Provider 任务：Mock/百炼实现，输入用户提供的 transcript，输出结构化的合理性、问题列表、清洗稿与问题草稿。校验包括严格 JSON/未知字段、合理结论与问题组一致、清洗稿不得改写问题、题号/数量一致、来源和回答引用通过 `validate_extracted_groups`，失败返回 502 且不保存半成品；新审核覆盖当前草稿，应用后禁止再审核。
- 确认应用：`apply_audio_review_draft` 将清洗稿写入 `raw_text`，重建 turns，将草稿转为问题组、问题和回答（含父子链），给每个问题创建初始 `ReviewTask`，场次状态置 `ready`，并记录 `review_applied_at`；不覆盖已有问题组/发言（409），不自动执行 D053 诊断，不删除既有学习状态。草稿存储随 SessionAudio 行存在，本机私有目录音频与 JSON 导出边界不变；草稿含用户文本与模型输出，不保存原始 Provider 响应或提示词。
- 费用与幂等：调用前走 D031 `ensure_model_call_allowed(..., session_id=session.id)`，耗尽 429；成功审核写 `ModelUsage(task_type="transcript_review")` 的真实 tokens、延迟和估算费用，进入 Provider 后失败写 failed usage（0 token/0 费用）并保留失败幂等态；应用草稿不调用模型。幂等作用域：审核 `session_audio_review`、应用 `session_audio_review_apply`；失败同键重试仍受预算检查。
- 数据迁移：Alembic `f8c2d4e6a1b3`（下接 `e6a9c4b2d7f1`）为 `session_audios` 增加上述 8 列；`review_issues` 与 `review_question_groups` server_default `'[]'`，其余可空。未改 `backend/runtime/dev.db`；新迁移需先备份并另行应用。
- 前端：音频转写卡新增可编辑文本域、审核按钮、合理性状态与问题列表、可编辑清洗稿和问题草稿预览；草稿未应用说明审核会消耗一次模型调用，审核通过后才启用“应用草稿到问题卡”，应用后按 `review_applied_at` 显示已应用状态和 N 组/N 题。审核后修改文本需重新审核；确认应用成功后可继续编辑问题卡或走既有 AI 诊断。
- 验证：新增 `backend/tests/test_session_audio_review_api.py` 4 项、`backend/tests/test_bailian_provider.py` 4 项审核测试，并补充迁移 head 断言；后端全量 **157 passed, 3 warnings in 72.41s**，`ruff check app tests alembic` 通过，ESLint、`next build`（7 页）通过；`node e2e\run.mjs` **27/27 通过**（run `20261225170546-19672`，步骤 27 验证编辑→审核→草稿未入卡→再确认应用；截图 `22-audio-review-draft.png`、`23-audio-review-applied.png` 已查看）。验证使用 Mock/隔离 SQLite/本地 ASR stub，未使用真实付费 LLM/ASR，未读取私有样本，未 push。
- 边界：当前只保存一次审核结果，不保留审核历史、批量/自动审核、取消或跨会话审核；不是对真实 LLM 语义质量或账单的验证。只对尚无问题卡/发言的音频场次开放；应用后不再走转写审核，后续修改使用现有问题卡编辑；不包含低置信度、说话人分离、词级时间戳或审核后自动重新分段。

## D056：MIT 开源、AI 使用说明与 v0.1.0 离线发布

- 日期：2026-12-29
- 状态：接受
- 问题与决策：用户明确授权选择开源许可证、公开源码（push 到 `main`）并创建 `v0.1.0` GitHub Release，同时交付无需自行构建的 Docker Compose 离线部署包；并同意在文档中如实说明 AI 辅助与人工审查分工、第三方素材/协作者按实际列明。采用 **MIT**（Copyright (c) 2026 xqh300999 and contributors），公开当前开发分支到 `main` 并发布 `v0.1.0` 源码与离线包。采用独立性更强的发布配置、三镜像打包和启动脚本，而不是要求课程验收者安装 Python/Node 后重新构建；发布物不含私有样本、真实用户数据或密钥。
- 许可与说明：新增根目录 `LICENSE`（MIT）及 `docs/16-project-summary.md`（项目总结、技术边界、AI 使用范围、协作说明、验证证据与已知限制）。早期“单人开发”是当时规划约束，实际执行以项目负责人负责范围、验收与发布，DeepSeek Harness 辅助实现和测试为准；未核实的真实姓名、贡献比例或署名不虚构，需对外列出时由项目负责人按实际补充。`AGENTS.md`、README、状态文档与交接文档同步到 v0.1.0/D056。
- 发布配置：新增 `infra/docker-compose.release.yml`，项目名 `defense-notebook`，API/Web 仅绑定 `127.0.0.1:8000/3000`，PostgreSQL 不向宿主机暴露端口，使用 `postgres_data` 与 `audio_data` 命名卷及健康检查；Web 的 `NEXT_PUBLIC_API_URL` 仍是构建期变量。`infra/offline-release/` 提供 `start.sh`/`start.ps1`、`stop.sh`/`stop.ps1` 和包说明；脚本校验镜像加载，`stop` 保留卷，`docker compose down -v` 才删除数据。PowerShell 脚本保存为带 UTF-8 BOM 的编码以兼容 Windows PowerShell 5.1。
- 离线包：`assets/releases/v0.1.0/defense-notebook-v0.1.0-offline-deploy.zip` 为 682,577,830 bytes，SHA-256 `88341dd6ced4e5463ad7df3523e41c400ea82547a78c2ed582a82ca5dca244d6`，同目录提供 `.zip.sha256`。包内包含 API、Web 与 `postgres:16-alpine` 三枚镜像 tar.gz、发布 Compose、启动/停止脚本、MIT LICENSE、`VERSION.txt`、`SHA256SUMS.txt` 和快速说明。镜像 tar.gz 约 682 MB 量级；二进制发布包在 `.gitignore` 中排除，只作为 GitHub Release asset 上传，不进源码提交。
- 实测环境与构建：WSL2 Ubuntu 26.04.1、Docker Engine 29.1.3、Compose 2.40.3+ds1；从本轮发布工作树构建 `defense-notebook-api:v0.1.0` 与 `defense-notebook-web:v0.1.0`（Next.js 16.4.6，7 页），数据库为 `postgres:16-alpine`。构建日志出现 2 条 npm audit 告警（1 low、1 critical），未擅自升级应用依赖，作为已知边界保留。
- 离线实测：删除本地发布镜像和卷后，从解压 zip 执行 `sh start.sh`，成功加载三枚镜像，空卷应用 17 个 Alembic revision 到 `f8c2d4e6a1b3`；PostgreSQL/API/Web 三容器 healthy，`/api/v1/health`、Web `/` 与 CORS 预检 HTTP 200，`sessions` 初始为空，Mock 导入成功生成 1 组且场次为 `ready`。写入音频卷的 sentinel 与 API 创建的场次在 `sh stop.sh` 后再次 `sh start.sh` 仍保留，迁移不重复执行，Web/API 再次 200。`docs/17-offline-deployment.md` 记录复现步骤、端口/镜像/数据卷清理边界。
- 默认值与安全边界：容器默认无 `DASHSCOPE_API_KEY` 或 `API_KEY`，`.env` 不进入离线包；真实 LLM 仍默认 Mock。ASR 无本地 Mock 配置，未配置密钥时音频可能停在可读的失败状态；本轮没有调用真实付费 LLM/ASR，也没有核对供应商账单。发布 Compose 使用 `APP_ENV=development`、本地演示默认数据库口令、无登录鉴权/HTTPS/多用户，仅能绑定本机回环地址用于课程答辩或本地演示，不可直接暴露公网，不等于生产部署。
- 自动化与验证边界：`backend/tests/test_deployment_artifacts.py` 新增 3 项部署契约断言，覆盖发布 Compose、离线脚本、许可证、项目总结/部署文档与打包文件；最终后端 **160 passed, 3 个非阻断警告**，`ruff check app tests alembic` 通过。本轮 Docker 验证是解压离线包后的 HTTP/CORS、迁移、Mock 导入、默认值与卷重启冒烟，没有在容器内重跑 27 步浏览器 E2E（该结果仍是相同应用代码的历史验证）；Windows/macOS 启动脚本也仅做过静态/语法检查，未实跑 Docker Desktop/macOS。
