# 数据模型 v0.1

- 版本：v0.1
- 日期：2026-11-17
- 数据库建议：PostgreSQL
- 主键建议：UUID
- 设计目标：问题卡优先、原文可追溯、追问链完整、支持长期复习和成本统计

## 1. 建模原则

- 原始转写与结构化问题分开保存。
- 一个问题组可以包含多个问题和追问。
- 回答与问题分开保存，支持重答和多次反思。
- AI 判断必须保留证据、置信度和用户确认状态。
- 成本记录按模型调用保存，便于计算单场费用。
- 敏感字段不进入公开示例数据。
- 删除用户数据时，原始文本、录音和分析结果一起处理。
- 时间列统一使用带时区的 UTC（D036）：ORM 显式使用 `DateTime(timezone=True)`，PostgreSQL 为 `timestamptz`；SQLite 不保存时区但保持读写兼容，旧 PostgreSQL naive 值由迁移按 UTC 解释。

## 2. 核心实体关系

```mermaid
erDiagram
    USER ||--o{ DEFENSE_SESSION : owns
    PROJECT_PROFILE ||--o{ DEFENSE_SESSION : describes
    DEFENSE_SESSION ||--o{ TRANSCRIPT_TURN : contains
    DEFENSE_SESSION ||--o{ MEDIA_ASSET : stores
    DEFENSE_SESSION ||--o{ PROCESSING_JOB : processes
    MEDIA_ASSET ||--o{ PROCESSING_JOB : transcribes
    TRANSCRIPT_TURN ||--o{ TRANSCRIPT_CORRECTION : corrected_by
    DEFENSE_SESSION ||--o{ QUESTION_GROUP : produces
    QUESTION_GROUP ||--o{ QUESTION : groups
    QUESTION ||--o{ ANSWER : has
    QUESTION ||--o{ QUESTION_INTENT : classified_as
    INTENT_LABEL ||--o{ QUESTION_INTENT : used_by
    QUESTION ||--o{ GAP : has
    QUESTION ||--o{ REFLECTION : reflected_by
    QUESTION ||--o{ RETRY_ANSWER : retried_by
    QUESTION ||--o{ REVIEW_TASK : reviewed_by
    QUESTION ||--o{ REVIEW_EVENT : logs
    DEFENSE_SESSION ||--o{ MODEL_USAGE : consumes
    PROJECT_PROFILE ||--o{ EVIDENCE_ITEM : contains
```

## 3. 实体定义

### 3.1 User

首版可以使用本地单用户模式，但保留用户实体便于后续账户和导出。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| display_name | varchar(100) | 显示名称，可空 |
| email | varchar(255) | 登录邮箱，可空 |
| locale | varchar(20) | 默认 zh-CN |
| created_at | timestamptz | 创建时间 |
| updated_at | timestamptz | 更新时间 |

### 3.2 ProjectProfile

记录用户要讲解的软件项目，用于后续证据匹配和问题生成。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| user_id | UUID | 所属用户 |
| name | varchar(200) | 项目名称 |
| summary | text | 一句话介绍 |
| target_users | text | 目标用户 |
| problem_statement | text | 解决的问题 |
| tech_stack | jsonb | 技术栈和版本 |
| user_role | text | 用户个人负责范围 |
| team_size | integer | 团队规模 |
| project_stage | varchar(50) | 课程、比赛、毕业设计、上线项目等 |
| created_at | timestamptz | 创建时间 |
| updated_at | timestamptz | 更新时间 |

### 3.3 DefenseSession

一次答辩、面试或模拟问答的复盘场次。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| user_id | UUID | 所属用户 |
| project_profile_id | UUID | 关联项目，可空 |
| title | varchar(200) | 场次标题 |
| session_type | varchar(50) | defense、interview、mock、presentation |
| occurred_at | timestamptz | 实际发生时间 |
| duration_seconds | integer | 时长 |
| source_type | varchar(30) | text、audio、video |
| source_reference | text | 私有文件引用或空 |
| status | varchar(30) | draft、processing、ready、failed |
| raw_text | text | 原始文本，可加密或私有存储 |
| processing_error | text | 失败信息 |
| created_at | timestamptz | 创建时间 |
| updated_at | timestamptz | 更新时间 |
| deleted_at | timestamptz | 整场软删除时间，可空（D022） |
| budget_limit | numeric(12,6) | 单场估算调用费用上限，可空（D027） |

索引：

- `(user_id, occurred_at desc)`
- `(status)`

`deleted_at` 只标记整场软删除，不批量改写问题组、问题、回答、重答或复习任务；默认场次列表和所有子资源接口把已删除场次视为不存在，`include_deleted=true` 的列表用于恢复入口。恢复场次只清除自身的 `deleted_at`，此前单独软删除的问题组/问题不会自动复活（D022）。D040 起，已软删除场次可在请求体标题与原场次完全一致后调用 `POST /api/v1/sessions/{session_id}/purge` 永久擦除整场及其子数据；活动场次返回 409，标题不一致返回 400，未知场次 404，缺字段/空白/超 200 字符 422。该操作不新增表或迁移，且不可恢复。

`budget_limit` 是 D027 增加的单场估算费用上限，可空；只与 `ModelUsage.estimated_cost` 的合计比较，严格大于才标记超额。软删除场次不清空该值，恢复后保留；不随子项删除改变，也不构成调用前硬性预算控制。

### 3.4 TranscriptTurn

保留原始发言顺序、角色和文本位置，确保所有分析可追溯。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| session_id | UUID, 可空 | 所属场次；尚未创建场次的导入失败为 NULL |
| sequence_no | integer | 发言顺序 |
| speaker_role | varchar(50) | user、reviewer、professor、expert、unknown |
| speaker_label | varchar(100) | 页面显示的角色名称 |
| text | text | 原始发言 |
| start_ms | integer | 音频开始时间，可空 |
| end_ms | integer | 音频结束时间，可空 |
| turn_type | varchar(30) | question、answer、statement、noise、unknown |
| created_at | timestamptz | 创建时间 |

约束：

- 同一场次的 `sequence_no` 唯一。
- 原始文本不应被 AI 直接覆盖，修正通过独立字段或版本记录完成。

### 3.5 QuestionGroup

表示一个主问题及其追问链。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| session_id | UUID | 所属场次，可空（尚未创建场次的调用失败） |
| group_no | integer | 问题编号 |
| title | varchar(300) | 问题摘要 |
| primary_question_id | UUID | 主问题 |
| chain_summary | text | 追问链摘要 |
| severity | smallint | 1 到 5，表示复盘优先级 |
| status | varchar(30) | open、reviewed、mastered |
| is_user_edited | boolean | 问题组标题是否经过人工修改（当前实现采用组级标记） |
| created_at | timestamptz | 创建时间 |
| updated_at | timestamptz | 更新时间 |
| deleted_at | timestamptz | 问题组软删除时间，可空；非空时默认列表不返回该组，可恢复（D017） |

`deleted_at` 只标记整组隐藏，不删除问题、回答或原始转写，也不改变人工编辑标记。删除和恢复都更新 `updated_at`；重复调用不再次更新时间。该列不是操作者审计或版本历史。

### 3.6 Question

保存单个问题和它在追问链中的位置。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| group_id | UUID | 所属问题组 |
| source_turn_id | UUID | 原始发言 |
| parent_question_id | UUID | 同组上一级问题（自引用外键，父题物理删除时 `SET NULL`），可空；线性追问链由迁移 `c9f4b7a2d6e1` 回填 |
| depth | integer | 主问题为 0，追问依次增加 |
| question_text | text | 结构化问题文本 |
| asker_role | varchar(50) | 提问者角色 |
| question_type | varchar(50) | main、follow_up、clarification |
| intent_codes | json | 考察方向代码数组，当前允许 7 个代码；D038 起可在问题卡编辑 |
| severity | smallint | 问题严重度 1–5；D038 起可在问题卡编辑 |
| is_user_edited | boolean | 问题文本、问题类型、考察方向或严重度是否经过人工修改 |
| extraction_confidence | numeric(4,3) | 提取置信度 |
| created_at | timestamptz | 创建时间 |
| updated_at | timestamptz | 更新时间 |
| deleted_at | timestamptz | 单题软删除时间，可空；非空时默认场次详情不返回该题，可恢复（D018） |

`deleted_at` 只隐藏单题，不删除问题、回答或原始转写，也不改人工编辑标记。删除必须从没有活动追问的叶子开始；仍有活动子题时返回 409。恢复要求有父题的节点先有活动父题；删除或恢复一个节点都只更新该题和问题组的 `updated_at`，重复操作不再次更新时间。允许一个问题组的活动题列表为空，不自动软删该组。该列不是操作者审计或版本历史。

D038 起，`intent_codes` 与 `severity` 可通过现有问题组 PATCH 人工纠错：方向数组必须非空、去重且来自 7 个允许代码，严重度为 1–5 整数；仅真实变化写库并置题目的 `is_user_edited`。D042 起，同一 PATCH 还可把 `question_type` 设为 `main`、`follow_up` 或 `clarification`，未知值或空白值返回 422，仅真实变化时置 `is_user_edited` 并更新时间。父子层级、`depth`、问题序号和原始转写仍不随该接口改写。

索引：

- `(group_id, depth)`
- `(source_turn_id)`
- `(parent_question_id)`（自引用追问链索引，迁移 `c9f4b7a2d6e1` 新增）

### 3.7 Answer

保存用户当时的回答。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| question_id | UUID | 所属问题 |
| source_turn_id | UUID | 原始回答，可空 |
| answer_text | text | 回答原文 |
| summary | text | 回答摘要 |
| evidence_type | varchar(30) | measured、estimated、external、opinion、unknown |
| has_conclusion | boolean | 是否先给结论 |
| has_data | boolean | 是否有数据 |
| has_boundary | boolean | 是否说明边界 |
| has_ownership | boolean | 是否说明个人贡献 |
| is_user_edited | boolean | 回答文本是否经过人工修改 |
| created_at | timestamptz | 创建时间 |
| updated_at | timestamptz | 更新时间 |

### 3.8 IntentLabel

可配置的意图分类字典。

| 字段 | 类型 | 说明 |
|---|---|---|
| code | varchar(50) | 主键，例如 evidence、ownership |
| name_zh | varchar(100) | 中文名称 |
| description | text | 定义 |
| is_active | boolean | 是否启用 |

### 3.9 QuestionIntent

问题与意图的多对多关系。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| question_id | UUID | 问题 |
| intent_code | varchar(50) | 意图 |
| confidence | numeric(4,3) | 置信度 |
| evidence | jsonb | 原文片段、时间点或理由 |
| is_user_confirmed | boolean | 用户是否确认 |
| created_at | timestamptz | 创建时间 |

### 3.10 Gap

保存回答缺口。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| question_id | UUID | 所属问题 |
| answer_id | UUID | 对应回答，可空 |
| gap_type | varchar(50) | no_conclusion、no_evidence、no_boundary 等 |
| severity | smallint | 1 到 5 |
| explanation | text | 缺口说明 |
| evidence | jsonb | 支持该判断的原文依据 |
| suggested_action | text | 下一次补充什么 |
| confidence | numeric(4,3) | 置信度 |
| is_user_confirmed | boolean | 用户是否确认 |
| created_at | timestamptz | 创建时间 |

### 3.11 Reflection

用户事后的语音反思。D030 已实现为每道活动问题至多一条可编辑文字反思；音频仅在转写请求的内存中使用，不保存。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| question_id | UUID | 所属问题 |
| audio_reference | text（可空） | D030 起恒为 `null`；本轮不保存录音，只在请求内存中转写 |
| transcript | text | 反思转写 |
| self_rating | smallint | 1 到 5，自评掌握程度 |
| key_reason | text | 当时卡住的原因 |
| next_action | text | 下一次准备动作 |
| created_at | timestamptz | 创建时间 |
| updated_at | timestamptz | 更新时间 |

实现说明（2026-12-23，D030）：`reflections.question_id` 是唯一外键（删除问题级联删除反思），表中只保存 `transcript`、可空 1–5 `self_rating`、`key_reason`、`next_action` 和审计时间；没有音频列、文件路径或 Base64。迁移 `b97021ef319e` 从 `1d6e97460f73` 建表；问题、问题组或场次软删除时反思一并不可见，恢复后保留。D033 已支持浏览器麦克风录音/暂停/重录和本地文件上传，两者复用同一转写接口，仍不保存音频。

### 3.12 RetryAnswer

用户重新回答同一问题。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| question_id | UUID | 所属问题 |
| attempt_no | integer | 第几次重答 |
| audio_reference | text | 私有录音引用，可空；当前仅预留，不写入 |
| answer_text | text | 重答内容，必填；去除首尾空白后 1–50000 字符 |
| summary | text | 重答摘要，可空；最长 500 字符 |
| comparison | jsonb | 可空的用户自评对比；结论、证据、边界三个维度均有值后才视为已填写 |
| created_at | timestamptz | 创建时间 |
| updated_at | timestamptz | 更新时间 |

约束：

- `question_id` 外键级联到问题并建索引；同一问题的 `attempt_no` 唯一。服务端按现有最大序号加一分配，并发冲突返回 409，原 `Answer` 不改写。
- `comparison` 由用户显式提交，不自动生成。每个维度含 `assessment`（`better`、`same`、`worse`）、可空 `note`（最长 500 字符）和 `helpful`；`helpful=true` 时必须写明具体变化。空对比不伪装成已完成分析。
- 问题或所属组软删除时不返回重答，恢复后重答仍按序号可见。当前没有重答删除、历史对比编辑、多次评估轨迹、语音重答或自动语义评分。

### 3.13 ReviewTask

复习和重答任务。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| question_id | UUID | 所属问题 |
| status | varchar(30) | pending、completed、skipped |
| due_at | timestamptz | 到期时间 |
| last_reviewed_at | timestamptz | 上次复习时间 |
| last_self_rating | integer | 上次“已掌握”自评，1 到 5，可空 |
| interval_days | integer | 当前复习间隔 |
| created_at | timestamptz | 创建时间 |
| updated_at | timestamptz | 更新时间 |

约束：

- `question_id` 唯一并以外键级联到问题，每个问题最多一条复习任务；`status` 默认 `pending`，`interval_days` 默认 1，`due_at`、`created_at`、`updated_at` 有默认值。
- 导入新问题时自动创建 `pending` 任务，迁移为既有问题回填；软删除的问题组或问题只从队列隐藏，不删除任务，恢复后原状态保留。
- `completed` 记录 `last_reviewed_at` 并把 `due_at` 设为一天后，可写 1–5 的 `last_self_rating`；`skipped` 同样记录上次复习时间并把 `due_at` 设为一天后，同时清空上次自评；`pending` 只把 `due_at` 设为当前时刻，不覆盖上次复习时间和自评。每次成功更新的只追加轨迹见 3.14 `ReviewEvent`；仍不做间隔递增调度。

### 3.14 ReviewEvent

只追加的复习动作历史，不替代 `ReviewTask` 的当前状态。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| question_id | UUID | 所属问题，外键随问题级联删除 |
| result | varchar(30) | pending、completed、skipped |
| self_rating | integer | 当次“已掌握”自评，1 到 5，仅 completed 非空 |
| due_at | timestamptz | 记录时本次任务的到期时间快照 |
| interval_days | integer | 记录时的复习间隔快照 |
| reviewed_at | timestamptz | 记录该次动作的 UTC 时间，带索引 |

- 每次成功的 `POST /api/v1/questions/{question_id}/review`（含自动补建首个任务）插入一条新事件，不覆盖旧事件；404/422 不写。
- `GET /api/v1/review/history?limit=20` 默认 20、范围 1–50，按 `reviewed_at` 倒序、`id` 倒序，返回复用 question/group/session 摘要的条目。
- 事件与问题/组/场次的可见性保持一致：父级软删除时隐藏，恢复后仍可见；没有历史回填，不包含重答事件。D037 起单场/全库 JSON 导出也包含反思与这些复习事件（`export_version=2`），同问题事件按 `reviewed_at`、`id` 升序。
- D043 的跨场次复习重点不新增表或字段：服务层基于活跃问题、复习任务和活跃题的意图标签只读聚合，`pending`、`skipped` 计未掌握，`completed` 计已掌握；不是新的持久化复习状态，也不参与自适应调度。

### 3.15 EvidenceItem

用户项目中的证据材料，用于回答和重答。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| project_profile_id | UUID | 所属项目 |
| evidence_type | varchar(50) | metric、test、diagram、code、screenshot、document |
| title | varchar(200) | 证据标题 |
| content | text | 摘要或引用 |
| reference | text | 文件、链接或代码位置 |
| verified | boolean | 用户是否确认有效 |
| created_at | timestamptz | 创建时间 |
| updated_at | timestamptz | 更新时间 |

### 3.16 ModelUsage

记录模型调用和成本。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| session_id | UUID | 所属场次 |
| task_type | varchar(50) | extraction、intent、gap、summary、reflection |
| provider | varchar(50) | 模型服务商 |
| model_name | varchar(100) | 模型名称 |
| input_tokens | integer | 输入 token |
| output_tokens | integer | 输出 token |
| estimated_cost | numeric(12,6) | 估算费用 |
| latency_ms | integer | 延迟 |
| status | varchar(30) | success、failed |
| error_message | text | 失败信息，可空 |
| created_at | timestamptz | 创建时间 |

索引：

- `(session_id, created_at)`
- `(task_type, status)`

实现说明（2026-12-23，D023；D029、D032、D040 更新）：`session_id` 外键默认随场次删除级联；可空的 `session_id` 让尚未创建场次的导入失败也能留痕。D040 的整场永久擦除不物理删除同场 `ModelUsage`，而是将 `session_id` 置空、`error_message` 清空，使 D031 全库预算与 D039 跨场次总览仍保留已发生费用；其他场次与无场次失败记录不变。SQLite 当前实现使用 `numeric(12,6)` 保存费用，默认 `0`，状态为 `success` 或 `failed`，失败信息可空。每次成功导入只写一条提取记录：默认 `provider="mock"`、`model_name="mock-rule-v1"` 使用启发式 token；当 `LLM_PROVIDER=bailian` 时，D029 的真实 provider 按百炼返回的实际 prompt/completion tokens 和本地配置单价（本轮 2 / 8 元每百万）计算 `estimated_cost`，并记录 provider、模型和延迟。模型输出非法、超时或 HTTP 失败返回 502，不写半成品场次；D032 起，已经进入 Provider 调用后的提取/ASR 失败写一条 `status="failed"` 的 `ModelUsage`（0 tokens、0 估算费用、可读错误、耗时；导入失败 `session_id=NULL`，ASR 失败关联当前场次）。未发起调用的缺失密钥、音频校验失败和预算 429 不记录。迁移 `d59b07b94084` 将 `session_id` 放宽为可空。不保存输入正文、提示词、模型原始输出或密钥。D027 的预算字段在 `DefenseSession.budget_limit`，它只是已记录调用估算费用合计的观测阈值，不是供应商账单，也不是调用前硬拦截。

D039 不新增字段或迁移：跨场次模型调用总览直接从 `ModelUsage` 读取全部行，包含已软删除场次的记录与 `session_id` 为空的失败，并按 `task_type` 汇总调用数、成功/失败数、tokens、估算费用和耗时；场次数只计非空 `session_id`。估算费用不是供应商账单，不包含尚未确认的 ASR 单价。

### 3.17 MediaAsset

保存音频、视频或反思录音的元数据，实际文件放在私有对象存储。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| session_id | UUID | 所属场次，可空 |
| question_id | UUID | 关联问题，可空 |
| media_type | varchar(30) | session_audio、reflection_audio、video |
| storage_key | text | 私有对象存储位置 |
| mime_type | varchar(100) | 文件类型 |
| duration_ms | integer | 时长 |
| file_size | bigint | 文件大小 |
| checksum | varchar(128) | 文件哈希，用于幂等 |
| status | varchar(30) | uploaded、processing、ready、failed、deleted |
| created_at | timestamptz | 创建时间 |
| deleted_at | timestamptz | 删除时间，可空 |

### 3.18 ProcessingJob

保存转写、问题提取、问题分析和导出等异步任务状态。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| session_id | UUID | 所属场次，可空 |
| job_type | varchar(50) | transcription、question_extraction、question_analysis、summary、export |
| target_type | varchar(50) | media_asset、session、question 等 |
| target_id | UUID | 目标实体 |
| provider | varchar(50) | ASR 或模型服务商，可空 |
| input_version | integer | 输入数据版本 |
| idempotency_key | varchar(200) | 幂等键 |
| status | varchar(30) | queued、running、succeeded、failed |
| progress | numeric(5,4) | 进度 0 到 1 |
| attempt_count | integer | 已尝试次数 |
| result_payload | jsonb | 结果引用和阶段摘要 |
| error_code | varchar(100) | 错误码，可空 |
| error_message | text | 错误信息，可空 |
| started_at | timestamptz | 开始时间 |
| finished_at | timestamptz | 完成时间 |
| created_at | timestamptz | 创建时间 |

唯一约束：

- `idempotency_key` 唯一。

### 3.19 TranscriptCorrection

保存 AI 或用户对原始转写的修正建议和确认结果。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| turn_id | UUID | 原始发言 |
| source | varchar(30) | asr、ai、user |
| original_text | text | 原始片段 |
| suggested_text | text | 建议文本 |
| reason | text | 修正原因 |
| confidence | numeric(4,3) | 建议置信度 |
| semantic_change | boolean | 是否可能改变语义 |
| status | varchar(30) | pending、accepted、rejected、edited |
| accepted_by_user | boolean | 用户是否确认 |
| created_at | timestamptz | 创建时间 |
| updated_at | timestamptz | 更新时间 |

### 3.20 跨场次高频主题响应（无独立表，D026）

跨场次高频主题不是持久化实体，也不新增数据表。当前直接读取 `Question.intent_codes`，只统计场次、问题组和问题均未软删除的数据；每个问题对同一意图代码至多计一次。该字段当前是问题卡上的标签列表，D038 起可由用户在编辑态纠错；`IntentLabel` / `QuestionIntent` 仍是更完整的标签规范化设计，不在本切片范围内。

| 响应字段 | 类型 | 说明 |
|---|---|---|
| code | varchar | 意图代码；未知代码原样返回 |
| label | varchar | 已知代码的中文标签；未知代码回退为代码 |
| question_count | integer | 包含该代码的活动问题数 |
| session_count | integer | 包含该代码的不同活动场次数 |

接口默认要求 `session_count >= 2`，仅表示跨场次出现的标签频次，不包含掌握度、复习事件或时间趋势，也不等同于弱点诊断。

### 3.21 IdempotencyRecord（D052）

模型调用失败后的手动重试幂等记录，按操作作用域与调用方 key 唯一，不是会话任务队列。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| operation | varchar(50) | `session_import` 或 `reflection_transcription` |
| key | varchar(200) | 去空白后 1–200 字符且无空白；与 operation 组合唯一 |
| request_hash | varchar(64) | 规范化请求指纹；提取为入参 JSON 的哈希，转写为 question_id + 媒体类型 + 音频 SHA-256 |
| status | varchar(20) | pending、succeeded、failed |
| attempt_count | integer | 真实 Provider 尝试次数；失败后同 key 重试加一，默认 1 |
| result_session_id | UUID | 成功结果场次，可空；建立索引 |
| response_json | JSON | 成功响应快照，可空；转写结果可能包含反思文本 |
| error_message | text | 最近失败信息，可空 |
| created_at / updated_at | timestamptz | 创建与更新时间，带索引 |

只有同 operation、key 与 request_hash 的失败记录允许重试；同 key 不同请求或 pending 返回 409。成功重放不调用 Provider；无 key 的请求不写此表。该表不保存音频、密钥或原始上传文件。

### 3.22 SessionDiagnosis（D053）

活动场次最近一次用户主动触发的 AI 诊断，每场最多一条；不保存模型原始提示或完整响应，不自动随导入创建。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| session_id | UUID | 所属场次，唯一、带索引；外键 `defense_sessions.id`，删除场次时 CASCADE |
| summary | text | 本次复盘的整场摘要 |
| strengths / priority_gaps / next_actions | JSON | 字符串数组：做得好的方面、优先缺口、下一步行动 |
| question_findings | JSON | 逐题发现数组，每项含 `question_id`、`group_title`、`question_text`、`gap_kind`、`gap`、`next_step`；问题引用在服务端校对 |
| provider / model_name | varchar | 产生诊断的 Provider 与模型标识 |
| input_tokens / output_tokens | integer | 本次调用的输入/输出 token 用量 |
| estimated_cost | numeric(12,6) | 按本地单价估算的费用，不是供应商账单 |
| latency_ms | integer | 模型调用耗时（毫秒） |
| review_tasks_created | integer | 本次诊断因缺失任务而补建的复习任务数 |
| analyzed_at | timestamptz | 诊断成功时间 |

诊断成功时，整场摘要、逐题发现与缺失复习任务的补齐在同一事务提交；已有复习任务、自评、复习历史与人工改过的考察方向/严重度不覆盖，软删除题不参与。每次成功或失败的 Provider 调用仍写一条 `ModelUsage`（D053 的 `task_type=diagnosis`），预算前置上限与幂等记录使用既有 D031/D052 机制。

### 3.23 SessionAudio（D054）

一场复盘最多导入一段长音频及其中间转写状态。音频本体不写入数据库，保存在本机 Git 忽略的 `AUDIO_STORAGE_DIR`（默认 `backend/runtime/audio`）；JSON 导出/备份不包含音频本体，也不包含本机路径。`session_id` 唯一、带索引，外键 `defense_sessions.id`，删除场次时 CASCADE；`stored_name` 是磁盘相对文件名并唯一，不是用户可访问的路径。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| session_id | UUID | 所属场次，唯一、带索引；CASCADE |
| original_filename | varchar(255) | 上传时文件名，仅用于展示 |
| stored_name | varchar(255) | 本机音频目录中的随机文件名，唯一 |
| media_type | varchar(100) | 上传媒体类型；转写时用 FFmpeg 转 16kHz 单声道 PCM WAV |
| byte_size / duration_ms | integer | 原上传字节数与音频时长（毫秒），供 100MB 上限和播放/进度使用 |
| status | varchar(30) | queued、transcribing、completed、failed；默认 queued |
| progress_percent / processed_ms | integer | 0–100 的转写进度与已处理音频时长（毫秒），默认 0 |
| transcript | text | 转写全文，默认空；同时写入场次 `raw_text` |
| segments | JSON | 段落数组 `{start_ms, end_ms, text}`；由分段转写文本按字符权重在段内估算边界，不是词级时间戳 |
| provider / model_name | varchar(50/100) | 最近一次转写的 Provider 与模型，可空 |
| error_message | text | 可读的失败信息，可空 |
| created_at / updated_at | timestamptz | 创建与更新时间 |
| started_at / completed_at | timestamptz | 开始与完成时间，可空 |

转写在响应用户请求后由进程内后台任务按 200 秒、最多 4 段顺序进行；每段可独立写 ASR `ModelUsage`。成功后继续保留原始音频供回放；软删除场次隐藏音频并使音频 GET 返回 404，恢复后可再访问；整场永久擦除删除音频行及对应磁盘文件。尚未实现持久任务队列、重启恢复或取消；D055 已增加用户主动的转写审核草稿与确认应用（见 3.24）。旧 D030/D033 的题内语音反思仍仅在请求内存中使用，不使用本表。

### 3.24 SessionAudio 的 AI 审核草稿（D055）

D055 通过迁移 `f8c2d4e6a1b3`（接 `e6a9c4b2d7f1`）在 `session_audios` 上增加 8 列，保存用户主动请求 AI 审核后的草稿；审核结果在用户确认前不写入问题卡。一次审核只保存最新草稿，没有多轮审核历史表。

| 字段 | 类型 | 说明 |
|---|---|---|
| review_is_reasonable | boolean | 审核结论，可空；false 时不得应用草稿 |
| review_issues | JSON | 问题清单，默认 `[]` |
| review_cleaned_transcript | text | 可编辑的清洗稿，可空；确认应用后才成为场次 `raw_text` |
| review_question_groups | JSON | 可编辑的问题组草稿数组，默认 `[]`；应用前不创建问题组、问题、回答或复习任务 |
| review_provider / review_model_name | varchar(50/100) | 最近一次审核的 Provider 与模型，可空 |
| reviewed_at | timestamptz | 审核完成时间，可空 |
| review_applied_at | timestamptz | 用户确认应用时间，可空；已设置后禁止再次审核或应用 |

审核调用受 D031 调用前硬上限保护，成功写 `ModelUsage(task_type="transcript_review")`，失败写 0 token/0 费用并计次。审核草稿只保存元数据与模型输出，不额外保存提示词或原始 Provider 响应，并随音频行/场次删除。确认应用会在同一事务内校验草稿、把清洗稿写入场次 `raw_text` 并重建 `turns`，生成问题组/问题、回答和每题初始复习任务，然后置场次 `ready`；已有问题卡不被覆盖，不自动触发 D053 诊断。

## 4. 首版必须建立的表

## 4. 首版必须建立的表

- `users`，本地模式可使用固定用户。
- `defense_sessions`
- `transcript_turns`
- `question_groups`
- `questions`
- `answers`
- `intent_labels`
- `question_intents`
- `gaps`
- `reflections`
- `retry_answers`
- `review_tasks`
- `model_usage`
- `idempotency_records`（D052）
- `session_diagnoses`（D053）
- `session_audios`（D054）
- `processing_jobs`

第二版增加录音和 ASR 后补：

- `media_assets`
- `transcript_corrections`

再后续补充：

- `project_profiles`
- `evidence_items`
- 相似问题聚类表。
- 跨场次弱点主题表。

D026 的跨场次高频主题是对现有意图标签的只读频次汇总，不建立这里的“跨场次弱点主题表”；后者仍需单独设计。

## 5. 状态机

### 5.1 场次状态

```text
draft
→ processing
→ ready
→ failed（可从 failed 重试到 processing）
```

### 5.2 问题状态

```text
open
→ reviewed
→ mastered
```

用户可以将 `mastered` 重新标记为 `open`。

### 5.3 复习任务状态

```text
pending
→ completed
或 skipped
```

每次成功提交状态（包括 `completed`、`skipped`、`pending`）都向 `review_events` 追加当次结果、自评快照、到期时间与间隔，供 `/review` 的“最近复习记录”追溯；当前任务的 `last_reviewed_at`、`last_self_rating` 仍只表示最后一次结果（D034）。

## 6. 数据保留与隐私

- `raw_text`、录音引用和项目材料默认属于私有数据。
- D040 的整场永久擦除删除原始文本、转写、问题卡、反思、复习任务/事件、重答与录音引用；关联 `ModelUsage` 不删除，只将 `session_id` 置空并清空错误文案，保留全库费用口径；不提供自动保留期或批量擦除，单场备份导入见 D041，全库备份导入为独立新副本见 D044。
- 导出时提供 Markdown 和 JSON。D024 的 Markdown 只包含当前活动问题卡，JSON 是单场完整备份，包含原始 `raw_text`、组织化转写、软删除组/题及 `deleted_at`、回答、复习任务、重答与自评、Mock 调用统计；JSON 顶层为 `export_version`、`exported_at`、`includes_deleted`、`session`、`transcript_turns`、`question_groups`、`model_usages`，不新增表和字段。D037 起单场和全库 `export_version` 均为 2：每道题新增 `reflection`（对象或 `null`）与按 `reviewed_at`/`id` 升序的 `review_events`，并保留软删除问题中的反思与历史。D028 的全库 JSON 顶层为 `export_version`、`exported_at`、`includes_deleted_sessions`、`session_count`、`sessions`；每个 `sessions` 项复用上述 `session`/`transcript_turns`/`question_groups`/`model_usages` 四字段，同样不新增表和字段。
- D041 的单场 JSON 备份导入（`POST /api/v1/sessions/import-backup`）只接受 `export_version=2` 的单场完整导出并创建独立新副本；全库 `sessions` 格式与 `export_version=1` 返回 422。新副本逐层生成新 UUID 并重映射所有父引用，保留原时间戳、人工修订标记、软删标记、预算和复习/重答/反思历史，`exported_at` 不入库；`ModelUsage` 也新建记录，使历史费用随副本进入 D031/D039 口径。导入模型开启 `extra="forbid"`，并校验同场归属、题组编号/转写序号/问题 ID 唯一性及问题父链无悬空或成环；无新表、字段或迁移。
- D044 的全库 JSON 备份导入（`POST /api/v1/export/import`）只接受 `export_version=2` 的完整全库导出，顶层为 `exported_at`（可省略）、`includes_deleted_sessions`、`session_count`、`sessions`；每个场次项复用 D041 的 `SessionBackupRecord`（`session`、`transcript_turns`、`question_groups`、`model_usages`），并逐项生成独立新副本。除 D041 的字段和引用校验外，还要求计数与数组长度一致、源场次 ID 唯一、`includes_deleted_sessions=false` 时不得含已删除场次；通过校验后先在内存构造全部新 UUID 与父引用再一次提交，任何失败回滚整批。保留原时间、预算、人工标记、场次/问题子层软删状态和全部历史，不覆盖、不合并或自动恢复，`exported_at` 不入库、`ModelUsage` 作为副本历史用量参与 D031/D039 口径；空清单有效，响应含导入数量、其中已删数量和新场次 ID 列表。无新表、字段或迁移。
- D042 复用既有 `Question.question_type` 字符串列，只允许 `main`、`follow_up`、`clarification`；人工纠错不改变父子关系或 `depth`，不新增表、字段或迁移。`is_user_edited` 也会因只修改问题类型而置真。
- D052 的 `idempotency_records` 保存请求指纹、状态、尝试次数和成功响应（反思转写结果可能包含转写文本），不保存音频本体、密钥或原始上传文件；成功提示中的幂等重放只用于同一调用方 key，不等于授权，也不阻止服务端 D031 的调用前硬上限检查。
- D054 的复盘音频本体保存在本机私有、Git 忽略的 `AUDIO_STORAGE_DIR`；JSON 导出/备份不包含音频本体或本机路径。场次软删除后音频不可访问（GET 404），恢复后可见；整场永久擦除删除音频行及磁盘文件。D055 的审核草稿保存在 `session_audios` 的审核列，随音频行删除；不保存多轮历史、额外提示词或原始 Provider 响应。旧 D030/D033 的题内反思音频仍仅在请求内存中使用、不落盘，不得扩大该许可。
- 公开演示数据必须人工替换为模拟项目。
- `ModelUsage` 不应保存完整输入文本，只保存统计和任务类型。
- AI 输出不得覆盖用户手工修改而不留痕迹。

## 7. 结构化输出协议

首版建议将 AI 输出限制为两个结构：

### 7.1 QuestionExtractionResult

```json
{
  "groups": [
    {
      "group_no": 1,
      "title": "模块化单体与微服务选型",
      "questions": [
        {
          "source_turn": 4,
          "question_text": "为什么选择模块化单体而不是微服务？",
          "depth": 0,
          "question_type": "main"
        },
        {
          "source_turn": 6,
          "question_text": "多设备统合为什么是决定性依据？",
          "depth": 1,
          "question_type": "follow_up"
        }
      ]
    }
  ]
}
```

### 7.2 QuestionAnalysisResult

```json
{
  "question_id": "uuid",
  "intents": [
    {
      "code": "decision_basis",
      "confidence": 0.91,
      "evidence": ["为什么选择模块化单体而不是微服务？"]
    }
  ],
  "gaps": [
    {
      "gap_type": "no_quantitative_tradeoff",
      "severity": 4,
      "explanation": "没有量化两种架构的成本差异",
      "evidence": ["需要更低的成本和更高的统合程度"],
      "suggested_action": "补充部署、运维、事务和扩展成本的对比"
    }
  ]
}
```

## 8. 下一步

数据模型确认后，下一步设计：

1. API 接口清单。
2. 低成本 AI 调用流程。
3. 页面原型。
4. 测试策略和评估脚本。
