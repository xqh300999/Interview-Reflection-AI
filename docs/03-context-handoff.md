# 上下文与聊天交接

- 更新时间：2026-12-22
- 当前工作区：`E:\软件工程-ai面试`
- 当前分支：`feat/project-scaffold`
- 当前阶段：Sprint 1 收尾，课程两周 MVP 进行中
- 状态权威：`docs/13-project-status-and-roadmap.md`；本文记录接手环境与本轮可复现的操作方式

## 1. 新聊天启动

将工作目录设置为 `E:\软件工程-ai面试`，先读 `AGENTS.md`、`README.md`、`docs/13-project-status-and-roadmap.md`、`docs/02-decision-log.md` 和本文件。当前已经不是 Sprint 0，不要按旧文档“只做需求、不写代码”执行。

先只读核实 `pwd`、写权限、`git status/log/remote` 和测试；文档与现状冲突时以当前代码、Git、测试和 `docs/13-project-status-and-roadmap.md` 为准。不得主动读取 `assets/references/private/`，不得把私有原文、截图或个人信息写入文档、日志、测试夹具或提交。

需要用户明确确认的操作：`git push`、创建 PR/Release、读取或公开私有参考样本、使用真实付费 LLM/ASR/API Key 或产生费用、修改 DSH 的 profile/skills/plugins、修改项目外文件、删除项目数据或重置现有运行环境。常规实现、测试、构建和项目内依赖/虚拟环境修复可自主完成。

## 2. 接手基线（已核实）

- 接手分支：`feat/project-scaffold`，HEAD `51f00f3`，相对 `origin/feat/project-scaffold` 领先 1 个提交，开始时工作区干净。本轮完成后新增提交以 `git log` 为准；尚未推送。
- 代码实际位于 `backend/` 和 `frontend/`，根目录没有平行的 `src/`、`tests/`、`scripts/`。`infra/` 存放容器配置。
- 工作区为 `E:\软件工程-ai面试`，本轮写入、迁移和测试均在此目录内完成。
- Python：`E:\anaconda3\python.exe` 是 3.13.5；`backend/.venv/pyvenv.cfg` 的手工修复已使其指向该解释器，`backend\.venv\Scripts\python.exe` 现在可用。此前它指向不存在的 `X:\anaconda3`。修复 venv 前不得删除或覆盖 `backend/runtime/dev.db`。
- Node：不在 PATH。使用 `C:\Users\MR\.dsh\dsh-runtimes\dsh-next-primary-runtime\dependencies\node\bin\node.exe`；Next 版本为 16.4.6，`frontend/node_modules` 已安装。
- Git：不在 PATH。使用 `E:\Git\cmd\git.exe`；遇到所有权提示时单条命令传 `-c safe.directory='E:/软件工程-ai面试'`。
- Docker：未安装，PostgreSQL 和容器启动未验证。
- 接手测试基线：后端在修复 venv 后为 11 passed；前端 lint 与 build 通过。
- 接手数据库基线：`backend/runtime/dev.db` 为 SQLite，初始 Alembic revision `44f77705f015`；升级前有 2 个场次、60 个问题组、79 个问题、78 个回答、218 条原始发言。开发库是本地数据，不提交。
- 旧路径 `X:\软件工程-ai面试` 和 Sprint 0 描述已在本轮由 `docs/02-decision-log.md` 的 D016 及文档修正取代；历史决策记录保留作来源说明。

## 3. 2026-12-22 已完成的问题卡编辑闭环

范围选择依据 D015：先做一个问题组的原子文本编辑，不顺手接删除/恢复、真实 LLM、ASR 或大型重构。

- 数据模型：`QuestionGroup`、`Question`、`Answer` 增加 `is_user_edited`、`updated_at`。新迁移 `8d3f6a2b7c10` 从 `44f77705f015` 升级，兼容 SQLite。
- API：`PATCH /api/v1/question-groups/{group_id}` 可一次修改问题组标题、问题文本、回答文本；可补录或清空回答，校验问题归属与空文本，整组事务式保存。文本未真实变化时不置修改标记、不更新时间。原始 `DefenseSession.raw_text` 和 `TranscriptTurn` 不改写。
- 前端：问题组卡片提供“编辑问题卡”，可编辑标题、主问题/追问文本与回答；保存后显示人工修改标记、保存中、成功与失败反馈。没有新增依赖。
- 迁移验证：正式 `backend/runtime/dev.db` 已升级到 `8d3f6a2b7c10`，升级前后业务条数不变（2 / 60 / 79 / 78），`integrity_check=ok`，外键检查 0 项。原始发言表 218 条。
- 后端验证：在工作目录 `E:\软件工程-ai面试\backend` 执行 `.\.venv\Scripts\python.exe -m pytest -q`，结果 **19 passed**，2 条既有警告（FastAPI/Starlette httpx 弃用、pytest 缓存目录访问警告）；执行 `.\.venv\Scripts\python.exe -m ruff check app tests alembic`，结果 **All checks passed!**。
- 真实 HTTP 验证：对 `dev.db` 的隔离副本启动 8001 端口，走完“HTTP 导入 → PATCH 标题/问题/回答 → GET 读取 → 相同值 no-op → 空白标题 422”，断言保存后标记和更新时间、持久化结果及 no-op 时间不变；测试后删除副本，主开发库条数仍为 2 / 60 / 79 / 78。真实服务 `GET /api/v1/sessions`、前端首页和详情页均返回 200。
- 浏览器前置：`GET http://localhost:8000/api/v1/health` 返回 200；从来源 `http://127.0.0.1:3000` 发起的 PATCH 预检返回 200，允许该方法与 `content-type` 请求头。
- 未验证：真实浏览器点击保存（本轮桌面访问授权超时）；Docker；PostgreSQL；删除/恢复、编辑历史、问题类型/意图/缺口/掌握状态/备注编辑。前端结论仅基于 lint、build 和 HTTP 200，不等同于浏览器 E2E。
- 本轮没有 push、PR、Release，也没有读取私有材料或调用真实付费模型。

## 4. 本地运行与复核

后端（PowerShell，工作目录 `E:\软件工程-ai面试\backend`）：

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m ruff check app tests alembic
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

前端（工作目录 `E:\软件工程-ai面试\frontend`）：

```powershell
$node = 'C:\Users\MR\.dsh\dsh-runtimes\dsh-next-primary-runtime\dependencies\node\bin\node.exe'
& $node 'node_modules\eslint\bin\eslint.js' .
& $node 'node_modules\next\dist\bin\next' build
& $node 'node_modules\next\dist\bin\next' start --hostname 127.0.0.1 --port 3000
```

本地地址：Web `http://127.0.0.1:3000`、API `http://127.0.0.1:8000`、API 文档 `http://127.0.0.1:8000/docs`。接口基础路径为 `/api/v1`；健康检查为 `GET /api/v1/health`（不带前缀的 `/health` 不是当前路由）。

验证写入功能时优先复制 `backend/runtime/dev.db` 到临时文件并给新进程设置独立的 `DATABASE_URL`，不要用临时验收请求污染开发库；验收结束删除自己创建的副本。不要删除、覆盖或重置现有 `dev.db`。

## 5. 下一步与需要决策的点

1. 第一个可验证小闭环已经完成。按 `docs/13-project-status-and-roadmap.md` 阶段 B，下一项优先是删除/恢复问题组或错误问题；先决定确认流程、软删除/恢复入口和审计语义，再实现并测试，不要直接改成硬删除。
2. 剩余 P0 仍包括真实 LLM Provider、结构化输出校验、单场 token/耗时/成本记录、语音反思与转写、重答与前后对比、待复习队列、数据删除与导出、自动评估脚本和 Docker 验证。
3. 真实 LLM/ASR 需用户确认供应商、API Key、预算与单场调用上限；未确认前继续使用 Mock，不产生费用。
4. 自动浏览器 E2E 需要可用的桌面访问授权；本轮未完成，不能写成已验证。
5. 课程 MVP 完成标准见 `docs/13-project-status-and-roadmap.md` 第 7 节，目前尚未达到；不能把问题卡编辑完成等同于整个 MVP 完成。

## 6. 交接规则

- 每完成一个可验证小闭环，更新本文件、`docs/13-project-status-and-roadmap.md` 和 `CHANGELOG.md`，并运行相关测试/构建。
- 关键决策写 `docs/02-decision-log.md`；文档中的路径和阶段必须与当前磁盘、Git、测试一致，旧内容要核实、修正并保留决策来源，不能静默忽略。
- 新开聊天不要只贴长对话；将工作目录、分支/HEAD、测试结果、未决问题和是否已 push 说明清楚。
