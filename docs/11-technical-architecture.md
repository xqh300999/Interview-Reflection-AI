# 技术架构 v0.1

- 版本：v0.1
- 日期：2026-11-18
- 目标：支撑两周内完成“文字导入到问题卡生成”的最小闭环
- 部署形态：本地优先、单人维护、可 Docker 运行

## 1. 架构结论

首版采用模块化单体，不采用微服务。

```text
Browser
  |
Next.js Web
  |
FastAPI API
  |
PostgreSQL + pgvector
  |
Processing Worker
  |
LLM / ASR Provider
```

原因：

- 单人开发，微服务会增加部署、网络、监控和调试成本。
- 当前业务边界还在验证，过早拆分容易拆错。
- 问题卡和追问链需要强一致的本地事务。
- 用模块边界而不是网络进程边界隔离业务。

## 2. 组件职责

| 组件 | 职责 |
|---|---|
| Next.js Web | 导入、场次、问题卡、反思、重答和复习界面 |
| FastAPI API | 业务接口、权限、数据校验、任务创建 |
| PostgreSQL | 结构化数据、向量和任务状态 |
| Processing Worker | 轮询任务，执行转写、问题提取和分析 |
| LLM Provider | 结构化问题提取、意图和缺口分析 |
| ASR Provider | 录音转写，后续版本启用 |
| Storage Adapter | 本地私有文件存储，后续可切换 S3 或 MinIO |

## 3. 技术栈

### 3.1 前端

- Next.js App Router。
- TypeScript。
- Tailwind CSS。
- TanStack Query。
- React Hook Form 或等价表单方案。
- lucide-react 图标。
- 可选 shadcn/ui 作为基础组件。

### 3.2 后端

- Python 3.12+。
- FastAPI。
- Pydantic v2。
- SQLAlchemy 2。
- Alembic。
- PostgreSQL 16。
- pgvector。
- pytest。

### 3.3 任务和存储

- PostgreSQL 任务表。
- 独立 Python worker 进程。
- 本地私有文件目录。
- Docker Compose 运行 PostgreSQL、API、worker 和 Web。

### 3.4 外部能力

- LLM 通过提供方接口抽象调用。
- ASR 通过独立接口抽象调用。
- 开发环境提供 `MockLLMProvider` 和 `MockASRProvider`。
- 不允许业务代码直接依赖某一家模型 SDK。

## 4. 目录结构

```text
软件工程-ai面试/
├─ AGENTS.md
├─ README.md
├─ docs/
├─ assets/
│  └─ references/
│     └─ private/
├─ frontend/
│  ├─ src/
│  │  ├─ app/
│  │  ├─ components/
│  │  ├─ features/
│  │  ├─ lib/
│  │  └─ styles/
│  ├─ tests/
│  └─ package.json
├─ backend/
│  ├─ app/
│  │  ├─ api/
│  │  ├─ core/
│  │  ├─ db/
│  │  ├─ models/
│  │  ├─ schemas/
│  │  ├─ services/
│  │  ├─ providers/
│  │  └─ workers/
│  ├─ alembic/
│  ├─ tests/
│  └─ pyproject.toml
├─ infra/
│  ├─ docker-compose.yml
│  └─ env/
├─ scripts/
├─ storage/
└─ tests/
   └─ e2e/
```

说明：

- `frontend/` 和 `backend/` 分开，避免前端构建工具和后端依赖互相污染。
- 不使用复杂 monorepo 工具，减少单人维护成本。
- `storage/` 只保存运行时私有文件，加入 `.gitignore`。
- `infra/env/` 只放示例配置，不放真实密钥。

## 5. 后端模块

| 模块 | 职责 |
|---|---|
| `api` | 路由、请求校验、响应格式 |
| `core` | 配置、日志、错误、请求 ID、安全 |
| `db` | 连接、迁移、事务 |
| `models` | SQLAlchemy 实体 |
| `schemas` | Pydantic 请求和响应结构 |
| `services` | 场次、转写、问题、反思、复习业务 |
| `providers` | LLM、ASR、Storage 接口和实现 |
| `workers` | 任务轮询、执行、重试和清理 |

模块之间通过服务接口调用，不直接跨模块修改数据。

## 6. 任务系统

首版不引入 Redis 和 Celery，使用 PostgreSQL 任务表加独立 worker。

`processing_jobs` 任务类型：

- `transcription`
- `question_extraction`
- `question_analysis`
- `session_summary`
- `reflection_processing`
- `retry_comparison`

worker 流程：

1. 领取 `queued` 任务。
2. 将状态改为 `running`。
3. 写入开始时间和尝试次数。
4. 执行对应服务。
5. 成功写入结果并改为 `succeeded`。
6. 失败记录错误，按策略重试或标记 `failed`。
7. 超过尝试次数后停止。

领取任务时使用 PostgreSQL 行锁或 `FOR UPDATE SKIP LOCKED`，避免多人或多进程重复执行。

## 7. 文字导入流程

```text
POST /import-text
→ 创建 transcript_turns
→ 创建 question_extraction 任务
→ worker 调用 LLM 提取问题组
→ 创建 question_groups 和 questions
→ 创建 question_analysis 任务
→ worker 批量分析意图和缺口
→ 创建 gaps 和 question_intents
→ 创建 session_summary 任务
→ 生成总结和复习任务
→ 更新 session 为 ready
```

## 8. 录音流程

```text
上传音频
→ 保存私有文件和 MediaAsset
→ 创建 transcription 任务
→ ASR 生成草稿转写
→ 生成 TranscriptCorrection 建议
→ 用户确认修正
→ 重新计算 transcript_version
→ 进入文字分析流程
```

录音分析不直接跳过转写校对，避免把 ASR 错误带入问题分类和缺口分析。

## 9. LLM Provider 抽象

统一接口建议：

```python
class LLMProvider(Protocol):
    async def generate_structured(
        self,
        *,
        task: str,
        system_prompt: str,
        input_payload: dict,
        output_schema: type,
        model: str | None = None,
    ) -> dict:
        ...
```

实现：

- `OpenAICompatibleProvider`
- `LocalModelProvider`
- `MockLLMProvider`

要求：

- 所有输出必须经过 Pydantic 或 JSON Schema 校验。
- 失败时不允许直接把原始模型输出写入数据库。
- 每次调用记录 `ModelUsage`。
- 跨场次调用与估算费用总览只读聚合 `ModelUsage`（含失败和已软删除场次），不另建汇总表；预算余额与调用前硬上限同口径。
- 提示词文件带版本号。
- D055 新增 `TranscriptReviewer` Protocol 与 `build_transcript_reviewer` 工厂，输入为待审核转写文本，输出结构化审核结果（合理性与问题、可编辑清洗稿、问题组草稿）；与文字提取一样必须整包校验，失败不落半成品。审核成功/失败都写 `ModelUsage(task_type="transcript_review")` 并受 D031 调用前硬上限约束；Mock 默认实现只用于可重复验收，不能替代真实模型质量评估。审核与确认应用拆成两次用户动作，应用事务才写问题卡。

## 10. Storage 抽象

```python
class StorageProvider(Protocol):
    async def put_private(self, key: str, data: bytes) -> str: ...
    async def get_private(self, key: str) -> bytes: ...
    async def delete(self, key: str) -> None: ...
```

实现：

- `LocalStorageProvider`：首版使用。
- `S3StorageProvider`：后续扩展。
- 所有 `storage_key` 不直接暴露给前端。

## 11. 前端架构

- 页面使用服务端渲染或客户端查询均可，首版优先简单实现。
- API 请求统一封装在 `src/lib/api`。
- 功能模块放在 `src/features`，包括 sessions、questions、reflection、review。
- 不在组件中直接拼接系统提示词。
- 所有 AI 结果都显示置信度、依据和用户确认状态。
- 处理中的任务通过轮询任务接口更新状态。

## 12. 配置和安全

环境变量至少包括：

```text
DATABASE_URL
APP_ENV
APP_SECRET
STORAGE_ROOT
LLM_PROVIDER
LLM_API_KEY
LLM_MODEL
ASR_PROVIDER
ASR_API_KEY
MAX_MODEL_CALLS_PER_SESSION
MAX_MODEL_COST_PER_SESSION
```

要求：

- `.env` 不进入 Git。
- 日志不记录密钥、完整转写和录音地址。
- API 错误不返回内部堆栈。
- 私有文件目录不在 Web 静态目录下。
- 删除场次时清理关联文件和数据库记录。

## 13. 测试策略

### 13.1 单元测试

- 转写角色规范化。
- 问题组提取结果校验。
- 缺口分类映射。
- 幂等键生成。
- 成本计算。
- 文件删除。

### 13.2 集成测试

- 导入种子文字样本。
- 使用 MockLLM 生成 20 个题组和 22 张卡。
- 重复请求不产生重复问题卡。
- 任务失败后可重试。
- 私有文件不出现在 Git 和静态资源中。

### 13.3 端到端测试

- 新建场次。
- 导入文字。
- 查看任务进度。
- 打开问题卡。
- 保存语音反思。
- 重答并查看对比。
- 在复习中心看到任务。

## 14. 开发和部署顺序

### Sprint 1

1. 建立前后端和数据库骨架。
2. 建立 `sessions`、`transcript_turns`、`processing_jobs`。
3. 实现文字导入。
4. 使用 MockLLM 生成问题组和问题卡。
5. 实现问题组列表和问题卡详情。
6. 接入真实 LLM。
7. 记录模型调用和成本。
8. 提供跨场次模型调用与估算费用总览。

### Sprint 2

1. 语音反思。
2. 重答和对比。
3. 复习任务。
4. 录音上传和异步转写。
5. 转写校对和 AI 修正建议。
6. Docker 部署、测试和演示。

### Docker 启动约定（D035）

- `backend/Dockerfile` 复制 Alembic 配置、迁移和 `docker-entrypoint.sh`；入口脚本先执行 `alembic upgrade head`，成功后才 `exec` 容器命令。默认迁移最多重试 30 次、每次间隔 2 秒，可由 `DB_MIGRATION_MAX_ATTEMPTS`、`DB_MIGRATION_RETRY_SECONDS` 调整。
- `infra/docker-compose.yml` 以 PostgreSQL 健康为 API 的前置条件，以 `/api/v1/health` 健康为 Web 的前置条件；前端镜像通过 `NEXT_PUBLIC_API_URL` build arg 在构建期注入 API 地址。前后端 `.dockerignore` 排除本地 `.env*`、`*.enc` 和 `runtime`。
- 2026-12-24 已在 WSL2 Ubuntu 26.04.1 LTS 的 Docker Engine 29.1.3 + Compose 2.40.3+ds1 上，从干净 HEAD 导出的 ext4 上下文完成 API/Web 镜像构建与 PostgreSQL 16.16、API、Web 三容器启动：空卷执行 13 个迁移到 `2f8937f32558`，健康检查、首页、Mock 导入、复习和文字重答冒烟通过。Windows 主机仍没有 Docker；直接构建 E: 目录曾因旧 `backend/.pytest_cache` 的 Windows ACL 导致 BuildKit `xattr` 失败，改用导出上下文并配置 WSL daemon 镜像源。D050 已补验并发、重启持久化、迁移失败重试与 30 分钟负载，范围仅限隔离单机 Compose / PostgreSQL 16.16 / 合成数据 / 4 个读 worker；更大规模/多实例和其他版本仍未验证。

### PostgreSQL 时间列约定（D036）

- 所有模型时间列显式使用 `DateTime(timezone=True)`，存储 UTC；`utc_now()` 返回带时区的 UTC。D036 在临时 PostgreSQL 16.6 上实测原 19 列为 `timestamp without time zone` 导致导入报 `can't subtract offset-naive and offset-aware datetimes`，因此新增迁移 `2f8937f32558`：PostgreSQL 用 `USING "列" AT TIME ZONE 'UTC'` 将旧值转为 `timestamp with time zone`，降级反向转回 UTC naive，SQLite 跳过。
- 已用真实 PostgreSQL 16.6 验证空库全量升级 13 个迁移、19 列类型、mock 导入 201、复习 200 和降级/升级按 UTC 转换；随后 D035 回填在 WSL2 Docker Compose 容器内再次验证空卷迁移、健康检查、Mock 导入、复习和文字重答。D050 在隔离 PostgreSQL 16.16 Compose 环境补验 20 并发导入/复习、API 与 Compose 重启持久化、临时坏迁移重试后回滚和 30 分钟 4-worker 负载；未调用真实 LLM/ASR，未读取私有样本。

## 15. 首版不采用的方案

- 微服务拆分。
- Redis 和 Celery。
- Kubernetes。
- 复杂权限系统。
- 实时语音流。
- 多模型自动路由平台。
- 原生移动端。

## 16. 明确的技术债

- 本地文件存储在云端部署时需要替换。
- 任务轮询在任务量增大后需要升级。
- 当前只支持单用户或简单账户。
- 初始评估集只有少量样本。
- D054 已按用户确认的 0.00022 元/秒单价估算已知时长的 ASR 费用；真实付费 ASR 调用与供应商账单对账尚未完成，D039 已补跨场次调用/估算费用总览，时间趋势、按场次明细和真实账单口径仍待后续。D054 的复盘音频使用本机私有文件目录、进程内后台任务与状态轮询，持久任务队列、重启恢复尚未实现。D055 已补用户主动的转写审核草稿与确认应用，但仍是单次最新草稿（无多轮历史、逐条 diff 或自动重试调度）；默认 Mock 的审核只验证流程，真实 LLM 审核质量及真实付费链路仍未验收。

## 17. 技术选择标准

本项目的技术选择不按“是否流行”或“是否显得高级”判断，而按以下顺序判断。

| 标准 | 要回答的问题 | 当前权重 |
|---|---|---|
| 业务适配 | 技术是否直接解决当前用户问题 | 最高 |
| 交付可行性 | 单人能否在两周内完成并演示 | 最高 |
| 认知负担 | 是否增加不必要概念、部署和调试成本 | 高 |
| 数据一致性 | 问题、追问、回答和缺口是否容易保持事务一致 | 高 |
| 运行成本 | 长期模型、服务器、存储和维护成本是否可控 | 高 |
| 运维能力 | 是否有足够人力监控、排障和升级 | 高 |
| 可演进性 | 业务增长后能否逐步拆分和替换 | 中高 |
| 失败隔离 | 单点故障和资源竞争是否可处理 | 中 |
| 生态成熟度 | 文档、测试、部署和开源支持是否稳定 | 中 |
| 学习价值 | 是否能展示软件工程判断，而不是堆技术名词 | 中 |

核心原则：

> 先用最低总成本满足当前约束，再保留可验证的演进路径。

## 18. 为什么当前不采用微服务

“微服务在大多数情况下更好”并不成立。微服务和模块化单体解决的问题不同。

| 维度 | 模块化单体 | 微服务 |
|---|---|---|
| 首要价值 | 快速交付、简单事务、低运维成本 | 独立部署、独立扩容、组织自治 |
| 适用团队 | 单人、小团队、边界未稳定 | 多团队、边界稳定、独立交付 |
| 数据一致性 | 本地事务容易保证 | 需要分布式事务、补偿和最终一致性 |
| 调试成本 | 单进程和单数据库 | 链路追踪、服务发现、网络故障 |
| 部署成本 | 一次构建部署 | 每个服务独立构建发布 |
| 扩容 | 先整体扩容或拆 worker | 按服务扩容 |
| 故障隔离 | 较弱 | 较强，但需要额外治理 |
| 运维要求 | 低到中 | 高 |
| 适合本项目 | 是 | 当前不适合 |

当前项目不采用微服务的具体原因：

1. 只有一名开发者，没有多团队独立交付需求。
2. 两周内需要交付可运行系统，微服务会显著增加部署和联调成本。
3. 问题组、追问、回答和缺口需要较强的一致性。
4. 用户规模和并发规模尚未验证，没有按服务扩容的可靠依据。
5. 没有专门的运维、监控和链路追踪能力。
6. 当前领域边界仍在通过真实样本验证，过早拆分会拆错。

前端与后端分离、独立 worker 进程也不等于微服务。它们仍然服务于同一个应用和同一个数据库。

## 19. 什么时候应该重新评估微服务

出现以下证据时，可以重新评估拆分，而不是提前拆分：

- 设备接入或转写任务成为独立性能瓶颈。
- 模型调用 worker 需要独立扩缩容。
- 多个团队需要独立发布不同业务域。
- 单体构建和测试时间明显影响交付。
- 单个模块的故障持续拖垮整个应用。
- 有足够的监控、日志、链路追踪和自动部署能力。
- 拆分后的运维成本低于当前扩展成本。

优先候选拆分点：

1. 转写和 AI 任务 worker。
2. 大文件上传和存储服务。
3. 高频复习统计服务。
4. 独立模型提供方网关。

在这些条件出现之前，模块化单体是更符合当前约束的工程选择。
