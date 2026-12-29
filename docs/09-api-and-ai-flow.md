# API 与 AI 流程 v0.1

- 版本：v0.1
- 日期：2026-11-17
- 目标：定义文字导入、录音转写、问题卡生成、语音反思、重答和复习的接口与模型流程
- 首版策略：文字导入优先，录音采用事后异步转写，不做实时语音识别

## 1. 设计原则

- 原始转写不可被 AI 默默覆盖。
- 所有 AI 修正都以 diff 形式出现，用户确认后才生效。
- 问题组和追问链是主要分析对象。
- 一次复盘的主要模型调用控制在 3 到 5 次。
- 长任务异步执行，前端通过任务状态轮询或订阅。
- 任务失败可重试，重试不能重复生成问题卡。
- 成本、延迟和失败记录可观测。
- 录音默认私有，支持删除、导出和本地模式。

## 2. 总体流程

```mermaid
flowchart TD
    A[文字粘贴或录音上传] --> B[转写与角色标识]
    B --> C[转写校对建议]
    C --> D[用户确认校对]
    D --> E[问题组和追问提取]
    E --> F[批量意图和缺口分析]
    F --> G[问题卡生成]
    G --> H[语音反思]
    H --> I[重答与对比]
    I --> J[复习任务]

    B --> K[转写任务状态]
    E --> L[分析任务状态]
    G --> M[成本与调用记录]
```

## 3. API 约定

- 基础路径：`/api/v1`
- 数据格式：JSON
- 主键：UUID
- 时间：ISO 8601
- 异步任务返回 `job_id`
- 创建型接口支持 `Idempotency-Key`
- 分页使用 `cursor` 和 `limit`
- 错误结构统一包含 `code`、`message` 和 `details`

异步任务状态：

```text
queued
→ running
→ succeeded
→ failed（可重试）
```

## 4. 核心接口

### 4.1 创建复盘场次

`POST /api/v1/sessions`

请求：

```json
{
  "title": "AI Green 项目答辩复盘",
  "session_type": "defense",
  "occurred_at": "2026-11-15T20:15:00+08:00",
  "project_profile_id": null
}
```

响应：

```json
{
  "id": "uuid",
  "status": "draft"
}
```

### 4.2 导入文字记录

`POST /api/v1/sessions/{session_id}/import-text`

请求：

```json
{
  "raw_text": "用户\\n...\\n\\nAI 评审\\n...",
  "format": "speaker_blocks",
  "language": "zh-CN"
}
```

响应：

```json
{
  "job_id": "uuid",
  "status": "queued"
}
```

处理结果：

- 生成 `transcript_turns`。
- 对明显角色标签进行规范化。
- 保留原始文本和原始顺序。

### 4.3 上传录音

`POST /api/v1/sessions/{session_id}/media`

请求类型：`multipart/form-data`

字段：

- `file`
- `media_type=audio`
- `language=zh-CN`

响应：

```json
{
  "media_id": "uuid",
  "storage_status": "uploaded"
}
```

### 4.4 发起录音转写

`POST /api/v1/media/{media_id}/transcribe`

请求：

```json
{
  "language": "zh-CN",
  "enable_diarization": true,
  "glossary_id": "uuid"
}
```

响应：

```json
{
  "job_id": "uuid",
  "status": "queued"
}
```

### 4.5 查询任务

`GET /api/v1/jobs/{job_id}`

响应：

```json
{
  "id": "uuid",
  "job_type": "transcription",
  "status": "running",
  "progress": 0.42,
  "result_available": false,
  "error": null
}
```

### 4.6 获取转写

`GET /api/v1/sessions/{session_id}/transcript`

响应包含：

- 原始发言分段。
- 开始和结束时间。
- 识别置信度，若 ASR 提供。
- 角色标签。
- 是否有待确认修正。

### 4.7 获取转写修正建议

`POST /api/v1/sessions/{session_id}/transcript/repair`

请求：

```json
{
  "scope": "low_confidence_and_glossary",
  "glossary": ["MQTT", "MyBatis-Plus", "OpenGauss", "RabbitMQ", "WebSocket"]
}
```

响应：

```json
{
  "suggestions": [
    {
      "turn_id": "uuid",
      "span_start": 12,
      "span_end": 20,
      "original": "OoCircuit",
      "suggested": "某个消息代理",
      "reason": "疑似术语识别错误",
      "confidence": 0.72
    }
  ]
}
```

约束：

- 只对低置信度、术语和明显标点问题提出建议。
- 不默认重写整段内容。
- 用户接受或拒绝后，原文和修正原因都保留。

### 4.8 用户编辑转写

`PATCH /api/v1/transcript/turns/{turn_id}`

请求：

```json
{
  "text": "修正后的文本",
  "reason": "manual",
  "expected_version": 3
}
```

约束：

- 使用版本号防止并发覆盖。
- 保留修改前后的内容。
- 用户编辑优先于 AI 建议。

### 4.9 发起问题分析

`POST /api/v1/sessions/{session_id}/analyze`

请求：

```json
{
  "mode": "questions_and_gaps",
  "include_reflection_prompts": true
}
```

响应：

```json
{
  "job_id": "uuid",
  "estimated_model_calls": 3
}
```

任务分阶段：

1. 问题组和追问链提取。
2. 批量意图和回答缺口分析。
3. 场次总结和反思提示。

### 4.10 获取问题组

`GET /api/v1/sessions/{session_id}/question-groups`

返回：

- 问题组编号。
- 主问题。
- 追问链。
- 严重度。
- 掌握状态。
- 每个问题的主要意图和缺口。

### 4.11 编辑问题卡（MVP 已实现）

`PATCH /api/v1/question-groups/{group_id}`

以问题组为原子保存单位。请求体可以只带 `title` 或只带 `questions`，也可以一起提交：

```json
{
  "title": "修改后的问题组标题",
  "questions": [
    {
      "id": "问题 UUID",
      "question_text": "修改后的问题文本",
      "answer_text": "修改后的回答文本",
      "intent_codes": ["evidence", "ownership"],
      "severity": 4,
      "question_type": "clarification"
    }
  ]
}
```

- `title` 去除首尾空白后不能为空，最长 300 字符。
- `question_text` 去除首尾空白后不能为空，最长 50000 字符。
- `answer_text` 可以省略（不修改）；`null` 或空字符串表示清空已有回答，但没有现有 `Answer` 且内容为空时不创建空行。
- 没有识别到回答的问题可以在编辑时补录回答，此时 `Answer.source_turn_no` 为空，保留“非转写来源”的语义。
- `intent_codes` 可省略表示不修改；提供时必须是非空、去重且全部来自现有 7 个允许值的数组，空白或未知代码返回 422。服务端按固定代码顺序保存。
- `severity` 可省略表示不修改；提供时必须为 1–5 的整数。
- `question_type` 可省略表示不修改；提供时必须为 `main`、`follow_up` 或 `clarification` 之一，未知值、空白值和非法类型返回 422（D042）。
- 每个 `questions` 元素必须同时属于路径中的问题组；重复问题 id、空更新和非法文本返回 422；问题组或问题不存在返回 404。失败时整组不落库。
- 响应返回更新后的问题组树。已实现的字段包括问题组、问题和回答各自的 `is_user_edited` 与 `updated_at`；D038 起还可选择修改每道题的 `intent_codes` 与 `severity`，D042 起还可选择修改 `question_type`。只有提交值与原值真实不同才写库并置人工修改标记，保存相同值不会改变标记和时间；原值保存或无有效变化时不提升问题组的 `updated_at`。

当前服务端会保留 `DefenseSession.raw_text` 和 `TranscriptTurn` 原始内容，编辑不会改写原始转写。D038/D042 的纠错不修改父子关系、`depth`、问题序号或组级“优先级”；D042 只修改问题自身的类型字段，不移动问题层级。整组删除/恢复见第 4.11.1 节，单题级删除/恢复见第 4.11.2 节；暂未实现编辑历史、追问结构调整、缺口标签、掌握状态和用户备注编辑。

### 4.11.1 问题组软删除与恢复（MVP 已实现）

`DELETE /api/v1/question-groups/{group_id}` 软删除整组，`POST /api/v1/question-groups/{group_id}/restore` 恢复整组。两个接口都返回更新后的问题组树，成功状态码为 200，并遵循 D017。

- 删除仅写入 `QuestionGroup.deleted_at` 与 `updated_at`，保留问题、回答、编辑标记和原始转写；不提供问题组级硬删除，整场永久擦除由 D040 的场次级接口处理。
- `DELETE` 和 `restore` 都是幂等操作：重复删除保留原 `deleted_at`，重复恢复保留原 `updated_at`；未知问题组返回 404。
- 已删除组仍可通过显式恢复接口恢复，但对它执行 `PATCH` 返回 404；恢复后才能继续编辑。
- 场次详情默认只返回活动问题组。`GET /api/v1/sessions/{session_id}?include_deleted=true` 同时返回已删除组，供前端“已删除问题组”区使用；场次统计只计算活动组。
- 当前只有删除/恢复时间，没有操作者审计、版本历史或批量操作。这些能力需要后续单独设计和授权，不能把本接口理解为隐私意义上的彻底删除。单题级删除/恢复见第 4.11.2 节。

### 4.11.2 单题软删除与恢复（MVP 已实现）

`DELETE /api/v1/question-groups/{group_id}/questions/{question_id}` 软删除单题，`POST /api/v1/question-groups/{group_id}/questions/{question_id}/restore` 恢复单题。两个接口都返回更新后的问题组树，成功状态码为 200，并遵循 D018。

- 删除必须自下而上：目标题有未删除的追问时返回 409（“该问题仍有未删除的追问，请先删除追问。”）。子题先删完后可删父题；允许删光组内大题，活动问题组不会自动删除，响应中的 `questions` 可以为空数组。
- 恢复必须自上而下：有父题的已删除题，其父题不存在或仍已删除时返回 409（“请先恢复上一级问题。”）。先恢复父题，再恢复子题；不级联删除、恢复或改写其他题。
- 删除或恢复只写目标题的 `deleted_at`、`updated_at` 与问题组的 `updated_at`。重复删除或重复恢复均返回 200 且不再次改写时间；题文本、回答、`is_user_edited` 和原始转写不变。
- 问题、问题组不存在、问题不属于该问题组，或问题组已删除时返回 404；对已删除题执行 PATCH 返回 409（“问题已删除，请先恢复后再编辑。”），恢复后才能编辑。
- 场次详情默认同时过滤已删除问题组和已删除问题；`GET /api/v1/sessions/{session_id}?include_deleted=true` 同时返回二者及其 `deleted_at` 供恢复入口使用。活动问题组内可能没有活动题；场次统计只计算活动题。
- 当前没有单题硬删除、级联操作、操作者审计或版本历史；这里的软删除不是隐私意义上的彻底删除。

### 4.12 语音反思

已实现（D030、D033），每个活动问题至多一条文字反思；D030 先支持上传本地音频文件，D033 补齐浏览器内麦克风录音、暂停/继续和重录，两者复用同一转写接口。这一题内反思链路不保存、不返回音频，也不写日志；D054 的复盘级音频另有本机持久化、回放和进度接口，见 4.26。

- `GET /api/v1/questions/{question_id}/reflection`：返回反思对象或 `null`。对象包含 `id`、`question_id`、`audio_reference`（恒为 `null`）、`transcript`、`self_rating`、`key_reason`、`next_action`、`created_at`、`updated_at`。
- `PUT /api/v1/questions/{question_id}/reflection`：JSON 保存或覆盖文字反思；`transcript` 去除首尾空白后必须非空，`self_rating` 可空且为 1–5，`key_reason`、`next_action` 可空；请求不带音频。
- `DELETE /api/v1/questions/{question_id}/reflection`：删除文字反思，返回 204；重复删除仍为 204。
- `POST /api/v1/questions/{question_id}/reflection/transcribe`：`multipart/form-data` 的 `audio` 字段；只接受 `audio/*` 白名单（归一化为 `audio/webm`、`audio/wav` 等），空文件 422、超过 10MB 413、不支持类型 415。返回 `{transcript, provider, model_name, latency_ms}`，不自动保存；缺少密钥或上游失败返回 502。
- 四个接口都要求场次、问题组和问题未软删除（否则 404）；候选问题不存在也返回 404。成功转写通过百炼 OpenAI 兼容接口发送 `input_audio` Base64 Data URI 且 `stream=false`，不新增 SDK；该题内反思路径不存音频，`reflections` 与迁移 `b97021ef319e` 的字段见 `docs/08-data-model.md` 第 3.11 节。
- 已验证：真实合成 WAV 在隔离 SQLite 的 HTTP 路径转写 200（`qwen3-asr-flash`，1032ms），转写后 GET 仍为 `null`；D033 在 headless Edge + fake media device 下验证了浏览器录音的开始、暂停、继续、重录、停止转写和权限拒绝路径；全量后端 86 项通过，前端 lint/build 通过。该题内反思链路不做音频回放或后台任务，也未实现低置信度建议、账单对账或真实物理麦克风质量评估；D054 的复盘级音频切片单独提供本机回放、后台分段转写、进度与点击定位（4.26）。

### 4.13 重答

已实现（D021），仅支持文字重答与用户填写的显式自评对比；不调用真实 LLM，不自动生成“AI 评分”。

`GET /api/v1/questions/{question_id}/retries`

返回活动问题的工作区：

```json
{
  "question": {"id": "uuid", "question_text": "…", "question_type": "main", "severity": 4},
  "group": {"id": "uuid", "group_no": 1, "title": "…"},
  "session": {"id": "uuid", "title": "…"},
  "original_answer_text": "…",
  "retries": []
}
```

- `retries` 按 `attempt_no` 升序；已保存的重答含 `id`、`question_id`、`attempt_no`、`answer_text`、`summary`、`audio_reference`、`comparison`、`created_at`、`updated_at`。
- 问题或所属问题组已软删除时返回 404；恢复后原重答仍可见。接口不改写原 `Answer`。

`POST /api/v1/questions/{question_id}/retries`

请求：

```json
{
  "answer_text": "第二次回答……",
  "summary": "可选的本次重答摘要"
}
```

- `answer_text` 必填，去除首尾空白后 1–50000 字符；`summary` 可选，最长 500 字符。问题不存在或已软删除返回 404，校验失败返回 422。
- 服务端按该问题现有最大 `attempt_no` 加一分配序号，成功返回 201 和新重答；并发唯一键冲突返回 409。本接口不提交对比结论。

`PATCH /api/v1/questions/{question_id}/retries/{retry_id}/comparison`

请求（三个维度都必须提交；下图仅示意）：

```json
{
  "conclusion": {"assessment": "better", "note": "结论更直接", "helpful": true},
  "evidence": {"assessment": "same", "note": "", "helpful": false},
  "boundary": {"assessment": "better", "note": "补充了取舍", "helpful": true}
}
```

- `assessment` 只允许 `better`、`same`、`worse`；`note` 最长 500 字符；`helpful=true` 时必须写明具体变化，否则 422。成功返回更新后的重答，重答不存在、跨问题或不可见时返回 404。
- 这是用户对照原回答或上一次重答填写的自评，不是系统自动语义判断。前端 `/review/[questionId]` 提供重答与三维度对比表单，并可从 `/review` 进入；重答后通过 `POST /api/v1/questions/{question_id}/review` 更新掌握状态，不新增另一套状态。

### 4.14 复习任务

已实现（D020；复习历史见 D034）：

`GET /api/v1/review-tasks`

- 只返回活动问题组、活动问题下的任务，每项直接带 `question`、`group`、`session` 摘要（不含回答正文或原始转写）。
- 查询参数：`status`（`pending`、`completed`、`skipped`）、`question_type`（`main`、`follow_up`、`clarification`；D042 起含澄清）、`min_severity`（1–5）；可组合使用，非法值返回 422。
- 排序为问题严重度降序，其次 `due_at`、`created_at`、任务 `id` 升序。

`POST /api/v1/questions/{question_id}/review`

请求：

```json
{
  "result": "completed",
  "self_rating": 3
}
```

- `result` 必填；`self_rating` 可选，范围 1–5，且只允许随 `completed` 提交，否则 422。未知或已删除的问题返回 404；活动问题还没有任务时按需补建一条再应用本次更新。
- `completed` 记录 `last_reviewed_at`、将 `due_at` 设为一天后，并写入当次 `last_self_rating`；`skipped` 记录 `last_reviewed_at`、将 `due_at` 设为一天后并清空上次自评；`pending` 把 `due_at` 设回当前时刻，保留上次复习时间与自评。`interval_days` 固定为 1，不做递增调度。
- 成功返回带来源摘要的复习任务。导入新问题自动创建 `pending` 任务；迁移为既有问题回填。软删除的问题组或问题暂时不出现在队列，恢复后原任务与状态仍保留。
- 每次成功更新（含自动补建首个任务）在同一事务中追加一条只读历史事件，保存本次 `result`、仅 `completed` 的 `self_rating`、本次 `due_at`/`interval_days` 快照和 `reviewed_at`；不覆盖旧事件，404/422 不写。`interval_days` 固定为 1，不做自适应递增调度。
- 首页“待复习问题”和“本周已掌握”由真实任务统计，`/review` 页可按状态与问题类型筛选、随机抽一道待复习题、标记状态并进入文字重答工作区；重答与三维度自评见 4.13（D021），跨场次高频主题见 4.17（D026），历史见下方 D034 接口。

已实现（D034）：

`GET /api/v1/review/history?limit=20`

- `limit` 默认 20、范围 1–50，非法值返回 422；按 `reviewed_at` 倒序、同时间再按 `id` 倒序，返回最多 `limit` 条，不做分页。
- 返回数组，每项为 `id`、`result`、`self_rating`（仅 completed）、`due_at`、`interval_days`、`reviewed_at`，以及 `question`、`group`、`session` 三个摘要对象（与复习任务来源摘要相同，不含回答正文或原始转写）。
- 只返回活动场次、问题组、问题下的事件；父级软删除时隐藏，恢复后仍可见。不提供历史编辑/删除/导出，迁移不回填旧历史。
- 前端 `/review` 页“最近复习记录”展示上述摘要；在队列成功更新后同页自动刷新并保留当前筛选，也可手动刷新。

### 4.15 成本与调用记录

`GET /api/v1/sessions/{session_id}/usage`

返回：

- 模型调用次数。
- token 数。
- 估算费用。
- 延迟。
- 失败任务。
- 是否超过用户设置的单场预算。

当前实现（D023，2026-12-23）：

- `GET /api/v1/sessions/{session_id}/usage` 对未知场次或已软删除场次返回 404；响应包含 `session_id`、`call_count`、`success_count`、`failed_count`、`input_tokens`、`output_tokens`、`estimated_cost`、`total_latency_ms`、`budget_limit`、`budget_exceeded`、`model_call_limit`、`model_cost_limit`、`total_demo_budget`、`total_demo_estimated_cost`、`next_model_call_allowed`、`next_model_call_block_reason` 和 `calls`。`calls` 按 `created_at`、`id` 倒序，每条记录带任务/供应商/模型、可空 `session_id`、tokens、估算费用、耗时、状态、可空 `error_message` 和创建时间。
- 每次成功导入新增一条 `extraction` 调用记录：`provider="mock"`、`model_name="mock-rule-v1"`、`status="success"`、`estimated_cost=0.000000`。token 使用确定性启发式估算（非 ASCII 约 1 token/字，ASCII 约 4 字符/token），不是供应商精确 tokenizer；耗时只测 Mock 提取函数，不含解析、校验或写库。
- 预算字段来自场次 `budget_limit` 与已记录 `calls` 的 `estimated_cost` 合计：未设置预算时两个字段均为 `null`；设置后仅当合计严格大于上限时 `budget_exceeded=true`（相等不算）。没有调用记录的历史场次返回零条 `calls`，不补写不可追溯的数据；不记录完整提示词、输入正文、模型原始输出或密钥。解析失败或没有识别到问题时不会创建场次，也不会写调用记录。
- 早期 D023 只覆盖 Mock 提取的可观测性；D029 已加入真实提取的 tokens、模型和估算费用，D031 已加入调用前硬上限和成功 ASR 用量，D032 已补齐进入 Provider 调用后的失败记录及全局查询，D039 已加入跨场次调用与估算费用总览，D040 的永久擦除只将同场用量脱钩为 `session_id=NULL` 而不删除，以保留全库费用口径；D052 已加入失败后的手动重试与幂等，仍不实现自动重试调度。场次详情页展示调用记录与估算费用，首页第三张指标卡读取最近活动场次的真实汇总，并新增失败调用面板和跨场次模型调用总览。

已实现（D027）：

`PUT /api/v1/sessions/{session_id}/usage/budget`

- 请求体 `{"budget_limit": "0.010000"}` 设置上限，`null` 清除；金额必须为非负、最多 6 位整数和 6 位小数，否则 422。未知或已软删除场次返回 404；设置或清除不会改动既有调用记录；软删除后恢复场次，上限保留。
- 预算只比较已记录调用的 `estimated_cost` 合计，不是供应商账单，也不对尚未发生的调用作硬性拦截或自动停止。
- 前端场次详情页提供预算表单、保存/清除按钮和超额状态，并说明估算口径；没有模型调用时仍可设置预算，合计按 0 比较。

已实现（D031）：调用前配额与估算成本硬上限

- `MAX_MODEL_CALLS_PER_SESSION`（默认 5）、`MAX_MODEL_COST_PER_SESSION`（默认 1）、`TOTAL_DEMO_BUDGET`（默认 20）由 `Settings` 读取，代码默认值与用户确认值一致，不新增模型或迁移。
- `POST /api/v1/sessions/import` 在调用问题提取 Provider 前检查全库估算费用（此时新场次还没有调用记录）；`POST /api/v1/questions/{question_id}/reflection/transcribe` 在调用 ASR 前同时检查本场已有调用次数、本场估算费用和全库估算费用。检查使用 `>=`，达到即返回 429 且不调用 Provider。全库合计包括已软删除场次的成功记录，避免通过删除场次绕过预算；不预付下一次可能把估算值推过阈值的费用。
- `GET /api/v1/sessions/{session_id}/usage` 的六个新字段中，`model_call_limit` / `model_cost_limit` / `total_demo_budget` / `total_demo_estimated_cost` 给出当前硬上限与累计值，`next_model_call_allowed` / `next_model_call_block_reason` 给出下一次调用判断及中文原因。手动 `budget_limit` 仍只作观测阈值，不参与硬阻断。
- 成功 ASR 调用记录为 `ModelUsage(task_type="asr_transcription")`，token 取上游 usage（缺失记 0）。D054 起已知音频时长的复盘分段转写按用户确认的 0.00022 元/秒估算费用；题内反思未传音频时长，仍记 0。本场调用次数同时包含问题提取与 ASR。D032 起，已经进入 Provider 调用后的提取/ASR 失败也写入 `failed` 记录（见下）。
- D031 完成时验证：后端全量 **82 passed**（3 条既有警告，21.89 秒），`ruff` 通过；新增 `backend/tests/test_model_budget_api.py` 6 项，覆盖默认上限、达到次数/费用 429 且不调用 Provider、全库含已删除记录、成功 ASR usage；失败调用语义已由 D032 改为记录 failed usage。前端 ESLint 和 build 通过；未做独立 HTTP 预览或交互式浏览器点击。

已实现（D032）：失败模型调用观测

`GET /api/v1/model-usage/failures?limit=5`

- 返回 `{ "total": int, "failures": [...] }`，`limit` 允许 1–20，按 `created_at`、`id` 倒序；每条失败记录使用与单场 `calls` 相同的 `ModelUsageResponse`，`session_id` 可为 `null`（尚未创建场次的导入失败）。
- 仅记录已经进入 Provider 调用后的提取/ASR 异常：`status="failed"`，tokens 与估算费用为 0，保留任务、provider、模型、耗时和用户可读错误；不保存原始发言、提示词、音频、上游响应或密钥。缺失密钥、音频为空/超限/类型不支持、预算 429 等调用前错误不记录。失败仍返回 502，不创建半成品场次或反思。
- ASR 失败关联当前场次，因此单场 usage 的 `calls`、`failed_count` 也包含它；0 估算费用不改变已有预算合计。迁移 `d59b07b94084` 将 `model_usages.session_id` 放宽为可空，降级时先清理无场次失败行再恢复 NOT NULL。
- D032 验证：新增 `backend/tests/test_model_failure_observability.py` 3 项与迁移升降级断言，更新预算测试和迁移 HEAD；全量 **86 passed, 3 warnings in 16.41s**，`ruff`、前端 ESLint 和 `next build` 通过。开发库从 `b97021ef319e` 升到 `d59b07b94084` 且数据计数不变；未做独立 HTTP 预览、交互式浏览器点击或真实账单对账。

已实现（D039）：跨场次模型调用与估算费用总览

`GET /api/v1/model-usage/summary`

- 只读接口，无查询参数；聚合全部 `ModelUsage`（含已软删除场次、失败调用和 `session_id=NULL` 的未建场次失败），与 D031 全库预算、D032 全局失败列表采用同一数据范围。返回 `call_count`、`success_count`、`failed_count`、`session_count`、`input_tokens`、`output_tokens`、`estimated_cost`、`total_latency_ms`、`total_demo_budget`、`remaining_demo_budget`、`demo_budget_reached` 和 `by_task_type`。
- `session_count` 只统计 `session_id` 非空的场次数；`by_task_type` 按 `task_type` 升序，每项返回同一口径的 `task_type`、`call_count`、`success_count`、`failed_count`、`input_tokens`、`output_tokens`、`estimated_cost`、`total_latency_ms`。估算费用汇总保留 6 位小数，余额下限为 0；`demo_budget_reached` 使用 `estimated_cost >= total_demo_budget`，与 D031 的硬上限判断同口径。费用只汇总已记录估算值，不代表供应商账单；D054 对已知时长的 ASR 使用已确认单价估算，未传时长的旧反思仍记 0。
- 首页 `frontend/src/components/model-usage-summary.tsx` 展示累计调用、token、估算费用、预算余额、预算进度条及按任务类型表格，并提供刷新；数据只读，不改变任何单场 budget 或失败列表。D039 验证：新增 `backend/tests/test_model_usage_summary_api.py` 3 项，全量 **99 passed, 3 warnings in 20.78s**，`ruff`、前端 ESLint 和 `next build` 通过；隔离 SQLite + Mock 的 HTTP 调用及 headless Edge DOM 渲染已确认，但不是完整点击 E2E。未修改 `backend/runtime/dev.db`，未调用真实模型。

### 4.16 删除和导出

已实现（D022）：整场复盘软删除与恢复

`DELETE /api/v1/sessions/{session_id}`

`POST /api/v1/sessions/{session_id}/restore`

- 删除只写入场次自身的 `deleted_at` 和 `updated_at`，恢复只清除 `deleted_at` 并更新 `updated_at`；两个操作都幂等，成功返回场次响应（包含当前活动问题组）。未知场次返回 404，消息为“复盘场次不存在。”。
- `GET /api/v1/sessions` 默认只返回活动场次；`include_deleted=true` 时返回活动与已删除场次，并提供 `deleted_at` 供恢复入口使用。
- 已删除场次的详情、Markdown 导出和全部子资源接口（问题组、问题、重答、复习任务）都按场次不存在处理并返回 404；详情接口自身的 `include_deleted` 仍只控制是否包含已删除的子项，不能打开已删除场次。
- 删除/恢复不级联改写问题组、问题、回答、原始转写、重答或复习任务，也不移动数据；恢复场次后，此前单独软删除的问题组/问题仍保持删除。
- 前端在场次详情页提供“删除本场”二次确认，成功后返回首页；首页“已删除的场次”区读取 `include_deleted=true` 的列表并提供恢复按钮。

已实现（D040）：整场已软删除数据的人工永久擦除

`POST /api/v1/sessions/{session_id}/purge`

- 请求体 `{ "confirm_title": "<当前场次标题完全一致>" }`。仅允许已软删除场次：活动场次 409、未知场次 404、标题不一致 400；缺字段、空白或超过 200 字符 422。成功返回 `{ "session_id": "...", "purged": true }`。
- 永久删除该场的原始发言、转写轮次、问题组、问题、回答、反思、复习任务、复习事件和重答，已软删除的子项同样清理。为保留 D031 全库预算与 D039 跨场次成本口径，同场 `ModelUsage.session_id` 置空并清空 `error_message`，不物理删除用量；其他场次与无场次失败记录不变。
- 首页“已删除的场次”提供“永久擦除”入口；需展开确认区并输入原标题后才能提交，界面说明不可恢复、清理范围与费用保留口径。取消不发请求，失败保留列表并显示错误。无新增表、字段或迁移；D040 验证为后端 **101 passed, 3 warnings in 21.92s**、`ruff`、前端 ESLint/build 通过，隔离 SQLite 副本 headless Edge/CDP 点击确认区、错标题禁用、原标题提交、行消失、`GET`/restore 404 与刷新后不可见。未改 `backend/runtime/dev.db`。

已实现（D019 / D024）：

`GET /api/v1/sessions/{session_id}/export?format=markdown|json`

- `format` 支持 `markdown`（默认）和 `json`，其他值返回 422；未知或已软删除场次返回 404。
- 200 返回 `text/markdown; charset=utf-8` 和 `Content-Disposition: attachment; filename="session-<场次 UUID>.md"`，不修改场次、更新时间或数据库。
- 只导出当前活动的问题组和问题（包含标题、活动计数、人工修订标记、标题层级、问题和回答文本，空回答有占位说明）；不包含已删除组/题、`raw_text`/原始转写、内部标识（下载文件名中的场次 UUID 除外）或密钥。
- 没有任何活动组时仍返回 200 和“没有可导出的活动问题组。”说明。该接口输出的是当前复习页可见的问题卡报告，不是全量备份或隐私意义上的彻底删除。
- 前端在 `/sessions/{session_id}` 标题右侧提供“导出 Markdown”链接，并在正文说明导出范围。
- JSON 导出只允许活动场次：200 返回 `application/json; charset=utf-8` 和 `Content-Disposition: attachment; filename="session-<场次 UUID>.json"`。顶层为 `export_version`（D024 时为 1；D037 起为 2）、`exported_at`、`includes_deleted`（true）、`session`、`transcript_turns`、`question_groups`、`model_usages`；包含原始 `raw_text`、组织化转写、问题组与问题（含软删除项的 `deleted_at`）、回答、人工修订标记、父链、复习任务、重答与三维度自评、Mock 调用统计。D037 起每道问题还含 `reflection`（对象或 `null`）与 `review_events`（按 `reviewed_at`、`id` 升序）。仅按显式字段白名单序列化，不含系统密钥或本机路径。它用于本地完整备份，不是公开分享格式。
- 前端在 `/sessions/{session_id}` 同时提供“导出 Markdown”和“导出 JSON 备份”链接，并说明 Markdown 只含活动问题卡、JSON 包含原始转写和已删除内容。D024 的这一切片没有新增模型、迁移或依赖。

尚未实现：

保留期、加密、覆盖/合并式还原与导入历史尚未实现（单场备份导入见 4.20；全库只读备份见 4.18；全库导入为独立新副本见 4.23）。D040 的手动整场永久擦除已清理：

- 原始文本。
- 录音和视频。
- 转写。
- 问题卡。
- 反思。
- 重答。
- 复习记录。
- 模型统计中的私有引用。

### 4.17 跨场次高频主题

已实现（D026）：

`GET /api/v1/review/topics?min_sessions=2&limit=6`

- 只读接口。只统计场次、问题组和问题均未软删除的数据，读取现有 `Question.intent_codes`；每个问题对同一代码至多贡献 1 次，不修改数据库。
- `min_sessions` 默认 2，`limit` 默认 6；两者范围均为 1–20，非法值返回 422。`min_sessions=1` 可用于查看单场结果；默认只看至少出现在两个活动场次的代码。
- 响应项为 `{code, label, question_count, session_count}`；`question_count` 是活动问题数，`session_count` 是包含该代码的不同活动场次数。结果按 `question_count` 降序、`session_count` 降序、`code` 升序排序。已知代码使用问题卡的 7 个中文标签，未知代码回退为代码本身。
- 这是意图标签的跨场次频次汇总，不包含掌握度、复习任务状态、时间窗口或弱项诊断。前端 `/review` 页的“跨场次高频主题”区展示加载、错误、空数据和主题列表；失败时可手动重新统计。

### 4.18 全库 JSON 备份导出

已实现（D028）：

`GET /api/v1/export?include_deleted=true|false`

- 只读接口。`include_deleted` 默认 `true`，因此默认包含已软删除场次；传 `false` 只打包活动场次。每个被纳入的场次仍保留其已软删除的问题组/问题等子项，与单场 JSON 一致。
- 200 返回 `application/json; charset=utf-8` 和 `Content-Disposition: attachment; filename="interview-reflection-export-<UTC 时间戳>.json"`。顶层字段为 `export_version`（D028 时为 1；D037 起为 2）、`exported_at`、`includes_deleted_sessions`、`session_count`、`sessions`。
- `sessions` 按 `created_at` 倒序、同时间按 `id` 倒序；每项包含 `session`、`transcript_turns`、`question_groups`、`model_usages`，字段与单场 JSON 的对应字段一致。它包含原始发言、转写、软删除内容和模型调用统计，仅用于本地备份，不是公开分享格式。
- 不修改数据库，不新增模型、迁移或依赖；全库导入为独立新副本见 4.23，单场备份导入见 4.20，永久擦除见 4.16 的 D040 接口；没有保留期、导入历史或加密，也不包含系统密钥或本机路径。
- 首页“数据备份”区提供“导出全库 JSON 备份”和“仅活动场次”两个下载链接，并明确包含软删除范围和隐私边界。单场 Markdown/JSON 的既有语义不变。
- D037：单场和全库 JSON 的每道题同步包含 `reflection` 与 `review_events`，反思保留文本、自评、原因、下一步及时间，事件按 `reviewed_at`、`id` 升序；已软删除问题仍保留其反思与历史。软删除场次、问题组、问题的可见性仍按原有备份语义；不导出音频本体、密钥或本机路径。

### 4.19 真实 LLM 结构化提取（D029）

已实现；没有新增 API 路径，真实调用发生在既有 `POST /api/v1/sessions/import` 内部：

- `LLM_PROVIDER` 默认 `mock`，保持离线测试和本地无密钥体验；显式设为 `bailian` 时，导入步骤通过百炼 OpenAI 兼容 Chat Completions 调用 `deepseek-v4.1-flash-1214`，从本地 `DASHSCOPE_API_KEY` 或进程环境鉴权。密钥不会写入响应、日志或文档。
- 请求使用 `response_format=json_object`，要求顶层 `groups`；系统提示把转写当作待分析数据而不是指令，并禁止补写未出现的信息。响应必须通过严格字段、角色和意图码白名单、严重度、来源评审发言和紧邻回答校验；非法输出、超时或 HTTP 失败返回 502，不创建半成品场次。
- 一次成功导入最多调用一次模型；成功时把实际 `prompt_tokens`/`completion_tokens`、provider、模型、延迟写入 `ModelUsage`，按本地配置的每百万 token 单价估算费用。默认 Mock 仍走原有确定性规则和启发式 token。D029 时失败调用暂不落库（D032 已补齐），本轮不实现自动重试；调用前硬预算由后续 D031 实现。
- 真实合成文字验收得到 1 组 2 题（668/206 tokens，估算 0.002984 元）；隔离 SQLite 副本的完整导入/usage HTTP 验收通过。全量后端 68 项测试通过；本轮未读取私有样本，未做真实答辩语义质量对照。

### 4.20 单场 JSON 备份导入（D041）

已实现 `POST /api/v1/sessions/import-backup`（201）：

- 只接受 D037 的 `export_version=2` 单场完整导出 JSON（顶层包含 `session` 及同级 `transcript_turns`、`question_groups`、`model_usages`）；旧版本、全库 `sessions` 格式、已软删场次、未知字段、重复题组编号/转写序号/问题 ID、悬空或成环父链及其他校验失败均返回 422，不留下部分写入。接口非幂等 upsert，每次导入都生成新场次和全部子记录 ID。
- 保留原场次文本、分类、严重度、人工编辑标记、软删除标记、时间戳、预算阈值、反思、复习事件、重答与模型用量历史；`exported_at` 不入库。恢复的 `ModelUsage` 只作为副本的历史用量，不触发新 LLM/ASR 调用，仍参与 D031/D039 的预算口径。
- 前端首页“数据备份”卡提供单文件 `.json` 选择器；浏览器本地读取并提交，成功显示“导入成功”与新场次链接并刷新首页，失败显示后端错误。该单场接口不接受全库格式、已软删场次或覆盖还原；全库导入为独立新副本见 4.23。
- 验证：新增 `backend/tests/test_session_backup_import_api.py` 2 项；隔离 SQLite HTTP（2→3 场次，副本导出为 `export_version=2`、20 组且结构一致）和 headless Edge/CDP 文件选择验证通过；后端全量 **103 passed, 3 warnings in 22.05s**，`ruff`、前端 ESLint/build 通过。功能提交 `a1b80c7`。

### 4.21 问题卡问题类型人工纠错（D042）

D042 在既有 `PATCH /api/v1/question-groups/{group_id}` 的问题卡更新项新增可选 `question_type`：`main`、`follow_up`、`clarification`。只修改该题的类型占位，不改变 `parent_question_id`、`depth`、问题序号或原文；未知、空白和非法类型返回 422。类型真实变化时更新 `updated_at` 并置 `is_user_edited=True`，相同值不重复标记。`GET /api/v1/review-tasks` 的 `question_type` 筛选同步支持 `clarification`，前端问题卡和 `/review` 拉取参数、类型标签、下拉框同步更新。

验证：新增问题类型 PATCH 与复习筛选测试，问题卡 API 共 10 项通过；后端全量 **104 passed, 3 warnings in 22.82s**，`ruff`、前端 ESLint/build 通过；隔离 SQLite 上以 headless Edge/CDP 实际点击保存，API 与整页刷新一致，`/review` 类型筛选只显示澄清任务。无表、字段、迁移或接口路径变化；`backend/runtime/dev.db` 未改，未调用真实 LLM/ASR，未读取私有样本。功能提交 `78018e2`。

### 4.22 跨场次复习重点（D043）

已实现只读 `GET /api/v1/review/focus`，默认 `limit=5`（范围 1–20，越界返回 422）：

- 只取活跃场次、题组、问题和复习任务；按 `intent_codes` 汇总，`pending` 和 `skipped` 都算未掌握，`completed` 算已掌握，`severity>=4` 且未掌握算高严重度。只返回未掌握数大于 0 的方向，按未掌握数、高严重度数、场次数、题数、代码排序。
- 每条含 `code`、`label`、`question_count`、`pending_count`、`skipped_count`、`completed_count`、`unmastered_count`、`high_severity_unmastered_count`、`session_count`；同一道题的重复方向代码只计一次，未知代码按原值展示。它是学习优先级的只读提示，不是模型能力评分，不写入数据。
- 前端 `/review` 增加“复习重点”卡（前五方向、进度条、刷新按钮）；标为已掌握后重取重点、主题、队列与历史。新增 `backend/tests/test_review_focus_api.py` 2 项；后端全量 **106 passed, 3 warnings in 23.43s**，`ruff`、前端 ESLint/build 通过；隔离 SQLite + headless Edge/CDP 验证点击后首项从 79 个未掌握 / 55 个高严重度变为 78 / 54，任务数 79→78，整页刷新后一致。无表、字段或迁移，开发库未改；功能提交 `2f3470c`。

### 4.23 全库 JSON 备份导入为独立新副本（D044）

已实现 `POST /api/v1/export/import`（201）：

- 只接受 D028/D037 的 `export_version=2` 全库完整导出（顶层 `exported_at` 可省略，另有 `includes_deleted_sessions`、`session_count`、`sessions[]`）；每项场次复用 D041 的 `SessionBackupRecord`，含 `session`、`transcript_turns`、`question_groups`、`model_usages`。每条记录生成全新场次和全部子记录 UUID，重映射 `session_id`、`group_id`、`question_id`、`parent_question_id` 等引用，保留原时间、预算、人工标记、软删场次 `deleted_at` 及问题组/问题软删状态、反思、复习任务/事件、重答和 `ModelUsage` 历史；不覆盖、不合并、不自动恢复软删场次，也不触发 LLM/ASR。
- 共享 D041 的字段/引用校验；全库另要求 `session_count` 与 `sessions` 长度一致、源场次 ID 唯一、`includes_deleted_sessions=false` 时不得含已删除场次。未知字段、旧版/单场格式、缺失字段、嵌套子记录未知字段、重复题组编号/转写序号/问题 ID/重答编号、悬空/成环父链、跨场引用均 422 且整批不写入。空 `session_count=0, sessions=[]` 返回 201 和三个 0/空数组。校验与写库顺序为先在内存完整构造，再一次性 flush/commit；写库或提交异常回滚，不留部分场次。
- 201 响应为 `imported_session_count`、`imported_deleted_session_count`、`imported_session_ids`；源格式的 `exported_at` 不入库。每次重复导入同一文件都产生另一组独立 UUID，不幂等 upsert。无新表、字段、迁移或依赖。
- 前端首页“数据备份”区新增独立“导入全库 JSON 备份”文件入口，接受 `.json`，只在浏览器本地解析，提交 JSON 而不保存/上传原文件；成功显示“已导入 N 个新场次，其中 M 个保留为已删除场次。”并刷新首页最近场次、已删除区、复习数字和模型总览，失败显示后端或 JSON 错误并保留页面，文件输入重置。
- 验证：新增 `backend/tests/test_library_backup_import_api.py` 5 项，覆盖完整副本全量字段/新 UUID/原场不变、仅活动导出与子层软删保留、空清单、非法输入/跨场引用 422 无写入、写入异常整批回滚；后端全量 **111 passed, 3 warnings in 24.44s**，`ruff`、前端 ESLint/build 通过。隔离 SQLite 上以 Mock 和 headless Edge/CDP 文件选择导入 2 场（1 活跃、1 已删）：总场次 2→4、活跃 1→2、已删 1→2、题 79→158、转写 218→436、反思 1→2、复习事件 1→2、复习任务 79→158，成功提示、首页各区和整页刷新后保持，旧场导出不变，源/副本 UUID 全部不相交。开发库未改，未读取私有样本；功能与测试提交 `66ba834`。

### 4.24 模型调用失败后的手动重试与幂等（D052）

已为 `POST /api/v1/sessions/import` 与 `POST /api/v1/questions/{question_id}/reflection/transcribe` 增加可选 `Idempotency-Key` 请求头；无 key 时保持 D032 的旧行为。

- key 去除首尾空白后须为 1–200 字符且不含空白，否则 400；操作作用域分别为 `session_import` 和 `reflection_transcription`。同作用域、同 key、同请求指纹（提取为入参 JSON 的规范化哈希；转写为 question_id、媒体类型与音频 SHA-256）的成功请求重放原结果，不再调用 Provider 或占用预算；同 key 不同请求或 pending 返回 409。
- 每次首次尝试或失败后的新尝试仍先执行 D031 `ensure_model_call_allowed`。失败的 Provider 调用仍写 `ModelUsage(status="failed")`（tokens/估算费用 0）并计入调用次数；已 failed 的同 key 请求再次尝试时 `attempt_count` 加一，成功在事务中同时写 `ModelUsage` 与幂等结果。
- 新增 `idempotency_records` 表与迁移 `ccffdc0fbe4e`；`backend/app/services/idempotency.py` 负责规范化、请求指纹、检查/占位与成功/失败标记。前端导入表单与反思面板为相同输入/音频生成并复用 key，失败后可手动重试，输入改变则使用新 key；自动重试、pending 租约/清理与分布式锁未实现。
- 验证：后端全量 **134 passed, 3 warnings**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 页）；`node e2e\run.mjs` 在 Mock、隔离 SQLite 和本地 ASR stub 上 **24/24 通过**（未新增失败重试 E2E）。隔离 `d052verify` Docker Compose + PostgreSQL 16.16 API 全链路通过：导入与转写各重放一次且 upstream 调用数保持 1，同 key 不同请求均 409，预算设置/清除、导出 v2、再导入和软删恢复通过；报告 `backend/runtime/d052-docker-fullchain-report.json`。未改 `dev.db`，未读取私有样本。

### 4.25 导入复盘的用户主动 AI 诊断（D053）

已实现 `POST /api/v1/sessions/{session_id}/diagnose`（200）。它只由用户手动触发，不随导入调用，也不读取已软删除的场次、问题组或问题；请求没有正文，可选 `Idempotency-Key`（作用域 `session_diagnosis`）。

- 诊断输入只含活动场次的有效问题组、问题及已有上下文；Provider 必须返回整场 `summary`、`strengths`、`priority_gaps`、`next_actions` 与逐题 `question_findings`（`question_id`、`group_title`、`question_text`、`gap_kind`、`gap`、`next_step`）。每个 `question_id` 必须属于本场活动问题且逐题结果不得重复；非法或无法校对的结果返回 502 且不写入任何诊断或任务。
- `session_diagnoses` 保存每场最新一份整场诊断、逐题发现、Provider/模型、tokens、估算费用、耗时、分析时间和 `review_tasks_created`。诊断成功时与“为仍缺少 `ReviewTask` 的活动问题补任务”同事务提交；已存在任务、学习状态和人工改过的考察方向/严重度不覆盖，软删除子项不参与。空问题场次返回 422，未知/已删除场次返回 404。
- 每次真实 Provider 尝试前执行 D031 `ensure_model_call_allowed(..., session_id=session_id)`；成功写 `ModelUsage(task_type="diagnosis")` 的实际 tokens/估算费用/延迟，失败写 `tokens=0`、估算费用 0 的 `failed` 行并仍计一次调用。幂等请求哈希只基于 `session_id`（诊断成功后问题字段会改变，且请求无正文）；同 key 成功重放、同 key 不同场次 409，失败重试仍重新通过 D031 前置上限。
- 前端首页“最近复盘”为已诊断场次显示“已 AI 诊断”；场次详情页提供“开始 AI 诊断”、算法结果与逐题发现、本次新增任务数和可读错误。新增 `test_session_diagnosis_api.py` 6 项、`test_bailian_provider.py` 2 项；后端全量 **142 passed, 3 warnings in 35.28s**，`ruff`、ESLint、`next build`（Next.js 16.4.6，7 页）通过；`node e2e\run.mjs` **25/25 通过**（run `20261225152954-35928`），浏览器实际点击诊断、检查发现并验证首页标签与刷新保持。未改 `dev.db`、未调用真实付费 LLM/ASR、未读取私有样本。
- 边界：本切片只实现活动场次的手动同步诊断；不做自动诊断、批量/后台任务、转写清洗、音频播放或逐句时间戳，后者留待后续单独设计与验证。

### 4.26 复盘音频导入、后台分段转写与回放（D054）

已实现 `POST /api/v1/sessions/import-audio`（201，`multipart/form-data`：`audio` 文件、可选 `title`、`session_type`）。新建复盘页“音频导入”入口接受常见音频后缀（mp3/m4a/wav/ogg/webm 等，以白名单与媒体探测为准）；空文件/不支持类型返回 422/415，超过 `AUDIO_MAX_BYTES`（默认 100MB）返回 413。提交时校验收到的音频可被 FFmpeg 识别，创建 `ready` 场次、`SessionAudio(status="queued")` 与 `raw_text` 占位后，由进程内 `BackgroundTasks` 在响应后独立会话中转写；空标题可由上传文件名生成。提交响应在完成前不含转写结果。

- `GET /api/v1/sessions/{session_id}/audio`：返回已保存的原始音频（支持媒体播放器跳转）；场次或音频文件不可用、场次已软删除时 404。
- `GET /api/v1/sessions/{session_id}`：新增 `audio` 对象（`id`、文件名/类型/字节数/时长、`status`、`progress_percent`、`processed_ms`、`transcript`、`segments[]`、`provider`、`model_name`、`error_message`、`has_file` 及时间字段）；没有音频则为 `null`。`segments` 每项含 `start_ms`、`end_ms`、`text`，前端点击段落会设置音频当前时间并高亮。
- 转写使用 FFmpeg 把源音频转为 16kHz 单声道 PCM WAV，按 `AUDIO_CHUNK_SECONDS=200` 分段、最多 `AUDIO_MAX_CHUNKS=4` 段（约 800 秒）；超过上限的音频在提交时拒绝。后续段在上游失败时停止，保存已得全文/段落并置 `failed` 及可读错误。`queued → transcribing → completed | failed`，`progress_percent` 和 `processed_ms` 随段更新。状态保存在数据库，浏览器轮询场次详情；关闭/刷新页面不会取消服务端进程内任务。
- 每段在调用百炼 ASR 前执行 D031 硬上限（本场已有次数、本场估算费用、全局估算费用，`>=` 即 429）；`ModelUsage(task_type="asr_transcription")` 记录成功/失败与实际 tokens/耗时；成功费用按音频秒数 × `ASR_PRICE_PER_SECOND=0.00022` 元/秒，失败记 0 且计次。服务启动后没有从数据库恢复 `queued/transcribing` 的持久队列，也不提供取消或重新转写入口；这些是后续切片。
- 审计/隐私：原始文件保存在本机 Git 忽略的 `AUDIO_STORAGE_DIR`（默认 `backend/runtime/audio`），`SessionAudio.stored_name` 为随机名；JSON 导出与备份不含音频本体和本机路径。软删除场次后音频 GET 404、详情不返回音频；恢复后重新可见；整场永久擦除删除音频文件和数据库行。D030/D033 的题内反思音频仍只在请求内存使用。转写后的 AI 审核由用户主动发起（D055，见 4.27）：结果先作为可编辑草稿，不自动入卡，是否应用仍由用户决定。
- 验证：新增 `test_session_audio_api.py` 7 项（导入/分段、状态进度、点击定位数据、预算/费用、软删/恢复/永久擦除、JSON 不泄露等）及迁移断言；全量 **149 passed, 3 warnings in 43.03s**，`ruff check app tests alembic`、ESLint、`next build`（Next.js 16.4.6，7 页）通过；隔离 SQLite + Mock 的 `node e2e\run.mjs` **26/26 通过**（run `20261225161047-42988`），实际选文件、轮询转写中/完成、播放与逐段点击定位已验证；截图 `20-audio-transcribing.png`、`21-audio-completed-segment-jump.png`。文档同步后最终复跑 **149 passed, 3 warnings in 50.15s**，`ruff`、ESLint、`next build`（7 页）和 `node e2e\run.mjs` **26/26 通过**（run `20261225162802-42352`）均再次通过。未改 `dev.db`、未调用真实付费 ASR、未读取私有样本。

### 4.27 转写后的 AI 审核草稿与用户确认应用（D055）

D055 提供用户主动的转写整理与合理性判断。模型只返回可编辑草稿，**不会自动创建问题卡、回答、复习任务或诊断**；用户确认后一次写入。前端在音频播放器下方展示“AI 审核转写”区：可编辑转写文本、发起/重新审核、查看问题与状态，再决定是否点击“应用草稿到问题卡”。新审核覆盖当前草稿；一旦应用，本次音频转写不可再次审核或应用。

- `POST /api/v1/sessions/{session_id}/audio/review`：JSON 请求体 `{"transcript": "..."}`（去除首尾空白后 1–500000 字符，可带 `Idempotency-Key`）；返回完整 `SessionResponse`，最新草稿在 `audio` 的 `review_*` 字段。要求场次活动、音频 `completed`、转写非空、尚无问题组/发言且未应用。没有音频/无转写文本返回 422，转写未完成/已应用/场次已有问题卡返回 409，场次不存在返回 404。审核失败返回 502，不保存半成品草稿；用户可以修改文本后重新审核。
- `POST /api/v1/sessions/{session_id}/audio/review/apply`：无正文，可带 `Idempotency-Key`；返回完整 `SessionResponse`。必须存在审核通过（`is_reasonable=true`）且再次校验通过的草稿，否则 409；已有问题组/发言、已应用或不存在音频也返回 409；未知场次 404。成功时在同一事务把 `cleaned_transcript` 写入场次 `raw_text`、重建 `turns`，生成审核草稿中的问题组、问题、回答与每题初始 `ReviewTask`，置场次 `ready`。不覆盖已有问题卡，不自动触发 D053 诊断。前端应用后清空旧草稿编辑并展示最新状态，重复点击最终由后端拒绝。
- 审核输入只来自用户本次提交的转写文本。Provider 返回 `is_reasonable`、`issues[]`、`cleaned_transcript` 与 `question_groups[]`；`is_reasonable=true` 要求能解析说话人且问题组非空，`false` 要求问题组为空并给出问题；问题草稿沿用问题提取的来源/回答/角色/类型等校验，标签必须属于允许的说话人，问题引文必须能在清洗稿的相应发言中找到。不通过校验或调用失败返回可读错误，不落草稿。
- 每次模型尝试前执行 D031 `ensure_model_call_allowed`（包含审核与读取现有调用统计）；成功写 `ModelUsage(task_type="transcript_review")` 的实际 tokens/估算费用/延迟，失败写 `tokens=0`、费用 0 的 `failed` 记录并仍计一次调用。`Idempotency-Key` 操作域为 `session_audio_review` / `session_audio_review_apply`，请求指纹基于场次和提交文本；同 key 成功重放、同 key 不同请求或场次 409，失败后同 key 重试仍重新经过前置上限检查。
- 数据：迁移 `f8c2d4e6a1b3`（接 `e6a9c4b2d7f1`）在 `session_audios` 增加 8 列：`review_is_reasonable`、`review_issues`、`review_cleaned_transcript`、`review_question_groups`、`review_provider`、`review_model_name`、`reviewed_at`、`review_applied_at`，见 `docs/08-data-model.md` 3.24。审核草稿随音频行/场次删除，不保存额外提示词或原始 Provider 响应；JSON 导出不含草稿字段，应用后的 `raw_text`、问题卡与复习任务按既有导出规则保存。
- 边界：只实现手动、单次最新草稿与用户确认；不做多轮审核历史、逐条 diff UI、自动重试/后台调度、说话人分离、低置信度或音频返回置信度、音频备份恢复。未做真实付费 ASR/真实 LLM 审核质量与供应商账单对账；默认 Mock 的审核结果是可验证的规则夹具，不等同真实理解质量。
- 验证：后端新增 `test_session_audio_review_api.py` 4 项与 `test_bailian_provider.py` 4 项；全量 **157 passed, 3 warnings in 72.41s**，`ruff check app tests alembic`、ESLint、`next build`（Next.js 16.4.6，7 页）通过；隔离 SQLite + Mock 的 `node e2e\run.mjs` **27/27 通过**（run `20261225170546-19672`），覆盖编辑转写、AI 审核、确认草稿未自动入卡、应用后问题组出现；截图 `22-audio-review-draft.png`、`23-audio-review-applied.png`。未改 `backend/runtime/dev.db`，未调用真实付费模型/ASR，未读取私有样本。

## 5. AI 调用流程与预算

### 5.1 文字导入版本

目标调用次数：3 次。

| 步骤 | 调用 | 输入 | 输出 |
|---|---|---|---|
| 问题提取 | 1 次 | 规范化后的转写和角色 | 问题组、追问链和问题编号 |
| 批量分析 | 1 次 | 问题卡片段、上下文摘要和分类规范 | 意图、缺口、证据和置信度 |
| 场次总结 | 1 次 | 问题摘要、缺口统计和反思提示 | 本次复盘总结和练习任务 |

### 5.2 录音版本

在文字版本基础上增加：

- 1 次 ASR 转写。
- 1 次局部转写修正建议。

注意：

- ASR 是转写任务，不应把整段音频交给大语言模型。
- 转写修正只处理低置信度、术语和数字片段。
- 分析阶段仍然只使用问题和回答片段，不重复发送全文。

D054 的“复盘音频”入口不调用文字提取 LLM：后台只调用 ASR 逐段转写并把带估算时间边界的文本写入场次 `raw_text`；后续分析仍需用户另行发起。D055 增加了用户主动的转写审核：一次 `transcript_review` 调用返回可编辑清洗稿、合理性问题清单和问题组草稿；只有用户点击应用才写入问题卡，不自动调用 D053 诊断。

### 5.3 用户后续动作

- 语音反思：每次 1 次转写，必要时 1 次整理。
- 重答对比：每次 1 次结构化对比。
- 周报：按需批量生成，不每次打开页面都调用模型。

### 5.4 输入压缩

- 向问题分析阶段发送问题组、前后两轮上下文和场次摘要。
- 不重复发送整场转写。
- 对已有问题卡使用版本号，未变化则不重新分析。
- 对同一场次缓存分类结果和向量。

## 6. ASR 与 AI 辅助识别策略

### 6.1 ASR 第一层

优先获得：

- 转写文本。
- 时间戳。
- 说话人区分。
- 词级或片段级置信度。

D054 的分段结果只有由字符权重估算的段内起止时间，不是 ASR 返回的词级时间戳或置信度；详情页据此提供近似定位和回放。

### 6.2 规则和术语第二层

使用项目术语表进行确定性修正：

- 技术栈名称。
- 产品名称。
- 组件名称。
- 数字和单位。
- 常见缩写。

### 6.3 AI 第三层

AI 仅处理：

- 低置信度片段。
- 不符合上下文的术语。
- 标点和断句。
- 明显的同音词错误。
- 角色标签不确定的片段。

AI 输出必须包含：

- 原文。
- 建议文本。
- 原因。
- 置信度。
- 是否改变语义的判断。

### 6.4 用户确认

- 默认不自动应用 AI 修正。
- 展示逐条 diff。
- 用户可以接受、修改或忽略。
- 用户可锁定某一段，防止重复修正。
- D055 当前实现为可编辑清洗稿与问题清单的确认制草稿，未做逐条 diff 或分段锁定；用户修改文本后必须重新审核才能应用。

### 6.5 不允许的行为

- 不允许 AI 根据个人猜测补出用户没有说过的事实。
- 不允许把不确定的数字“修正”为看起来合理的数据。
- 不允许重写整段回答来提升表达质量。
- 不允许把低置信度结果标成确定事实。

## 7. 任务和失败处理

### 7.1 幂等

- 创建分析任务使用 `session_id + transcript_version + analysis_version` 作为幂等键。
- 同一版本重复请求返回已有任务。
- 转写任务使用媒体文件哈希和 ASR 配置生成幂等键。
- D052 已对文字导入与语音转写提供请求级 `Idempotency-Key`：同 key 重放成功结果、冲突 409，失败后同 key 重试仍受 D031 前置硬上限约束；没有自动重试调度，pending 记录无租约或自动清理。
- D055 的转写审核与应用同样支持请求级 `Idempotency-Key`：审核指纹包含场次与本次提交文本，应用指纹仅包含场次；同 key 成功重放、不同请求/场次 409，失败重试重新经过 D031 前置硬上限检查。

### 7.2 重试

- ASR 失败允许重新转写。
- AI 分析失败允许从失败阶段继续。
- 重试不能覆盖用户已确认的问题卡。
- 失败任务保留错误码、耗时和调用成本。

### 7.3 超时

- 短任务 60 秒。
- 长音频转写使用异步任务并显示进度。
- 前端应允许用户离开页面后回来查看状态。

D054 已用响应后的进程内后台任务、数据库状态与轮询实现“离开页面继续、回来查看”，但不跨进程重启恢复，不可取消；超时/失败保留可读错误，失败后的手动重试尚未提供。

## 8. 隐私和安全

- 上传使用短期签名地址。
- 音频和原始转写默认私有。
- D054 的导入音频只保存在本机私有且 Git 忽略的 `AUDIO_STORAGE_DIR`，通过 API 回放；JSON 备份不包含音频本体，软删除隐藏、永久擦除后删除；旧题内反思音频仍仅在请求内存使用。D055 的审核草稿随音频行删除，JSON 导出不含音频及审核草稿；提示词和原始 Provider 响应不入库、不写日志。
- 模型调用前移除不必要的个人身份信息。
- 日志不记录全文和密钥。
- 用户删除场次时执行级联清理。
- 可选本地 ASR 和本地模型模式。

## 9. 首轮验收

### 9.1 文字导入

- 导入种子样本。
- 识别约 20 个题组。
- 生成 22 张问题卡。
- 至少关联 10 条追问。
- 至少识别 6 类主要缺口。
- 显示每次模型调用和成本。

### 9.2 录音增强

- 上传一段测试录音。
- 完成异步转写。
- 展示至少 3 条术语或低置信度修正建议。
- 用户确认后保留修改痕迹。
- 分析阶段只使用修正后的转写。

## 10. 下一步

1. 根据本文件实现 API mock。
2. 制作导入、转写校对和问题卡三个页面的低保真原型。
3. 编写数据表迁移和种子数据脚本。
4. 先完成文字导入纵向切片，再接录音和 ASR。
