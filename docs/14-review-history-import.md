# 智能评审系统历史记录导入（D047）

- 日期：2026-12-25
- 状态：离线转换器与隔离库导入已验证；不改数据库结构、现有 API 或前端
- 代码：[`backend/app/services/review_history_import.py`](../backend/app/services/review_history_import.py)
- 测试：[`backend/tests/test_review_history_import.py`](../backend/tests/test_review_history_import.py)
- 决策记录：[`docs/02-decision-log.md`](02-decision-log.md) D047

## 1. 范围与授权边界

依据用户说明，任课教师已授权其在“智能评审系统”中自行挑选已有账号的历史记录用于课程设计。本轮只通过正常登录读取教师授权范围内的账号；被回收的账号直接跳过，未绕过登录、验证码或权限。先只读 1 条 `completed` 记录确认字段，转换并在隔离库验证页面可查看后，再追加 3 条已完成样本。

导入路径是“外部详情 JSON → 离线转换器 → 现有单场备份导入接口（D041）→ 隔离 SQLite 新副本”。不新增表、迁移、API、依赖或前端入口，不调用真实 LLM/ASR。转换和导入都不联网，也不读取开发库。

账号、密码、Cookie、登录响应、原始详情、转换备份、隔离数据库、截图与临时日志只保存在 Git 忽略的 `backend/runtime/history-import-private/`。本文只记录字段名、聚合计数和验证结论，不含账号、会话短码、记录 ID 或任何原始文本。

## 2. 已确认的外部数据结构

4 条详情的 `data` 顶层一致，均为：

```text
data = { session, speeches, aiReviews, qaRecords }
```

接口外层还带 `success`；转换器接受 `{success: true, data: {...}}` 包装，也接受裸 `data`，但拒绝 `success != true` 或 `session.status != "completed"` 的记录。

### 2.1 `session`（36 个字段）

```text
answered_question_count, asr_quality_flags, audio_duration_seconds,
audio_storage_key, bonus_points, completion_source, comprehensive_feedback,
created_at, device_info, dimension_scores, duration_seconds, ended_at,
expert_dialogue, grade, id, learning_suggestions, note, overall_score,
penalty_points, ppt_issues, ppt_screens, presentation_type,
professor_dialogue, question_count, reviewer_id, reviewer_username, scores,
screen_frame_count, session_id, speech_issues, speech_segment_count,
started_at, status, student_id, student_username, updated_at
```

其中 `student_username`、`student_id`、`reviewer_username`、`reviewer_id` 等身份字段不进入转换结果；评分、等级、综合反馈、维度分、演讲表现、设备信息等也未映射到项目模型。

### 2.2 子数组

- `speeches[]`：`id, session_id, speaker, content, segment_order, started_at, ended_at, created_at, duration_ms, is_optimized, original_content`。
- `qaRecords[]`：`id, session_id, question_text, question_source, root_question_id, depth, question_order, question_at, answer_text, answered_at, created_at`。
- `aiReviews[]`：`id, session_id, review_type, source, content, related_speech_id, created_at`。本轮 4 条记录共观察到 23 条；没有对应的项目目标模型，**全部不导入**，只留在私有原始响应中。

`qaRecords` 在本轮是 `depth` 0/1 的树：`depth=0` 的根题 `root_question_id` 为空；`depth=1` 的追问通过 `root_question_id` 指向同一场的一条根题。根题和追问分别按 `question_order` 排序；实测同一个根题可以有多个追问。`question_source` 观察到 `professor` / `expert`，转换器允许的 `asker_role` 是 `professor / expert / reviewer`。

### 2.3 两个必须注意的结构差异

1. **场次 UUID 与会话短码不是同一个值。** `session.id` 是 UUID，作为转换输出的场次锚点；`speeches[].session_id`、`qaRecords[].session_id`、`aiReviews[].session_id` 用的是 `session.session_id` 短码。详情接口 `/api/review/history/{session.session_id}` 也要用短码；用 `session.id` 请求会得到 404。把两者混用会验证失败。
2. **列表计数不能直接当作导入计数。** 4 条样本的列表 `speech_segment_count` 分别是 45、47、49、33，但详情实际 `speeches` 数量是 108、111、145、74。转换器按详情数组的真实内容处理，不按列表计数截断。

此外，未回答问题在源记录中 `answer_text` 和 `answered_at` 同时为 `null`（也可能两条都为有值）；转换器要求二者状态一致，保留问题但**不伪造 Answer**。页面会在没有回答时显示“没有识别到对应回答”。

## 3. 转换与映射

CLI（在 `backend/` 下运行，输入输出只放 Git 忽略目录）：

```powershell
.\.venv\Scripts\python.exe -m app.services.review_history_import `
  runtime\history-import-private\<detail>.json `
  runtime\history-import-private\<backup>.json
```

可选 `--title`、`--session-type`（`defense / interview / mock / presentation`，默认 `presentation`）；输入输出相同路径、非法 JSON、结构校验失败均非零退出且不写输出。成功只打印内容无关的计数摘要。

| 外部详情 | 备份字段（`SessionBackupImport`，`export_version=2`） | 规则 |
| --- | --- | --- |
| `session.id` | `session.id` | 转换期锚点；导入时 D041 会为副本重新生成全部 UUID |
| `session.started_at`、`session.created_at`、`session.updated_at` | 默认标题、`session.created_at`、`session.updated_at` | 默认标题只含原始开始时间；`status` 由 `completed` 变为 `ready`；预算为空 |
| `speeches[]` | `transcript_turns[]` + `raw_text` | 按 `segment_order` 排序；`student → user/用户`，`ai → reviewer/AI 评审`；`raw_text` 由按序转写块重建，保留原始内容 |
| `qaRecords[]` | `question_groups[]` / `questions[]` / 可选 `answer` | 根题分组并按根题 `question_order` 排 `group_no`；追问通过 `parent_question_id` 挂根题；题 ID 沿用源 qa ID，答案 ID 由题 ID 确定性派生；未回答没有 Answer |
| `question_source` | `asker_role` 与 `question_type` | `depth=0 → main`，`depth=1 → follow_up`；`asker_role` 缓存源来源；`source_turn_no` 由唯一文本匹配得到，匹配不到用 0 兜底 |
| `answer_text` / `answered_at` | `answer.answer_text` / `answer.updated_at` / `metadata_json` | 未回答不生成 Answer；答案的 `metadata_json` 保留来源追溯字段（源记录、源会话短码、源题 ID/顺序/深度/根、提问来源、时间、匹配的转写 ID 与匹配状态） |
| `aiReviews[]` 及源评分等 | — | 不进入备份，不用于项目评分或复习；只留在私有原始响应 |

对等字段：`intent_codes=[]`、`severity=3`、`is_user_edited=false`、`group.status=open`；未安排复习，`review_task`、反思、重答、复习事件为空，`model_usages=[]`。`turn_type` 是确定性提示：`reviewer` 发言含问号时为 `question`，`user` 发言为 `answer`，其余为 `statement`，不是语义分类。转换器按 `(role, 去首尾空白后的文本)` 做唯一匹配；缺失记为 unmatched，歧义不猜。

转换器只接受 `completed`；拒绝非 0/1 深度、坏根引用、重复 ID/序号、错误短码、空问题文本、缺少时间等不符合项目 schema 的值。生成前用现有 `SessionBackupImport` 严格校验（未知字段一律拒绝）；校验错误不携带源正文。导入沿用 D041 的独立新副本语义（全部 UUID 重映射、源/副本不相交）。这**不是** D044 所说的“导入历史”（备份导入批次记录），也不是覆盖/合并式还原。

## 4. 隔离库验证结果

首条验证在一个隔离 SQLite 库（`backend/runtime/history-import-private/isolated-history-import.db`）和独立后端 `127.0.0.1:8010` 上完成，`LLM_PROVIDER=mock`；开发库未写入。随后在同一隔离库追加 3 条：均 `POST /api/v1/sessions/import-backup` 返回 201，生成新副本 ID，`GET /api/v1/sessions/{id}` 可见，SQLite 与 API 的计数一致。**首条**用隔离前端查看过场次详情页（标题、14 组/28 题/14 追问/状态 ready、题目与回答可见）；追加样本只做隔离 HTTP 和数据库校验，没有新增前端改动或再次操作浏览器。

| 脱敏样本 | 转写 turns | 问题组 | 问题 | 追问 | 已回答 | 未回答 | 未匹配提问/回答转写 | `aiReviews`（未导入） |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A（首条） | 108 | 14 | 28 | 14 | 28 | 0 | 0 / 0 | 6 |
| B | 111 | 19 | 28 | 9 | 27 | 1 | 0 / 0 | 7 |
| C | 145 | 22 | 43 | 21 | 41 | 2 | 0 / 0 | 7 |
| D | 74 | 15 | 24 | 9 | 14 | 10 | 0 / 0 | 3 |
| **合计** | **438** | **70** | **123** | — | **110** | **13** | **0 / 0** | **23** |

隔离库最终有 4 场（均为 `presentation / ready`）、438 条转写、70 组、123 题、110 条回答；`model_usages`、`review_tasks`、`reflections`、`retry_answers`、`review_events` 均为 0。源 `session.id` 与导入副本 ID 不相交。

验证命令：

```powershell
cd backend
.\.venv\Scripts\python.exe -m ruff check app tests alembic
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider
```

结果：`ruff` 通过；后端全量 **128 passed, 2 warnings in 38.36s**（文档同步后复跑 **128 passed, 2 warnings in 31.99s**）（新增转换器测试 17 项；警告为既有 Starlette 弃用提示）。`backend/runtime/dev.db` 验证前后 SHA256 均为 `D7846983…A7176BE8`（557,056 字节，mtime 2026-12-23 21:59:09 +08:00），未改内容；本轮无真实 LLM/ASR 调用、无付费调用、未 push。

## 5. 边界与未覆盖

- 外部详情里的项目打分、等级、维度分、综合反馈、演讲表现、设备信息、PPT 信息、音视频存储键等不映射；项目导入的严重度（3）和意图（空）是默认值，不是外部评分，不应展示成真实评估结果。
- 三条追加样本只验证了转换、隔离库导入和详情 API；没有做页面截图、浏览器点击或前端 E2E。首条的页面查看也只证明详情能渲染，不代表完整交互。
- 转换器与导入链路不包含自动登录、验证码处理、自动抓取或定时同步；本轮追加样本由人工选定账号后用正常登录接口读取。后续如需新增账号读取，仍应先确认教师授权范围与隐私边界。原始响应和 Cookie 不进入仓库、文档、日志或测试夹具。
- 真实账号的原始数据只在本地私有目录；若以后导出导入副本，导出 JSON 内含原始文本和来源追踪元数据，不能提交或公开发布。
