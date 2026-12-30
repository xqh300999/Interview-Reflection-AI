# 上下文与聊天交接

- 更新时间：2026-12-30（最新为第 49 节可编辑 PowerPoint；第 48 节为瑞士国际主义网页版；第 47 节为 2026-12-29 v0.1.0 开源发布与离线部署包（D056）；上一节为 2026-12-28 的答辩演示与自测材料；更早产品切片 2026-12-26：D055 转写后的 AI 审核草稿与用户确认应用；D054 音频复盘导入、后台转写、回放与逐段定位；D053 复盘主动 AI 诊断、已诊断标记与复习任务补齐；D052 导入与语音转写失败后的手动重试/幂等；D051 24 步 E2E、响应式/可访问性/键盘与隔离 Docker/PostgreSQL 主链路；D050 PostgreSQL 并发、重启持久化、迁移失败重试与 30 分钟负载；D049 E2E 扩展到 15 步；D048 可重复核心链路浏览器 E2E；D047 智能评审历史记录读取、转换与隔离库导入验证；D046 课程两周 MVP 九条验收仍有效；当时未 push，发布见第 47 节）
- 当前工作区：`E:\软件工程-ai面试`
- 当前分支：`main`
- 当前阶段：v0.1.0 已公开发布（2026-12-29，D056）；Sprint 1 收尾，问题卡编辑、整组/单题/整场软删除与恢复、整场已软删除复盘人工永久擦除（D040）、场次 Markdown/JSON 导出、全库 JSON 备份导出、待复习队列最小版、复习历史、文字重答与用户自评对比、Mock 模型调用统计、提取规则离线评估基线、跨场次高频主题汇总、单场估算预算上限、真实 LLM 结构化提取、语音反思上传/转写、调用前配额/估算成本硬上限、失败模型调用观测、浏览器端语音录音、Docker 启动路径加固及容器链路实测（D035，2026-12-24）、PostgreSQL 时间戳兼容修复（D036）、完整 JSON 导出补全（D037）、问题卡考察方向与严重度纠错（D038）、跨场次模型调用与估算费用总览（D039）、单场 JSON 备份导入为可编辑新副本（D041）、问题卡问题类型人工纠错（D042）、跨场次复习重点聚合（D043）和全库 JSON 备份导入为独立新副本（D044）已闭环，并已交付课程两周 MVP 演示视频（D045），完成 D035 Docker Compose 容器链路实测，并于 2026-12-24 按第 7 节九条通过课程两周 MVP 验收（D046），并于 2026-12-25 完成任课教师授权范围内的智能评审历史记录读取、转换与隔离库导入验证（D047），提供可重复运行的核心链路浏览器 E2E（D048），将该套件扩展到问题组恢复、真实导出下载与单场/全库导入的 15 步 E2E（D049），并在隔离 PostgreSQL 16.16 Compose 环境完成并发导入/复习、重启持久化、迁移失败重试和 30 分钟负载验证（D050）；D051 完成 24 步 E2E、响应式/可访问性与隔离 Docker/PostgreSQL API 主链路，D052 补齐文字导入与语音转写失败后的手动重试和幂等（无自动重试），D053 增加活动场次主动 AI 诊断、首页“已 AI 诊断”标记、整场/逐题诊断持久化与缺失复习任务补齐（不自动调用），D054 新增音频复盘导入、后台分段转写、原始音频回放与逐段定位，D055 新增用户主动的转写审核草稿与确认应用（默认 Mock，真实 LLM 审核质量未验证）；新增首次使用与验收手册（`docs/15-user-manual.md`，隔离 `manual-demo.db` 的本地实操主线）
- 当前发布：v0.1.0（2026-12-29，D056）已按用户授权以 MIT 许可公开发布；GitHub `main` 与 v0.1.0 Release、离线部署包及校验文件见下方第 47 节和 `docs/17-offline-deployment.md`。
- 状态权威：`docs/13-project-status-and-roadmap.md`；本文记录接手环境与本轮可复现的操作方式

## 0. 2026-12-24 课程两周 MVP 验收交接快照（D046）

> 用户要求继续自动推进课程两周 MVP 的剩余验收，不把长期完整产品/增强项当作 blocker。D045 演示视频和 D035 Docker Compose 容器链路实测完成后，本轮按 `docs/13-project-status-and-roadmap.md` 第 7 节九条逐项核对：九条均有可复现证据，课程两周 MVP 功能验收通过（9/9，D046）。本轮仅验收核对与文档回填，不改代码、测试或依赖，未 push。D035 的逐轮证据见第 33 节，视频证据见第 32 节，验收判定见 `docs/02-decision-log.md` 的 D046。

### 0.1 项目目标与课程 MVP 验收标准

- 项目目标：在 `E:\软件工程-ai面试` 中交付“答辩错题本”——面向应届生和在校生的事后面试复盘助手。当前目标是可运行、可验证的课程两周 MVP；长期完整产品不是本周期的验收对象（`docs/13-project-status-and-roadmap.md` 第 7 节）。
- 课程 MVP 必须同时满足（`docs/13-project-status-and-roadmap.md` 第 7 节）：（1）能导入文字问答；（2）能生成问题组和追问链；（3）用户能编辑问题卡；（4）能录制或上传语音反思并得到可编辑转写（真实物理麦克风质量尚未评估）；（5）能重答并看到对比；（6）能进入复习队列；（7）能看到模型调用与估算成本并设置单场估算预算阈值（账单对账尚未验证）；（8）能通过 Docker 启动；（9）有自动化评估和演示视频。
- 当前判断：**课程两周 MVP 已按第 7 节九条验收通过（9/9，D046，2026-12-24）**。D045 演示视频和 D035 的 WSL2 Docker Compose 容器链路均已完成并可复核；九条证据索引见 `docs/02-decision-log.md` 的 D046。D050 已于 2026-12-25 在隔离 WSL2 Docker Compose / PostgreSQL 16.16 环境验证 20 并发导入/复习、API/Compose 重启持久化、迁移失败重试和 30 分钟 4-worker 读多写少负载；真实语义质量/通用 AI 对照、真实物理麦克风录音质量、真实付费 ASR 调用与供应商账单对账、完整交互式 E2E、更大规模/多实例并发与长时间运行、其他 PostgreSQL 版本和生产容量等仍是发布加固项，不能报成已验证；它们不是本次课程 MVP 验收的 blocker。D054 已按用户确认的 0.00022 元/秒单价估算 ASR 费用；D055 已用 Mock 和隔离 E2E 验证转写审核草稿、严格校验与用户确认应用，真实 LLM 审核质量尚未验证。

### 0.2 当前 Git、提交与未提交 diff

- 分支 `feat/project-scaffold`；本轮 D054 的代码、测试、E2E 与文档同步已作为本地提交，提交号以 `git log -1 --oneline` 为准；未 push，也没有 PR/Release。D053 收尾提交为 `f851200`（`feat: add user-triggered session AI diagnosis (D053)`）；D054 开发期在其上修改 26 个文件并新增 5 个文件，最终以 `git log -1 --oneline` 与 `git status` 为准。
- D054 新增 `session_audios` 迁移与音频转写服务、音频 API 测试、详情音频卡和音频导入表单；E2E 扩到 26 步，并同步 README、CHANGELOG、AGENTS 及 docs 02/03/08/09/11/13/15 与 e2e README。D055 新增 `session_audios` 审核草稿列与迁移 `f8c2d4e6a1b3`、转写审核 Provider/API、应用草稿事务和 `test_session_audio_review_api.py`，详情音频卡增加转写编辑/审核/确认应用；E2E 扩到 27 步，并同步 README、CHANGELOG、AGENTS 及 docs 02/03/08/09/11/13/15 与 e2e README。D053 及更早的提交历史见第 34–44 节；D044–D054 的提交号未在本段重复列出，以 `git log` 为准。
- D055 提交后工作区应干净；没有未跟踪业务代码。临时构建产物、隔离 E2E 产物与截图在已忽略的 `backend/runtime/`，均不得提交，也不得把隔离 E2E 使用的临时库当作开发库。本轮 D055 代码、测试、E2E 与文档同步作为本地提交交付，提交号以 `git log -1 --oneline` 为准，未 push。
- 开发库 `backend/runtime/dev.db` 在 D044、D045、D035 回填、D054 和 D055 中均未改动、未升级，仍为 `f7dc23021300`；D054 的 `e6a9c4b2d7f1` 与 D055 的 `f8c2d4e6a1b3` 只迁移了隔离库。后续若要在开发库使用音频导入或审核，先备份并迁移。全部写入验收在隔离库或容器 PostgreSQL 卷上完成。

### 0.3 本轮实际运行的验证（2026-12-24）

D035 容器链路（详见第 33 节）：WSL2 Ubuntu 26.04.1 LTS 内 Docker Engine 29.1.3 + Compose 2.40.3+ds1；从 `git archive HEAD` 的干净 `874a796` 导出到 `/tmp/d035-verify-context` 构建 API（306 MB）和 Web（1.52 GB）镜像，`docker compose -p d035verify up -d --wait --wait-timeout 240` 后 PostgreSQL 16.16、API、Web 三容器健康；空卷执行 13 个迁移到 `2f8937f32558 (head)`，health 与首页 200，Mock 导入 201（1 场/4 组/7 题/14 转写），首题复习与文字重答 200，数据库为 7 条复习任务、1 条复习事件、1 条重答、1 条 `ModelUsage`（702/1102 tokens、0.000000 估算费用）；容器无 LLM/ASR 密钥，未调用真实付费服务。切片开始后端全量 **111 passed, 3 warnings in 26.25s**，文档同步前复跑 **111 passed, 3 warnings in 27.13s**，`ruff check app tests alembic`、ESLint 和 Next build（7 页）均通过；`backend/runtime/dev.db` 前后哈希一致（`D7846983…A7176BE8`、557,056 字节、mtime 2026-12-23T21:59:09+08:00）。headless Edge 首页截图确认导入场次与调用数字；测试后 `down -v --remove-orphans` 清掉三容器、项目卷和网络，端口无监听，镜像保留。直接构建 E: 目录时旧 `.pytest_cache` 的 Windows ACL 引发 BuildKit `xattr` 失败，改用 ext4 导出上下文；Docker Hub 直连超时后使用 WSL daemon `registry-mirrors`。

以下保留 D045 视频切片的本地验证记录作为历史：

后端工作目录 `E:\软件工程-ai面试\backend`：

```text
.\.venv\Scripts\python.exe -m pytest -q
→ 切片开始基线：111 passed, 3 warnings in 34.96s
→ 文档同步前最终复跑：111 passed, 3 warnings in 23.62s
.\.venv\Scripts\python.exe -m ruff check app tests alembic
→ All checks passed!
```

D045 没有修改后端代码或增加后端测试；切片开始基线为 **111 passed, 3 warnings in 34.96s**，`ruff check app tests alembic` 通过。3 条警告是既有环境/依赖提示，不是失败：`fastapi.testclient` 的 Starlette/httpx 弃用提示、Starlette `HTTP_413_REQUEST_ENTITY_TOO_LARGE` 弃用提示、`.pytest_cache` 无写权限的 `PytestCacheWarning`。文档同步前再次执行后端测试与 Ruff，结果同样是 **111 passed, 3 warnings in 23.62s** 和 **All checks passed!**；前端 ESLint、Next build 也再次通过。

前端工作目录 `E:\软件工程-ai面试\frontend`：

```text
node --version
→ v26.15.1
node node_modules\eslint\bin\eslint.js .
→ 无错误输出
node node_modules\next\dist\bin\next build
→ Next.js 16.4.6 构建成功；TypeScript 通过；7/7 静态页面生成
```

演示与隔离库验收：新建隔离 SQLite `backend/runtime/mvp-demo-d045.db`，在 `backend` 下用项目 venv 执行 `alembic upgrade head`，以 `LLM_PROVIDER=mock` 启动本地 8000/3000；用本轮新写的合成“校园二手交易平台答辩”文字走导入 API，并仅在隔离库存放重答、反思、复习等学习状态。headless Edge 从该实例采集 11 张实际 Next.js 页面状态截图（1600×900，`backend/runtime/d045-screens/`），逐张查看布局和内容；画面是预置状态后的讲解式走查，不是从空白开始的连续鼠标操作录播。由 11 段分镜截图、片头片尾和环境旁白合成 3:55.09 的成片（1920×1080、30fps，H.264 High/yuv420p，AAC LC 单声道 48kHz，17,856,225 字节）：FFmpeg 全解码退出码 0，`volumedetect` 平均 -25.7 dB、峰值 -1.5 dB，抽取 9.18s/48.05s/138.33s/225.58s 四帧并查看；封面 173,610 字节，11 张截图和 13 个分镜逐张查看。旁白由 Windows 本地中文语音合成，未人工听审。D045 服务随后已停止并释放 8000/3000，未调用真实 LLM/ASR、未保存用户音频、未读取私有样本。

开发库只读检查：本轮前后 `backend/runtime/dev.db` 的 SHA256 均为 `D7846983CF1DFA92D1FC034C05BC06A50156DB624100E0216197D010A7176BE8`，`alembic_version` 仍为 `f7dc23021300`（head 为 `2f8937f32558`，本轮无迁移），没有把临时测试库当开发库或写回 `dev.db`。继续写入前先决定是否备份并迁移本库。

### 0.4 已完成切片（D046 验收仍有效，更新至 D055）

完整验收、命令和独立隔离库/浏览器证据见 `docs/13-project-status-and-roadmap.md` 第 0 节与本文第 3–45 节。按主题速查：

- 问题卡与删除：D015 问题卡文本编辑；D017 整组软删除/恢复；D018 单题软删除/恢复；D038 考察方向与严重度纠错；D040 已软删除整场的人工永久擦除；D042 问题类型人工纠错。
- 导出与导入：D019 活动问题卡 Markdown；D024 单场完整 JSON；D028 全库只读 JSON 备份；D037 反思/复习历史纳入 JSON；D041 单场 JSON 导入为独立新副本；D044 全库 JSON 导入为独立新副本（保留软删状态与全部子项，整批单事务）。
- 复习与重答：D020 待复习队列；D021 文字重答与用户自评对比；D026 跨场次高频主题；D027 单场估算预算阈值；D034 只追加复习历史；D043 跨场次复习重点聚合。
- 模型与可观测性：D023 Mock `ModelUsage` 与单场统计；D029 百炼真实提取（默认仍 Mock）；D031 调用前次数/估算费用/演示总预算硬上限；D032 失败模型调用观测；D039 跨场次调用与估算费用总览；D025 固定合成样本的离线提取回归基线。
- 主动诊断：D053 在活动场次由用户主动触发整场摘要与逐题发现，严格校验来源后持久化，标记首页“已 AI 诊断”，补齐缺失复习任务；不自动调用、不覆盖人工修改。
- 音频复盘：D054 支持在新建复盘页导入本地长音频复盘，后台按 200 秒、最多 4 段转写（≤100MB），详情页播放原音频、显示进度/全文和可点击时间片段；原始音频保存在本机私有音频目录，JSON 备份不含音频本体，软删除隐藏、永久擦除删除文件。真实付费 ASR 调用尚未验证。
- 转写审核：D055 在 D054 转写完成后由用户主动编辑文本并请求 AI 审核，显示合理性结论、问题清单、清洗稿和问题卡草稿；草稿不自动入卡，只有用户再次确认“应用草稿到问题卡”才写入空场次并创建问题组/问题/回答/初始复习任务，不自动调用诊断或覆盖已有问题卡。默认 Mock，真实 LLM 审核质量尚未验证。
- 语音与运行环境：D030 本地音频上传/百炼 ASR/文字反思（题内旧路径音频不落盘）；D033 浏览器内录音/暂停/继续/重录；D054 音频复盘导入、后台分段转写与回放；D035 Docker 启动路径加固及 2026-12-24 的 WSL2 Docker Compose 容器链路实测（镜像构建、三容器启动、13 个迁移到 head、Mock 导入/复习/文字重答）；D036 PostgreSQL 时区修复（临时 PostgreSQL 16.6 已做一次迁移、导入、复习冒烟）；D050 在隔离 WSL2 PostgreSQL 16.16 Compose 环境验证 20 并发导入/复习、重启持久化、迁移失败重试与 30 分钟负载；D016 接手旧路径和阶段说明的文档纠偏。
- 演示与评估：D025 固定合成样本的 Mock 提取回归基线；D045 课程两周 MVP 演示视频（3 分 55 秒、1080p、13 分镜、11 个隔离实例页面状态、合成数据 + 本地 Mock；成片已全解码、抽帧并查看截图/分镜，未人工听审）。

### 0.5 仍未完成/未充分验证

- 发布加固项（不是课程 MVP 验收的 blocker）：D046 已按 `docs/13-project-status-and-roadmap.md` 第 7 节九条验收通过并确认 D045 视频/D035 容器链路；D050 已补验 20 并发导入/复习、API/Compose 重启持久化、迁移失败重试与 30 分钟 4-worker 负载。仍未完成真实语义质量/通用 AI 对照、真实物理麦克风录音质量、真实付费 ASR 调用与供应商账单对账、更大规模/多实例并发、其他 PostgreSQL 版本和生产容量；演示视频是合成数据、本地 Mock 和预置状态的讲解式成片，不能替代真实语义、真实录音或完整交互 E2E。D054 已按用户确认的 0.00022 元/秒口径估算 ASR 费用，不再把“ASR 单价未确认”写成未验证项。上述项目仍按 `docs/13-project-status-and-roadmap.md` 第 3、4、7 节和 D046 记录，不应报成已验证。
- E2E 进展：D055 的 `node e2e\run.mjs` 已通过 **27/27**（run `20261225170546-19672`）：保留 D048/D049 的导入、编辑、删除/恢复、下载与备份导入，D051 的语音反思、预算、响应式/键盘，D053 的实际点击“开始 AI 诊断”及刷新保持，D054 的音频文件选择上传、轮询转写中/完成、播放与点击时间片段定位，并新增步骤27编辑转写、AI 审核、断言草稿未写入问题卡、再确认应用后生成问题组/问题/回答且刷新保持；仍只使用隔离 SQLite、Mock 与本地 ASR stub。D054 的 26 步记录为 run `20261225161047-42988`。
- 数据能力：D044 已实现全库 JSON 导入为独立新副本；保留期、覆盖/合并式还原和导入历史仍未实现。问题卡仍缺缺口、掌握状态、备注和编辑历史；复习仍缺自适应间隔和更深弱项诊断；重答仍缺自动语义对比和语音重答（`docs/13-project-status-and-roadmap.md` 第 4、6 节）。
- 基础设施注意：当前 `dev.db` 仍停在 `f7dc23021300`，head 是 `f8c2d4e6a1b3`（D055），后续如要写库需要先备份再决定升级；不要直接用迁移后的临时库覆盖开发库。Windows 主机仍没有 Docker；WSL2 Ubuntu 26.04.1 LTS 已安装 Docker Engine 29.1.3 与 Compose 2.40.3+ds1 并完成三容器链路实测（第 33 节）。D050 已补验并发、重启持久化、迁移失败重试和 30 分钟负载，范围仅限单机 WSL2 / PostgreSQL 16.16 / 合成数据 / 4 个读 worker。

### 0.6 关键文件路径与入口

- 路线图与决策：`docs/13-project-status-and-roadmap.md`（状态权威）、`docs/02-decision-log.md`（D015–D055 的取舍与验证）、本文件、`README.md`、`CHANGELOG.md`、`AGENTS.md`；首次使用与验收见 `docs/15-user-manual.md`。
- 后端：`backend/app/main.py`、`backend/app/api/router.py`、`backend/app/api/routes/`、`backend/app/models/session.py`、`backend/app/schemas/`、`backend/app/services/`、`backend/app/providers/`；数据库与迁移在 `backend/runtime/dev.db`、`backend/alembic.ini`、`backend/alembic/versions/`；测试在 `backend/tests/`。
- 前端：`frontend/src/app/page.tsx`、`frontend/src/app/sessions/[id]/page.tsx`、`frontend/src/app/review/page.tsx`、`frontend/src/app/review/[questionId]/page.tsx`、`frontend/src/components/`、`frontend/src/lib/api.ts`。D044 的文件入口是 `frontend/src/components/library-backup-import.tsx`，接口封装在 `frontend/src/lib/api.ts`。
- E2E：`e2e/run.mjs`、`e2e/lib/cdp.mjs`、`e2e/lib/process.mjs`、`e2e/README.md`；D055 已扩展到 27 步（含问题组恢复、真实下载、单场/全库导入、语音反思、预算、响应式、主动 AI 诊断、音频复盘上传/转写/播放/逐段定位及转写审核/确认应用），从仓库根目录运行 `node e2e\run.mjs`，使用隔离 SQLite、动态端口和本地 headless Edge，不依赖 Playwright/Puppeteer。产物只在 `backend/runtime/e2e-runs/`。
- 演示素材：`assets/demo/d045-mvp-demo.mp4`、`assets/demo/d045-mvp-cover.png`、`assets/demo/d045-demo-storyboard.json`、`assets/demo/README.md`。隔离库、11 张预渲染截图、逐句语音、抽帧、渲染/编码脚本和原始 storyboard 位于已忽略的 `backend/runtime/`（D045 素材），可复现但不得提交。
- 部署：`infra/docker-compose.yml`、`backend/Dockerfile`、`backend/docker-entrypoint.sh`、`frontend/Dockerfile`；本地密钥仅在未提交的 `backend/.env`，不得打印、复制或提交。
- 本地运行和测试命令见本文第 34 节，Docker 容器验证记录见第 33 节；隔离 E2E 脚本、D045 视频制作中间产物、截图和数据库副本位于已忽略的 `backend/runtime/`，不得提交。开发库是本地数据，不是 Git 交付物。

### 0.7 踩过的坑、已否决方案与注意事项

- `.venv` 的 `pyvenv.cfg` 曾指向不存在的 `X:\anaconda3`，已修复为 `E:\anaconda3\python.exe`（3.13.5）；不要删掉或覆盖 `backend/runtime/dev.db`。Windows PowerShell 当前没有可用 `git`，本轮用 WSL Ubuntu 的 `git -C '/mnt/e/软件工程-ai面试' -c safe.directory=/mnt/e/软件工程-ai面试`；Node 当前在 Windows PATH，v26.15.1。
- Docker 不是“配置写了就算验证”：D035 旧边界只在无语引擎时验证配置与 SQLite 入口；2026-12-24 已在 WSL2 Ubuntu 26.04.1 LTS 的 Docker Engine 29.1.3 + Compose 2.40.3+ds1 中完成真实镜像构建、三容器启动、空卷迁移到 head、健康检查及 Mock 导入/复习/重答冒烟（第 33 节）。D050 又在隔离 PostgreSQL 16.16 Compose 项目补验二十并发、重启持久化、迁移失败重试和 30 分钟负载；Windows 主机仍没有 Docker，直接构建 E: 目录受旧 `.pytest_cache` 的 Windows ACL 限制，需使用干净 ext4 导出上下文。更大规模/多实例并发和其他版本仍未验证。
- SQLite 上的时间测试没有发现 PostgreSQL 的 naive/aware 差异；D036 在 PostgreSQL 实测中暴露导入 500，已用 19 列 `DateTime(timezone=True)` + 迁移修复。此类方言差异要继续用 PostgreSQL 验证。
- 早期桌面 CUA `getApp('MSEdge')` 多次超时，之后采用 headless Edge/CDP 和隔离库做交互验收；不能把 lint/build 或 HTTP 200 说成浏览器 E2E。浏览器逐条结论只覆盖已记录的路径。
- 已否决/保留边界的方案：删除整场时**不删除** `ModelUsage`，而是脱钩保留以不绕过 D031 全库预算（D040）；单场/全库导入都生成新 UUID 并追加，不覆盖或合并已有场次（D041、D044）；题内反思音频只作请求内存、不落盘（D030/D033），D054 用户明确授权的复盘音频保存在本机私有音频目录以支持回放，JSON 备份不含音频本体；D055 审核草稿仅保存在音频行的元数据/模型输出字段，随音频行删除，不额外保存提示词或原始 Provider 响应；不把 ModelUsage/人工自评伪装成供应商账单或自动语义评分；未获确认不读私有样本、不 push、不调用扩大范围的真实付费服务。
- D045 视频制作是本地一次性工具链：Windows 本地中文语音合成、Pillow 13.0.0 渲染字幕帧、imageio-ffmpeg 0.8.2（ffmpeg 9.0.2）编码与检查，只装在 `backend/.venv`，没有加入 `pyproject.toml`/应用依赖。修改旁白、分镜或页面时必须同步重算音频、时长、帧、字幕/抽帧并重新看片；不要把制作中间产物提交到仓库。
- PowerShell 行内 Python 引号曾使只读统计命令失败，改用 stdin 后成功；不要把命令报错当成数据问题。`pytest` 缓存访问警告和 Starlette 弃用警告是既有警告。`docs/13` 曾有多处旧计数/阶段文字，遇到冲突以当前代码、命令输出、Git 和 docs13 的权威状态为准。

### 0.8 下一步最小切片与待用户决定事项

- 课程两周 MVP 的验收目标已完成：D046 九条核对通过，D045 演示视频和 D035 容器链路均已交付。2026-12-25 的发布加固队列已推进到 D053（主动 AI 诊断、已诊断标记与复习任务补齐）并同步；2026-12-26 的 D054 已实现复盘音频导入、后台分段转写、原始音频回放与逐段定位，D055 已实现用户主动的转写审核草稿与确认应用（默认 Mock，真实 LLM 审核质量未验证）。逐字/词级时间戳（目前按文本权重估算段内边界）、多轮审核历史、批量审核、真实 LLM 审核质量与真实付费 ASR 验证仍未实现。后续“更大规模/多实例、生产容量、其他版本、更长时间”等发布加固项仍不能报成已验证；继续时按 `docs/13-project-status-and-roadmap.md` 的剩余项和用户新指示选最小可验收切片。
- 仍需一次性请示用户的真实阻塞：真实账单对账需要用户提供或授权访问供应商账单；若要用真实答辩样本（包括演示/答辩材料）需用户明确授权读取 `assets/references/private/`；扩大真实 LLM/ASR 调用或新增付费接口需另行确认；push/PR/Release 仍需用户明确授权。Docker 已在 WSL2 安装并完成三容器验证，不再列为当前阻塞；Windows 主机仍没有 Docker。除此之外的常规实现、测试、构建与依赖安装可自主完成。

### 0.9 禁止事项（持续有效）

- 未经用户确认：不 `git push`、不创建 PR/Release；不读取、公开或复制 `assets/references/private/` 私有原文/截图；不使用超出已授权范围的付费 LLM/ASR/API Key 或产生费用；不修改项目外文件、DSH profile/skills/plugins；不删除项目数据、不重置现有运行环境或以临时库覆盖 `backend/runtime/dev.db`。任何密钥不得写入仓库、日志或聊天摘录；真实 LLM 默认保持 Mock。用户已授权在课程两周 MVP 剩余验收范围内自动推进并逐片本地提交（不再每片询问）；若遇到新的管理员权限需求、新付费、私有资料、push 或需求冲突，再一次性说明选项并询问。

## 1. 新聊天启动

将工作目录设置为 `E:\软件工程-ai面试`，先读 `AGENTS.md`、`README.md`、`docs/13-project-status-and-roadmap.md`、`docs/02-decision-log.md` 和本文件。当前已经不是 Sprint 0，不要按旧文档“只做需求、不写代码”执行。

先只读核实 `pwd`、写权限、`git status/log/remote` 和测试；文档与现状冲突时以当前代码、Git、测试和 `docs/13-project-status-and-roadmap.md` 为准。不得主动读取 `assets/references/private/`，不得把私有原文、截图或个人信息写入文档、日志、测试夹具或提交。

需要用户明确确认的操作：`git push`、创建 PR/Release、读取或公开私有参考样本、使用真实付费 LLM/ASR/API Key 或产生费用、修改 DSH 的 profile/skills/plugins、修改项目外文件、删除项目数据或重置现有运行环境。常规实现、测试、构建和项目内依赖/虚拟环境修复可自主完成。

## 2. 接手基线（已核实）

- 接手分支：`feat/project-scaffold`，接手 HEAD `51f00f3`（当时领先 `origin/feat/project-scaffold` 1 个提交，工作区干净）。2026-12-23 的 D018 文档同步曾到 `866f224`（当时领先远端 6 个提交）；D019 功能提交为 `db08e0a`，随后文档同步提交使分支领先远端 8 个提交，尚未推送，当前 HEAD 以 `git log -1 --oneline` 为准。
- 代码实际位于 `backend/` 和 `frontend/`，根目录没有平行的 `src/`、`tests/`、`scripts/`。`infra/` 存放容器配置。
- 工作区为 `E:\软件工程-ai面试`，本轮写入、迁移和测试均在此目录内完成。
- Python：`E:\anaconda3\python.exe` 是 3.13.5；`backend/.venv/pyvenv.cfg` 的手工修复已使其指向该解释器，`backend\.venv\Scripts\python.exe` 现在可用。当前 shell 的 `python` 是 WindowsApps 别名，请显式使用项目 venv。此前它曾指向不存在的 `X:\anaconda3`。修复 venv 前不得删除或覆盖 `backend/runtime/dev.db`。
- Node：2026-12-23 实测 `Get-Command node` 解析到 `C:\Program Files\nodejs\node.exe`（v26.15.1），`npm.ps1` 也在 PATH；前轮文档写死的 DSH 运行时绝对路径不再需要，也不要再用。Next 版本为 16.4.6，`frontend/node_modules` 已安装。
- Git：Windows PowerShell 当前没有可用 `git`。本轮 Docker 验证使用 WSL Ubuntu 的 `git -C '/mnt/e/软件工程-ai面试' -c safe.directory=/mnt/e/软件工程-ai面试`。
- Alembic：D035 发现本地 venv 的 `alembic.exe` 控制台入口静默退出（`python -m alembic` 正常）；本轮只在项目 venv 内重装 Alembic 1.20.1 修复，未改应用代码。现在 `backend\.venv\Scripts\alembic.exe --version` 输出正常，D035 的入口验证使用真实控制台入口。
- Docker：Windows 主机仍没有 Docker；2026-12-24 已在 WSL2 Ubuntu 26.04.1 LTS 内安装 Docker Engine 29.1.3 与 Compose 2.40.3+ds1，并完成三容器、空卷迁移、健康检查、Mock 导入/复习/重答实测（第 33 节）。D035 功能提交仍是 `8bbedde`。D036 的临时 PostgreSQL 16.6 验证（19 个带时区时间列等）仍保留。2026-12-25 D050 已在隔离 PostgreSQL 16.16 Compose 环境补验 20 并发、重启持久化、迁移失败重试和 30 分钟负载；更大规模/多实例并发、其他 PostgreSQL 版本和生产容量仍未验证。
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

## 4. 2026-12-23 已完成的问题组软删除与恢复闭环

范围选择依据 D017：以问题组为最小单位，先做整组软删除和恢复；单题级删除、整场删除、批量操作和永久擦除不在本轮范围。

- 数据模型：`QuestionGroup` 增加可空 `deleted_at`。新迁移 `b7e2c4d9a1f3` 从 `8d3f6a2b7c10` 升级，保留旧列和旧数据；迁移前在忽略目录内保留本地备份 `backend/runtime/dev.db.pre-b7e2c4d9a1f3.bak`。
- 正式开发库：`backend/runtime/dev.db` 已升级到 `b7e2c4d9a1f3`；业务条数仍为 2 个场次、60 个问题组、79 个问题、78 个回答、218 条原始发言，当前已删除问题组为 0，`integrity_check=ok` 且外键检查无异常。
- API：`DELETE /api/v1/question-groups/{group_id}` 软删除整组，`POST /api/v1/question-groups/{group_id}/restore` 恢复整组；均幂等，未知组 404，已删除组 PATCH 返回 404。场次详情默认隐藏已删除组，`?include_deleted=true` 同时返回，供恢复入口读取。
- 数据保留：删除只写问题组的 `deleted_at` 和 `updated_at`，不改问题、回答、人工编辑标记或原始转写；没有硬删除、操作者审计或版本历史。
- 前端：问题组卡片有“删除问题组”按钮和二次确认；确认后组从前台列表消失并进入“已删除问题组”区，可点击恢复。统计仅计算活动组；页面明确提示原问答和原始转写仍保留。
- 后端验证：在 `E:\软件工程-ai面试\backend` 执行 `.\.venv\Scripts\python.exe -m pytest -q --disable-warnings`，结果 **24 passed, 2 warnings**；执行 `.\.venv\Scripts\python.exe -m ruff check .`，结果 **All checks passed!**。
- 前端验证：在 `E:\软件工程-ai面试\frontend` 使用交接中的 Node 绝对路径执行 `eslint .`，无错误输出；执行 `next build` 成功（Next.js 16.4.6，TypeScript 通过，6 个静态页生成）。
- 真实 HTTP 验收：复制迁移后的 `dev.db` 到临时 `runtime/e2e-softdelete.db`，在 8001 端口启动独立后端。对现有场次选择一个含回答的问题组，验证 DELETE 200 → 默认详情隐藏且组数减一 → `include_deleted=true` 可见且保留时间 → 已删除组 PATCH 404 → 重复 DELETE 时间不变 → restore 200 且内容/顺序恢复 → 重复 restore 时间不变 → 原始问答内容不变，数据库五张表条数也不变。验收后只删除此临时副本，8001 已无监听。
- 预览检查：真实 8000 后端和 3000 前端启动后，`GET /api/v1/health`、`GET /api/v1/sessions`、首页和场次详情页均返回 200；来源 `http://localhost:3000` 的 DELETE 预检返回 200 且允许 DELETE。
- 未验证：真实浏览器点击删除/恢复。桌面 CUA 本轮再次调用 `getApp('MSEdge')` 并在 30 秒内超时，因此没有自动浏览器 E2E；前端证据仅为 lint、build、HTTP 200 和 API 验收。Docker、PostgreSQL 仍未验证。
- 本轮没有 push、PR、Release，没有读取私有参考样本、调用真实付费模型或修改项目外文件。

## 5. 2026-12-23 已完成的单题软删除与恢复闭环

范围选择依据 D018：整组软删除（D017）之后补齐单题级纠错；删除自下而上、恢复自上而下，避免孤立追问节点，不做级联或硬删除。

- 数据模型：`Question` 增加可空 `deleted_at`，`parent_question_id` 落为同组自引用外键（`ondelete="SET NULL"`，带索引）。Alembic 迁移 `c9f4b7a2d6e1` 从 `b7e2c4d9a1f3` 升级，按 `group_id, depth, source_turn_no, id` 将现有线性追问链回填为显式父链。迁移前保留忽略的备份 `backend/runtime/dev.db.pre-c9f4b7a2d6e1.bak`。
- 正式开发库：`backend/runtime/dev.db` 已升级到 `c9f4b7a2d6e1`。升级前后均为 2 个场次、60 个问题组、79 个问题、78 个回答、218 条原始发言；79 题中 19 题有父题、60 个主问题、已删除题 0，`integrity_check=ok`，外键检查无异常。
- API：`DELETE /api/v1/question-groups/{group_id}/questions/{question_id}` 删除没有活动追问的单题；`POST /api/v1/question-groups/{group_id}/questions/{question_id}/restore` 恢复，有父题的节点须先恢复父题。成功均返回问题组树并幂等；有活动子题时删除 409，父题仍删除时恢复 409，已删除题 PATCH 409，未知/跨组题或已删除组 404。允许活动组没有任何活动题，不自动删除组。
- 数据保留：删除/恢复只写目标题和问题组的 `updated_at` 及该题的 `deleted_at`，不改文本、回答、`is_user_edited`、来源或原始转写。没有硬删除、级联操作、操作者审计或版本历史。
- 查询与前端：场次详情默认同时过滤已删除问题组和问题；`?include_deleted=true` 返回二者供恢复入口使用，统计只计活动题。问题行有“删除本题”二次确认和对应错误提示；有活动追问时给出“需先删除追问”，父题仍删除时禁用子题恢复并提示先恢复上一级。已删除题在“已删除问题”区恢复；组活动题为空时页面仍可显示恢复上下文。
- 后端验证：在 `E:\软件工程-ai面试\backend` 执行 `.\.venv\Scripts\python.exe -m pytest -q --disable-warnings`，结果 **29 passed, 2 warnings**；执行 `.\.venv\Scripts\python.exe -m ruff check app tests alembic`，结果 **All checks passed!**。
- 前端验证：在 `E:\软件工程-ai面试\frontend` 使用交接中的 Node 绝对路径执行 `eslint .` 通过；执行 `next build` 成功（Next.js 16.4.6，TypeScript 通过，6 个静态页生成）。
- 真实 HTTP 验收：复制已迁移的 `dev.db` 到临时 `runtime/e2e-question-soft-delete.db`，在 8001 端口启动独立后端，选择两道题的活动问题组走完九步：删叶子 → 默认隐藏且 include_deleted 可见 → 已删题 PATCH 409 → 重复删除不变 → 再删父题（活动组可零题）→ 父题删除时恢复子题 409 → 先恢复父题再恢复子题 → 重复恢复不变 → 活动子题阻止删父题。题目和回答内容摘要、五张业务表条数均不变，`integrity_check=ok` 且无外键违例；验收后只删除临时副本并停掉 8001。
- 预览检查：重新启动真实 8000 后端和 3000 前端，`GET /api/v1/health`、`GET /api/v1/sessions`、首页和场次详情页均返回 200；来源 `http://localhost:3000` 的 DELETE 预检返回 200 且允许 DELETE、PATCH。检查后停掉两个预览进程。
- 未验证：真实浏览器点击单题删除/恢复（上一轮桌面授权超时，本轮未重试）；前端证据为 lint、build、类型检查、HTTP 200 与 API 验收，不等于浏览器 E2E；Docker、PostgreSQL 仍未验证。
- 本轮没有 push、PR、Release，没有读取私有参考样本、调用真实付费模型或修改项目外文件。

## 6. 2026-12-23 已完成的场次 Markdown 导出闭环

范围选择依据 D019：先交付 `docs/09-api-and-ai-flow.md` 4.16 已定义的活动问题卡 Markdown 导出。不新增模型、迁移或依赖，也不把这次小切片当作全量数据导出或隐私意义上的删除。

- API：`GET /api/v1/sessions/{session_id}/export?format=markdown`，`format` 默认 `markdown`；其他值 422，未知场次 404。200 返回 `text/markdown; charset=utf-8`、`Content-Disposition: attachment; filename="session-<场次 UUID>.md"`。没有活动问题组时仍返回 200 和“没有可导出的活动问题组。”；接口只读，不修改场次或数据库。
- 导出内容：当前活动问题组的标题、严重度/状态和人工修订标记、活动问题计数，问题的层级/编号/人工修订标记、回答文本（空回答显示占位文案）。不包含已删除组或题、`raw_text`/原始转写、内部标识（下载文件名里的场次 UUID 除外）或密钥。
- 前端：场次详情页标题右侧新增“导出 Markdown”下载链接，正文说明只导出当前活动问题组与问题。
- 后端验证：在 `E:\软件工程-ai面试\backend` 执行 `.\.venv\Scripts\python.exe -m pytest -q --disable-warnings`，结果 **32 passed, 2 warnings**；执行 `.\.venv\Scripts\python.exe -m ruff check app tests alembic`，结果 **All checks passed!**。
- 真实 HTTP 冒烟：对当前 `backend/runtime/dev.db` 启动 8011 端口后端，调用导出接口得到 200、`text/markdown; charset=utf-8` 和下载头；响应正文具有一级标题和“回答”段，来源 `http://localhost:3000` 的 CORS 允许头正常；`format=json` 返回 422。请求前后 `dev.db` 的 SHA-256 一致。未打印或保存导出正文。
- 前端验证：在 `E:\软件工程-ai面试\frontend` 使用交接中的 Node 绝对路径执行 `eslint .` 通过；执行 `next build` 成功（Next.js 16.4.6，TypeScript 通过，6 个静态页生成）。
- 未验证：真实浏览器点击下载（本轮未调用桌面 CUA）；前端证据为 lint、build 和 HTTP/API 验收，不等同于浏览器 E2E；Docker、PostgreSQL 仍未验证。
- 本轮边界：只完成活动问题卡 Markdown 导出；整场删除、永久擦除、全量/JSON/原始转写导出和保留期策略仍未实现。未读取私有参考样本、未调用真实付费模型、未 push 或创建 PR/Release。

## 7. 2026-12-23 已完成的待复习队列最小闭环

范围选择依据 D020：用持久化复习任务打通“导入/迁移入队 → 筛选 → 标记掌握/跳过/重新待复习”的最小闭环，不顺手接重答、跨场次主题、自适应间隔、真实 LLM 或 ASR。

- 数据模型：新增 `ReviewTask`，`question_id` 唯一并以外键级联，字段包含 `status`、`due_at`、`last_reviewed_at`、`last_self_rating`、`interval_days`、`created_at`、`updated_at`。Alembic 迁移 `d2a7e5b91c44` 从 `c9f4b7a2d6e1` 升级；新导入的问题自动建 `pending` 任务，迁移为既有问题回填，软删除的问题组或问题只从队列隐藏、恢复后状态仍在。
- 开发库：`backend/runtime/dev.db` 已从 `c9f4b7a2d6e1` 升级到 `d2a7e5b91c44`，迁移前保留忽略的本地备份 `backend/runtime/dev.db.pre-d2a7e5b91c44.bak`。升级前后仍为 2 个场次、60 个问题组、79 个问题、78 个回答、218 条原始发言，新增 79 条复习任务且全部 `pending`；`integrity_check=ok`，外键检查 0 项。
- API：`GET /api/v1/review-tasks` 只返回活动问题组和活动问题下的任务，支持 `status`、`question_type`、`min_severity` 组合筛选，排序为严重度降序、`due_at`、`created_at`、任务 id 升序；每项带 `question`、`group`、`session` 摘要。`POST /api/v1/questions/{question_id}/review` 用 `result` 更新为 `pending`、`completed` 或 `skipped`，只有 `completed` 可带 1–5 的 `self_rating`。未知或已删除问题返回 404，活动问题没有任务时按需补建，重复更新不新建任务。
- 状态规则：`completed` 写 `last_reviewed_at`、把 `due_at` 设为一天后并写入当次自评；`skipped` 写 `last_reviewed_at`、把 `due_at` 设为一天后并清空上次自评；`pending` 把 `due_at` 设回当前时刻，保留上次复习时间与自评。`interval_days` 固定为 1，当前没有递增间隔或多次评估历史。
- 前端：`/review` 页可按状态与问题类型筛选、随机抽一道 `pending` 题，选择 1–5 自评后标记已掌握、先跳过或重新待复习；成功、失败和空状态都有对应提示。首页“待复习问题”“本周已掌握”改读真实任务，仍保留“本次模型调用”占位；页面明确说明不提供重答对比。
- 后端验证：在 `E:\软件工程-ai面试\backend` 执行 `.\.venv\Scripts\python.exe -m pytest -q`，结果 **37 passed, 2 warnings**（既有的 Starlette/httpx 弃用和 pytest 缓存访问警告）；执行 `.\.venv\Scripts\python.exe -m ruff check app tests`，结果 **All checks passed!**。
- 真实 HTTP 验收：复制已迁移的 `dev.db` 到临时 `backend/runtime/e2e-review-queue.db`，在 8012 端口启动独立后端。验证健康检查 200、79 条任务及来源摘要、严重度降序、完成并自评 4 → 重新待复习保留自评 4 与上次复习时间 → 跳过清空自评、筛选、非法输入 422、未知问题 404、来源 `http://localhost:3000` 的 POST 预检 200；验收后停止 8012、删除临时副本和脚本，原 `dev.db` 仍为 79 条 `pending`。
- 预览检查：真实 8000 后端和 3000 前端启动后，`GET /api/v1/health`、`GET /api/v1/review-tasks`、首页和 `/review` 均返回 200；预览只发送 GET，检查后两个进程都已停止，端口无监听。
- 前端验证：在 `E:\软件工程-ai面试\frontend` 使用交接中的 Node 绝对路径执行 `eslint .` 通过；执行 `next build` 成功（Next.js 16.4.6，TypeScript 通过，6 个静态页生成）。期间一次 lint 报 `react-hooks/set-state-in-effect`，已将重试时的 loading 状态移出 effect 并在点击重试时设置，复跑通过。
- 未验证：真实浏览器点击筛选、随机抽题和状态更新未执行（本轮未调用桌面 CUA），以上前端证据为 lint、build、类型检查和 HTTP 200，不等同于浏览器 E2E；Docker、PostgreSQL 仍未验证。
- 本轮边界：没有实现重答、`RetryAnswer`、跨场次重复主题、复查历史、自适应间隔、通知、真实 LLM/ASR 或付费调用。未读取私有参考样本、未调用真实付费模型、未 push 或创建 PR/Release。
- Git：功能提交 `8035471`（`feat: add persisted review queue workflow`）；随后文档同步提交使 `feat/project-scaffold` 领先 `origin/feat/project-scaffold` 10 个提交；未推送。

## 8. 2026-12-23 已完成的文字重答与用户自评对比闭环

范围选择依据 D021：补齐 FR-07 的文字重答与对比最小路径；不接真实 LLM/ASR，不伪造自动质量评分，也不改已有原回答。

- 数据模型：新增 `RetryAnswer`（问题级联删除、`(question_id, attempt_no)` 唯一、`answer_text` 必填、`summary`/`audio_reference`/`comparison` 可空、含 `created_at`/`updated_at`），并在 `Question.retry_answers` 暴露关系；Alembic 迁移 `e4b8c1d5f2a6` 从 `d2a7e5b91c44` 升级。`audio_reference` 仅为语音能力预留，当前没有音频上传或 ASR。
- API：`GET /api/v1/questions/{question_id}/retries` 返回活动问题的工作区（问题/问题组/场次摘要、原回答文本、按 `attempt_no` 升序的重答）；`POST .../retries` 用 `answer_text`（trim 后 1–50000 字符）和可选 `summary`（≤500）保存下一条重答并返回 201；`PATCH .../retries/{retry_id}/comparison` 保存结论、证据、边界三维度，每项含 `assessment`（`better`/`same`/`worse`）、`note`、`helpful`，`helpful=true` 时 `note` 必填，成功返回更新后的重答。问题或所属组已软删除时 404，缺维度或非法值 422；原 `Answer` 不改写。
- 前端：新增 `/review/[questionId]` 重答工作区，保留原回答并可逐次切换重答；先保存重答，再填写“结论 / 证据 / 边界与取舍”三维度并勾选“比基准更有帮助”；页面明确说明这是用户自评，不是自动 AI 评分，并提供返回 `/review` 更新掌握状态的入口；`/review` 的每个任务卡有“重答并对比”链接。
- 开发库：`backend/runtime/dev.db` 已从 `d2a7e5b91c44` 升级到 `e4b8c1d5f2a6`。升级前后仍为 2 个场次、60 个问题组、79 个问题、78 个回答、218 条原始发言，79 条复习任务保留，`retry_answers` 当前 0 条；`integrity_check=ok`，外键检查 0 项。迁移前保留忽略的本地备份 `backend/runtime/dev.db.pre-e4b8c1d5f2a6.bak`。
- 后端验证：在 `E:\软件工程-ai面试\backend` 执行 `.\.venv\Scripts\python.exe -m pytest -q`，结果 **40 passed, 2 warnings**（既有的 Starlette/httpx 弃用和 pytest 缓存访问警告）；执行 `.\.venv\Scripts\python.exe -m ruff check app tests`，结果 **All checks passed!**。
- 真实 HTTP 验收：复制已迁移的 `dev.db` 到临时 `backend/runtime/e2e_retry.db`，在 8001 端口启动独立后端。验证 `GET` 空工作区 → 保存第 1 次文字重答 → `PATCH` 三维度对比 → 保存第 2 次重答 → 再读工作区有 2 条且对比已持久化；缺失维度返回 422，来源 `http://localhost:3000` 的跨域请求得到允许头。第一次验收脚本因 PowerShell 数组包装导致问题 id 被拼接而返回 422；改用直接标量后通过。验收后已停掉 8001 并删除临时库。
- 预览检查：真实 8000 后端和 3000 前端启动后，`GET /api/v1/health`、`/review`、一个待复习问题的 `/api/v1/questions/{id}/retries` 和 `/review/{question_id}` 均返回 200；检查后两个预览进程已停止。
- 前端验证：在 `E:\软件工程-ai面试\frontend` 使用交接中的 Node 执行 `eslint .` 通过；执行 `next build` 成功（Next.js 16.4.6，TypeScript 通过，7 个页面生成，含动态路由 `/review/[questionId]`）。
- 未验证：真实浏览器点击重答和对比未执行（本轮 CUA `getApp('MSEdge')` 再次超时）；前端证据为 lint、build、类型检查和 HTTP 200，不等同于浏览器 E2E；Docker、PostgreSQL 仍未验证。
- 本轮边界：没有实现自动语义对比/评分、语音重答、重答删除、历史对比编辑、多次评估轨迹、复习历史或自适应间隔；未读取私有参考样本、未调用真实付费模型、未 push 或创建 PR/Release。
- Git：功能提交 `cf986fa`（`feat: add retry answers and self comparison`）；文档同步提交 `ba84ac8`，当前分支领先 `origin/feat/project-scaffold` 13 个提交，尚未推送。

## 9. 2026-12-23 已完成的整场复盘软删除与恢复闭环

范围选择依据 D022：补齐删除闭环的场次级入口。可以隐藏并恢复一整场，便于清理最近复盘；不做永久擦除、保留期、批量恢复或全量导出。

- 数据模型：`DefenseSession` 增加可空 `deleted_at`；Alembic 迁移 `f5a1c3e7d9b2` 从 `e4b8c1d5f2a6` 升级。删除/恢复只写场次自身的 `deleted_at` 和 `updated_at`，不批量改写问题组、问题、回答、原始转写、重答或复习任务；此前单独软删除的问题组/问题在恢复整场后继续保留删除标记。
- API：`DELETE /api/v1/sessions/{session_id}` 软删除整场，`POST /api/v1/sessions/{session_id}/restore` 恢复；两个操作都幂等，成功返回场次响应（含当前活动问题组），未知场次 404。`GET /api/v1/sessions` 默认只列活动场次，`include_deleted=true` 同时返回活动与已删除场次及 `deleted_at`。已删除场次的详情、Markdown 导出、问题组/问题编辑与恢复、复习任务读取/更新、重答工作区/创建/对比均按场次不存在返回 404，不能借子资源接口绕过。
- 开发库：`backend/runtime/dev.db` 已从 `e4b8c1d5f2a6` 升级到 `f5a1c3e7d9b2`，迁移前保留忽略的本地备份 `backend/runtime/dev.db.pre-f5a1c3e7d9b2.bak`。升级前后仍为 2 个场次、60 个问题组、79 个问题、78 条原回答、218 条原始发言、79 条复习任务（全部 `pending`），新增的 `retry_answers` 表仍为 0 条重答；已删除场次 0，`integrity_check=ok` 且外键检查 0 项。
- 前端：首页新增“已删除的场次”区，展示已删除场次并可恢复；场次详情页新增“删除本场”按钮和二次确认，成功后返回首页，并明确说明这是可在首页恢复的软删除，不是永久擦除。
- 后端验证：在 `E:\软件工程-ai面试\backend` 执行 `.\.venv\Scripts\python.exe -m pytest -q`，结果 **42 passed, 2 warnings**（既有的 Starlette/httpx 弃用和 pytest 缓存访问警告）；执行 `.\.venv\Scripts\python.exe -m ruff check app tests`，结果 **All checks passed!**。
- 前端验证：在 `E:\软件工程-ai面试\frontend` 用 PATH 中的 Node v26.15.1 执行 `node node_modules\eslint\bin\eslint.js .`，无错误输出；执行 `node node_modules\next\dist\bin\next build` 成功（Next.js 16.4.6，TypeScript 通过，7 个页面生成）。
- 真实 HTTP 验收：复制已迁移的 `dev.db` 到临时 `backend/runtime/e2e-session-soft-delete.db`，在 8000 端口启动独立后端。对一场有 39 条复习任务的复盘验证：DELETE 200 → 重复 DELETE 时间不变 → 默认列表 2→1、`include_deleted=true` 列表为 2 → 详情、含 `include_deleted` 的详情、导出、该场子资源的读取/编辑入口均 404 → 复习任务列表恰好少了该场 39 条 → restore 200 且问题组内容与删除前一致 → 默认列表回到 2。带 `http://localhost:3000` 来源的响应仍有 CORS 允许头。
- 预览检查：临时隔离库验收后已停止并删除副本，未改开发库；随后用真实 8000 后端和 3000 前端检查，`GET /api/v1/health`、场次列表、首页和场次详情页均返回 200。检查后两个预览进程已停止，3000/8000 端口均无监听。
- 未验证：真实浏览器点击删除/恢复未执行（此前桌面 CUA 授权超时，本轮未重试）；前端证据为 lint、build、类型检查和 HTTP 200，不等同于浏览器 E2E；Docker、PostgreSQL 仍未验证。
- 本轮边界：没有整场永久擦除、保留期、全量/JSON/原始转写导出、批量恢复子项、编辑历史、真实 LLM/ASR 或自动语义对比。未读取私有参考样本、未调用真实付费模型、未 push 或创建 PR/Release。
- Git：功能提交 `1aeadf1`（`feat: add session soft delete and restore`）；文档同步后分支仍在本地领先 `origin/feat/project-scaffold`（未推送），具体数量以 `git status` 为准。

## 10. 2026-12-23 已完成的 Mock 模型调用统计闭环

范围选择依据 D023：先让“导入 → 记录调用 → 查看单场汇总/费用”可复现，再谈真实 LLM 计费。不接真实供应商，不把 Mock 的零费用包装成真实成本。

- 数据模型：新增 `ModelUsage`（关联场次、任务/供应商/模型、输入/输出 token、`estimated_cost numeric(12,6)`、耗时、状态、可空错误信息、创建时间，带场次时间与任务状态索引）；Alembic 迁移 `a7c4e2f8b6d1` 从 `f5a1c3e7d9b2` 升级；`DefenseSession.model_usages` 关系随场次删除。
- 写入与估算：每次成功导入写一条 `extraction` 记录：`provider="mock"`、`model_name="mock-rule-v1"`、`status="success"`、`estimated_cost=0.000000`。token 用确定性启发式估算（非 ASCII 字符约 1 token/字，ASCII 约 4 字符/token），`latency_ms` 只测 Mock 提取函数；不保存提示词、输入正文、模型原始输出或密钥；解析失败或无问题时不创建场次、不写记录；不补写历史场次。
- API：新增 `GET /api/v1/sessions/{session_id}/usage`，返回调用/成功/失败次数、输入/输出 token、估算费用、总延迟、`budget_limit=null`、`budget_exceeded=null` 及按时间倒序的调用记录；未知或已软删除场次 404，没有写入或预算接口。
- 前端：场次详情新增“模型调用与估算”区，区分加载/空/错误，显示调用时间、任务/模型、tokens、耗时、费用、状态；首页第三张指标卡改为“最近场次模型调用”，读取最新活动场次的真实汇总。页面明确标注 Mock、启发式 token 与 0.000000 费用。
- 开发库：`backend/runtime/dev.db` 已从 `f5a1c3e7d9b2` 升级到 `a7c4e2f8b6d1`，保留忽略的本地备份 `backend/runtime/dev.db.pre-a7c4e2f8b6d1.bak`。升级前后仍为 2 个场次、60 个问题组、79 个问题、78 个回答、218 条转写、79 条复习任务，0 条重答，`model_usages` 当前 0 条；`integrity_check=ok` 且外键检查 0 项。
- 后端验证：在 `E:\软件工程-ai面试\backend` 执行 `.\.venv\Scripts\python.exe -m pytest -q`，结果 **45 passed, 2 warnings**（既有 Starlette/httpx 弃用和 pytest 缓存访问警告）；执行 `.\.venv\Scripts\python.exe -m ruff check app tests alembic`，结果 **All checks passed!**。
- 前端验证：在 `E:\软件工程-ai面试\frontend` 执行 `node node_modules\eslint\bin\eslint.js .` 无错误输出；执行 `node node_modules\next\dist\bin\next build` 成功（Next.js 16.4.6，TypeScript 通过，7 个页面）。
- 真实 HTTP 与浏览器渲染：复制迁移后的库到临时 `backend/runtime/e2e-model-usage.db`，在 8013 端口启动独立后端；验证导入后 usage 为 1 次 Mock 调用、65 输入/100 输出 token、0.000000 费用，删除场次后 usage 404，恢复后 usage 200 且调用 id 不变，导出仍返回 200。隔离库在 8000 端口配 3000 预览时，headless Edge 抓取 DOM 确认场次详情显示“模型调用与估算”“mock-rule-v1”“估算费用”“调用次数”，首页显示“最近场次模型调用 1”“输入 65 / 输出 100 token”“估算费用 0.000000”。随后停止预览并清理了临时库、脚本和浏览器 profile。
- 未验证：真实人工点击/键盘的交互式浏览器 E2E 未完成（headless Edge 仅做渲染断言，不是点击验收）；真实 LLM 供应商、tokenizer、供应商计费/预算、失败重试与幂等、跨场次成本看板（后由 D039 补齐）及 PostgreSQL/Docker 当时未验证。未读取私有参考样本，未调用真实付费模型，未 push 或创建 PR/Release。
- Git：功能提交 `18f8b3d`（`feat: record mock model usage and session costs`）；文档同步后分支仍在本地领先 `origin/feat/project-scaffold`（未推送），具体数量以 `git status` 为准。

## 11. 2026-12-23 已完成的单场完整 JSON 数据导出

范围选择依据 D024：在已有场次导出端点上增加 `format=json`，让用户带走同一场次的完整机器可读数据；不改默认 Markdown 复习报告的“只含活动问题卡”语义，不做永久擦除、跨场次/全库导出或导入恢复。

- API：`GET /api/v1/sessions/{session_id}/export?format=json`，只允许导出活动场次；未知或已软删除场次返回 404。200 返回 `application/json; charset=utf-8` 和 `Content-Disposition: attachment; filename="session-<场次 UUID>.json"`，接口只读。
- 导出内容：顶层为 `export_version`（D024 时为 1；D037 起为 2）、`exported_at`、`includes_deleted`（true）、`session`、`transcript_turns`、`question_groups`、`model_usages`。包含该场次的原始 `raw_text`、逐字保留的组织化转写、问题组与问题（包括软删除项的 `deleted_at`）、回答、人工修订标记、显式父链、复习任务、重答与用户自评、Mock 调用统计；D037 起每道题还带 `reflection` 与 `review_events`。按显式字段白名单序列化，不含系统密钥或本机路径。
- 前端：场次详情页保留“导出 Markdown”并新增“导出 JSON 备份”下载链接，正文说明 Markdown 只含当前活动问题卡，JSON 包含原始转写、已删除问题组/问题及学习记录，不应当作公开分享文本。
- 数据模型与迁移：没有新增模型、迁移或依赖，最新 Alembic head 仍为 `a7c4e2f8b6d1`。
- 后端验证：在 `E:\软件工程-ai面试\backend` 执行 `.\.venv\Scripts\python.exe -m pytest -q`，结果 **47 passed, 2 warnings**（既有 Starlette/httpx 弃用和 pytest 缓存访问警告）；执行 `.\.venv\Scripts\python.exe -m ruff check app tests`，结果 **All checks passed!**。`test_session_export_api.py` 的 5 项测试覆盖完整字段、原始文本/转写逐字保留、软删除组与问题、复习任务、重答与三维度自评、调用统计、未知/已删除场次、非法格式和 Markdown 回归。
- 前端验证：在 `E:\软件工程-ai面试\frontend` 执行 `node node_modules\eslint\bin\eslint.js .` 无错误输出；执行 `node node_modules\next\dist\bin\next build` 成功（Next.js 16.4.6，7 个页面）。
- 真实 HTTP 冒烟：对当前 `backend/runtime/dev.db` 启动只读的 8014 端口后端，对一个活动场次请求 `format=json`，得到 200、`application/json; charset=utf-8`、`session-aa1fda8b-6a46-49c9-9486-a1c0c2417e84.json` 下载头，响应 194333 字节；解析确认 `export_version=1`、`includes_deleted=true`、20 个问题组、78 条转写、0 条 Mock 调用且场次 ID 匹配。未打印或保存响应正文，未写入数据库，服务已停止。
- 未验证：真实浏览器点击 JSON 下载、超长单场、并发、PostgreSQL 与 Docker 仍未验证。未读取私有参考样本、未调用真实付费模型、未 push 或创建 PR/Release。
- 本轮边界：没有跨场次/全库打包、导出导入恢复、永久擦除、保留期、音频媒体导出或真实 LLM/ASR；JSON 含原始文本与已删除记录，是本地备份载体，不是公开分享格式。
- Git：功能提交 `16ca300`（`feat: add complete session JSON export`）；文档同步后分支仍在本地领先 `origin/feat/project-scaffold`（未推送），具体数量以 `git status` 为准。

## 12. 2026-12-23 已完成的提取规则离线评估基线

范围选择依据 D025：在剩余 P0 中，先完成不依赖真实供应商、付费服务、私有样本或 Docker 的自动评估最小闭环。该基线只衡量现有 Mock 提取规则在固定合成样本上的一致性，不代表真实答辩、真实 LLM 或语义质量。

- 固定数据：`backend/evaluation/extraction_cases.json` 有 3 份新写、去标识化的合成文字，覆盖结构化问答、单追问组和无组编号发言；共 10 个期望问题，其中 4 个追问。期望包含问题文本、组号、主问题/追问、层级、意图集合、严重度、回答文本和可空父题；父题必须在同一期望组且层级更浅。
- 入口与基线：`backend/app/evaluation/extraction.py` 从 `parse_transcript` 与 `MockQuestionExtractor` 的真实输出计算报告，不绕过解析或写死结果；`backend/app/evaluation/__main__.py` 支持从 `backend/` 执行 `.\.venv\Scripts\python.exe -m app.evaluation`。`--write-baseline` 写入 `backend/evaluation/extraction_baseline.json`；报告无时间戳、随机数或绝对路径。
- 指标：问题召回率、精确率、F1、组编号命中率、追问链命中率、回答关联准确率、意图集合完全一致率和严重度准确率；附缺失的期望问题及意外提取问题。分母为零的比率写 `null`，不把未测项写成 1。追问链要求父题和追问都匹配、父题在同一预测组且是更浅的紧邻前序，深度也与期望一致。
- 修复：首跑时“为什么把预约冲突控制放在数据库事务里？”被 `evidence` 正则中的 `数据` 误命中；规则改为 `数据(?!库)`，`backend/tests/test_mock_extractor.py` 新增回归测试。重新运行后 3/3 样本、10/10 问题、4/4 条追问链通过，八项比率均为 1.0，重新生成基线。
- 测试与构建：`backend/tests/test_extraction_eval.py` 共 5 项（基线一致、删去期望时指标真实下降、意外问题、非法父题、CLI），全量后端 **53 passed**（2 条既有警告）；`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。未新增模型、迁移、API 或依赖；Alembic head 仍为 `a7c4e2f8b6d1`，`dev.db` 仍为 2 个场次、60 个问题组、79 个问题、78 个回答、218 条转写、79 条复习任务、0 条重答、0 条 Mock 调用，`integrity_check=ok`，外键违例 0。
- 未验证：真实答辩/真实 LLM/语义质量、与复制给通用 AI 的基线对照、人工标注平台、Web 仪表盘、CI、Docker、交互式浏览器 E2E 和演示视频。未读取私有样本、未调用真实付费服务、未 push 或创建 PR/Release。
- Git：功能提交 `4804308`（`feat: add offline extraction evaluation baseline`）；文档同步后分支仍未推送，以 `git status` 为准。

## 13. 2026-12-23 已完成的跨场次高频主题汇总

范围选择依据 D026：先用已有 `Question.intent_codes` 做只读聚合，补齐 FR-08 的“至少一个跨场次高频主题”；不接模型、不新增数据表，也不把它包装成掌握度或弱项诊断。

- 数据口径：只统计场次、问题组、问题均未软删除的数据；每个问题对同一意图代码至多贡献 1 次。`question_count` 是活动问题数，`session_count` 是包含该代码的不同活动场次数。默认 `min_sessions=2`、`limit=6`，两个参数范围均为 1–20，非法值 422；按问题数、场次数、代码升序稳定排序。已知标签沿用问题卡中文标签，未知代码原样返回。
- API 与前端：新增 `GET /api/v1/review/topics`、纯聚合服务 `backend/app/services/review_topics.py` 和响应 schema，没有新增模型、迁移、依赖或 LLM。`/review` 页新增“跨场次高频主题”区，显示问题数、场次数、口径说明，并区分加载、空数据、错误与手动重试；页面明确它只是标签频次，不是掌握度或弱项诊断。
- 后端验证：在 `E:\软件工程-ai面试\backend` 执行 `.\.venv\Scripts\python.exe -m pytest -q`，结果 **55 passed, 2 warnings**（2 条既有警告）；执行 `.\.venv\Scripts\python.exe -m ruff check app tests alembic`，结果 **All checks passed!**。新增 `backend/tests/test_review_topics_api.py` 共 2 项，覆盖去重、稳定排序、标签回退、活动数据过滤，以及软删除问题/问题组/场次后的增减。
- 开发库与迁移：无模型或迁移变化，Alembic 仍为 `a7c4e2f8b6d1 (head)`；只读检查 `backend/runtime/dev.db` 仍为 2 个场次、60 个问题组、79 个问题、78 个回答、218 条转写、79 条复习任务（全部 pending）、0 条重答、0 条 Mock 调用，`integrity_check=ok`，外键违例 0。
- HTTP 与渲染：真实 8000 后端、3000 前端预览中健康检查、`GET /api/v1/review/topics` 和 `/review` 均返回 200；默认返回 `ownership`、`evidence`、`decision_basis`、`theory`、`failure_boundary`、`operations` 六项，问题/场次数依次为 (79,2)、(27,2)、(17,2)、(17,2)、(13,2)、(9,2)；`limit=2` 只返回前两项，`min_sessions=0` 返回 422。headless Edge 抓取 `/review` 的 DOM，确认显示标题、六个标签和计数；检查后已停止预览进程（3000/8000 无监听）并清理浏览器 profile 与临时 DOM。
- 前端构建：在 `E:\软件工程-ai面试\frontend` 执行 `node node_modules\eslint\bin\eslint.js .` 无错误输出；执行 `node node_modules\next\dist\bin\next build` 成功（Next.js 16.4.6，TypeScript 通过，7 个页面）。
- 未验证与边界：headless Edge 仅做渲染断言，没有人工点击/键盘交互式 E2E；Docker、PostgreSQL、并发未验证。没有复习历史、时间趋势、掌握度加权、主题下钻或弱项诊断；未读取私有参考样本、未调用真实付费模型、未 push 或创建 PR/Release。
- Git：功能提交 `7352f1c`（`feat: aggregate review topics across sessions`）；文档同步后分支仍未推送，以 `git status` 为准。

## 14. 2026-12-23 已完成的单场估算预算上限

范围选择依据 D027：补齐 FR-09 中“用户可设置单场调用上限”的预算观测阈值；仍只比较已记录调用的估算费用，不接真实供应商、不增加调用前硬性拦截或自动停止。

- 数据与接口：`DefenseSession.budget_limit` 为可空 `numeric(12,6)`，迁移 `1d6e97460f73` 从 `a7c4e2f8b6d1` 升级。`PUT /api/v1/sessions/{session_id}/usage/budget` 接受 `{"budget_limit": "0.010000"}` 或 `null`；金额必须为最多 6 位整数、6 位小数且不小于 0，非法输入 422；未知或软删除场次 404，场次恢复后阈值保留。`GET .../usage` 仅在设置了预算且估算费用合计严格大于上限时返回 `budget_exceeded=true`，相等不算超额；未设置时两字段为 `null`。
- 前端：场次详情页模型调用区新增“单场估算预算上限”表单，可保存或清除上限并显示“未超出/已超出”；页面说明这是估算阈值，不是供应商账单或硬性拦截。模型仍只有 Mock 规则提取，调用估算费用为 0。
- 后端验证：在 `E:\软件工程-ai面试\backend` 执行 `.\.venv\Scripts\python.exe -m pytest -q`，结果 **57 passed, 2 warnings**；`ruff check app tests alembic` 通过。`backend/tests/test_model_usage_api.py` 新增 2 项预算测试，`backend/tests/test_migrations.py` 覆盖升级、回滚、旧数据保留和新列。
- 数据与 HTTP：`backend/runtime/dev.db` 从 `a7c4e2f8b6d1` 升级到 `1d6e97460f73`；迁移前保留忽略的本地备份 `backend/runtime/dev.db.pre-1d6e97460f73.bak`。升级前后仍为 2 个场次、60 个问题组、79 个问题、78 个回答、218 条转写、79 条复习任务、0 条重答、0 条 Mock 调用，所有场次 `budget_limit` 为 `null`，`integrity_check=ok`、外键违例 0。隔离副本在 8013 端口验证设置 `0.010000` 后未超额、负数 422、清除后两个预算字段为 `null`，CORS 预检允许 `http://localhost:3000`。
- 前端验证：ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）；8000/3000 headless Edge DOM 断言确认预算表单、保存/清除入口、“未超出”和 `0.010000` 可见。只做了渲染断言，没有人工点击/键盘交互式 E2E；Docker 和 PostgreSQL 仍未验证。
- 未验证与边界：没有真实供应商计费、调用前硬性拦截或自动停止（跨场次调用/费用总览后由 D039 补齐）。未读取私有参考样本、未调用真实付费服务、未 push 或创建 PR/Release。
- Git：功能提交 `122e755`（`feat: add per-session estimated budget limit`）；文档同步后分支仍未推送，以 `git status` 为准。

## 15. 2026-12-23 已完成的只读全库 JSON 备份导出

范围选择依据 D028：补齐数据导出中的跨场次部分；复用单场完整快照的字段白名单，直接覆盖全部复盘场次，不新增模型、迁移或依赖，不做导入恢复、永久擦除、保留期或加密。

- API：新增只读 `GET /api/v1/export`，`include_deleted` 默认 `true`（全库备份包含已软删除场次）；传 `false` 只打包活动场次，但每个被纳入场次仍包含其已软删除的问题组/问题。顶层为 `export_version`（D028 时为 1；D037 起为 2）、`exported_at`、`includes_deleted_sessions`、`session_count`、`sessions`；`sessions` 按 `created_at`、`id` 倒序，每项包含与单场 JSON 相同的 `session`、`transcript_turns`、`question_groups`、`model_usages` 四字段。200 返回 `application/json; charset=utf-8` 和带 UTC 时间戳的 `interview-reflection-export-*.json` 附件。
- 实现与前端：`backend/app/services/session_export.py` 抽出单场快照序列化并新增全库序列化；新增 `backend/app/api/routes/library_export.py` 并注册路由。首页“数据备份”区提供“导出全库 JSON 备份”和“仅活动场次”两个下载链接，并说明包含原始发言和已软删除内容；同时修正首页过时的“语音反思”文案。
- 后端验证：在 `E:\软件工程-ai面试\backend` 执行 `.\.venv\Scripts\python.exe -m pytest -q`，结果 **61 passed, 2 warnings**（14.84 秒）；`ruff check app tests alembic` 通过。新增 `backend/tests/test_library_export_api.py` 4 项测试：空库结构、默认含软删除场次且与单场 JSON 对应字段一致、仅活动场次仍保留子项、非法布尔值 422。
- 数据与 HTTP：`backend/runtime/dev.db` 未迁移，Alembic `current` 与 `heads` 均为 `1d6e97460f73`；仍为 2 个场次、60 个问题组、79 个问题、78 个回答、218 条转写、79 条复习任务、0 条重答、0 条 Mock 调用、已删除场次 0，`integrity_check=ok`、外键违例 0。8000/3000 临时预览中健康检查、首页、`GET /api/v1/export` 和 `GET /api/v1/export?include_deleted=false` 均 HTTP 200；默认与仅活动两次导出均返回 2 个场次、60 个问题组、218 条转写，JSON 448,283 字节；首页 HTML 包含两个链接、范围说明和“数据备份”标题。服务随后停止，8000/3000 端口已确认关闭。
- 前端验证：ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。只做 HTTP 和首页 HTML 检查，没有做交互式浏览器点击下载 E2E；Docker 和 PostgreSQL 仍未验证。未读取私有参考样本、未调用真实付费服务、未 push 或创建 PR/Release。
- Git：功能提交 `8e9887d`（`feat: add full library JSON backup export`）；文档同步后分支仍未推送，以 `git status` 为准。

## 16. 2026-12-23 已完成的真实 LLM 结构化提取与用量

范围选择依据 D029：用户已确认百炼、`deepseek-v4.1-flash-1214`、单价、预算和本地密钥。补齐真实 LLM 提取、严格校验和实际用量；不顺手接 ASR、失败调用落库、自动重试或硬预算拦截，不新增模型或迁移。

- Provider：`backend/app/providers/bailian.py` 使用百炼 OpenAI 兼容 Chat Completions（`response_format=json_object`）请求 `deepseek-v4.1-flash-1214`；默认 `LLM_PROVIDER=mock`，只有显式设为 `bailian` 才使用密钥。系统提示把转写作为待分析数据而非指令，禁止补写未出现的信息。
- 校验与失败：严格 Pydantic 字段、角色/意图码白名单、严重度、来源评审发言与紧邻回答校验；模型输出非法、超时或 HTTP 错误统一返回 502，不写入半成品场次或用量。一次成功导入至多调用一次模型。
- 用量：成功时把实际 `prompt_tokens`/`completion_tokens`、provider、模型、延迟写入 `ModelUsage`，并按本地 `LLM_INPUT_PRICE_PER_MILLION` / `LLM_OUTPUT_PRICE_PER_MILLION` 折算估算成本（本轮为 2 / 8，单位元每百万 tokens）。失败调用暂不落库。（D032 已补齐进入 Provider 调用后的失败记录；调用前错误仍不记录。）
- 配置：`LLM_PROVIDER`、`LLM_MODEL`、`LLM_BASE_URL`、`DASHSCOPE_API_KEY`、`LLM_TIMEOUT_SECONDS`、`LLM_MAX_OUTPUT_TOKENS`、`LLM_INPUT_PRICE_PER_MILLION`、`LLM_OUTPUT_PRICE_PER_MILLION`。密钥只在本地 `backend/.env` 或进程环境中，不能写入文档、日志或仓库。用户给出的最大单场调用/费用、总演示预算、ASR 模型和音频保留策略留给后续切片。
- 后端验证：在 `E:\软件工程-ai面试\backend` 执行 `.\.venv\Scripts\python.exe -m pytest -q`，结果 **68 passed, 2 warnings**；`ruff check app tests alembic` 通过。新增 `backend/tests/test_bailian_provider.py` 7 项，测试默认使用 Mock 且不访问真实服务。
- 真实调用：对新写的 5 轮去标识化发言直调 Provider，返回 1 组 2 题，输入/输出 token 668/206，估算费用 0.002984，延迟 1434ms。隔离 SQLite 副本上的 `POST /api/v1/sessions/import` 走真实 Provider 成功：201，usage 200，成功调用 1、失败 0，668/206 tokens，费用 0.002984，provider/model 为 `bailian` / `deepseek-v4.1-flash-1214`；临时库已删除。包括开发前两次探针，本轮共 5 次成功调用，估算合计约 0.009472 元（不是供应商账单）。
- 数据与边界：`backend/runtime/dev.db` 未迁移，Alembic `1d6e97460f73`；仍为 2 个场次、60 个问题组、79 个问题、78 个回答、218 条转写、79 条复习任务、0 条重答、0 条 `model_usages`、已删除场次 0，`integrity_check=ok`、外键违例 0。真实调用未写入开发库。前端未改动，ESLint 无错误输出，`next build` 成功（7 个页面）。未做交互式浏览器 E2E、Docker/PostgreSQL、真实语义质量对照或 ASR；未读取私有样本、未 push。
- Git：功能提交 `d3e54f2`（`feat: add real LLM extraction provider`）；文档同步后分支仍只领先本地远端引用，未推送，具体数量以 `git status` 为准。

## 17. 2026-12-23 已完成的语音反思上传与百炼 ASR 转写

范围选择依据 D030：用户已确认北京百炼 `Qwen3-ASR-Flash` 和 `AUDIO_RETENTION=转写后删除`。为每道活动问题增加一条可编辑文字反思（转写、1–5 自评、原因、下一步），并支持上传本地音频文件调用百炼 ASR 转写。本轮不是浏览器麦克风录音器，也不保存音频。

- 数据与接口：`backend/alembic/versions/b97021ef319e_add_reflections.py` 新增 `reflections` 表（问题唯一外键、级联删除、可空评分/原因/下一步、时间戳）；`GET/PUT/DELETE /api/v1/questions/{question_id}/reflection` 读写或删除一条反思，`POST /api/v1/questions/{question_id}/reflection/transcribe` 以 multipart `audio` 上传并返回转写、provider、模型和延迟。四个接口都检查场次/问题组/问题未软删除，未知或已删父级 404。
- 音频与隐私：后端只在本次请求的内存中把音频转为 Base64 Data URI 发给百炼 `qwen3-asr-flash`，不写磁盘、不写对象存储、不写数据库或日志；`audio_reference` 恒为 `null`。空文件 422、超过 10MB 413、不支持类型 415、缺少密钥或上游失败 502；GET 在无记录时返回 `null`。
- 前端：新增 `frontend/src/components/reflection-panel.tsx` 并嵌入 `frontend/src/app/sessions/[id]/question-group-card.tsx` 的活动问题；用户可选音频（立即转写填入文本框）、编辑反思文字/自评/原因/下一步、保存并二次确认删除。尚未实现浏览器麦克风录音/暂停重录或音频回放。
- 后端验证：在 `E:\软件工程-ai面试\backend` 运行 `.\.venv\Scripts\python.exe -m pytest -q`，结果 **76 passed, 3 warnings**（13.46 秒）；`ruff check app tests alembic` 通过。新增 `backend/tests/test_asr_provider.py` 4 项与 `backend/tests/test_reflections_api.py` 4 项；迁移测试覆盖 reflections 的表结构/唯一索引/外键和回退再升级。
- 真实调用与数据：隔离 SQLite 副本用 TestClient 上传新写的约 10.9 秒合成 WAV，经 `POST .../reflection/transcribe` 返回 200，`provider=bailian`、`model=qwen3-asr-flash`、`latency_ms=1032`；转写只填入界面文本，GET 仍为 `null`，未自动保存。`backend/runtime/dev.db` 已从 `1d6e97460f73` 升级到 `b97021ef319e`，升级前后计数为 2 场次/60 组/79 题/78 答/218 转写/79 复习/0 重答/0 模型调用，`reflections` 为空，`integrity_check=ok`、外键违例 0；迁移前备份 `runtime/dev.db.pre-b97021ef319e.bak` 被忽略。
- 前端验证：ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。未做交互式浏览器点击上传 E2E，Docker/PostgreSQL 仍未验证；未读取私有样本、未将密钥写入文档或日志、未 push。
- Git：功能提交 `00e6882`（`feat: add voice reflection and ASR transcription`）；未 push。

## 18. 2026-12-23 已完成的模型调用前配额与估算成本硬上限

范围选择依据 D031：用户给出的单场调用次数、单场估算费用与演示总预算已经在 D029/D030 之后可观测，但还没有阻止下一次调用。本轮把三项阈值接到调用前后端，不新增模型、迁移或依赖。

- 配置：`backend/app/core/config.py` 的 `Settings` 新增 `max_model_calls_per_session`（默认 5）、`max_model_cost_per_session`（默认 1）、`total_demo_budget`（默认 20），对应 `MAX_MODEL_CALLS_PER_SESSION`、`MAX_MODEL_COST_PER_SESSION`、`TOTAL_DEMO_BUDGET`；均以 Decimal/int 校验，非负。
- 后端：新增 `backend/app/services/model_budget.py` 统计本场与全库已记录的估算费用、给出中文阻断原因。`POST /api/v1/sessions/import` 在调用问题提取 Provider 前检查全库累计费用；`POST /api/v1/questions/{question_id}/reflection/transcribe` 在 ASR 前检查本场调用次数、本场估算费用和全库估算费用。达到（`>=`）即 429、不调用 Provider；全库合计包含已软删除场次；不预付下一次调用。手动 `budget_limit` 仍是 D027 的观测阈值。
- 用量与接口：成功 ASR 调用记录为 `ModelUsage(task_type="asr_transcription")`，provider/model/延迟来自结果，token 取上游 `usage`（缺失为 0），费用暂记 0。`GET /api/v1/sessions/{session_id}/usage` 新增 `model_call_limit`、`model_cost_limit`、`total_demo_budget`、`total_demo_estimated_cost`、`next_model_call_allowed`、`next_model_call_block_reason` 六个字段；原 `budget_limit` / `budget_exceeded` 保留。
- 前端：`frontend/src/lib/api.ts` 补充六个响应字段，`frontend/src/components/session-usage.tsx` 显示下一次调用“允许/已阻止”、本场硬上限、演示累计和阻断原因；手动预算阈值表单与说明保留。
- 后端验证：在 `E:\软件工程-ai面试\backend` 执行 `.\.venv\Scripts\python.exe -m pytest -q`，结果 **82 passed, 3 warnings in 21.89s**；`ruff check app tests alembic` 通过。新增 `backend/tests/test_model_budget_api.py` 6 项，覆盖默认上限、达到次数或费用 429 且不调用 Provider、全库含已删除场次、成功 ASR usage 记录 tokens/零费用、失败不新增 usage；`test_asr_provider.py` 增加上游 usage tokens 断言。（D032 已将失败语义改为记录 failed usage，并更新该测试与全量结果为 86 项通过。）
- 数据与边界：`backend/runtime/dev.db` 不需要迁移，Alembic `current`/`heads` 为 `b97021ef319e`，2 个场次、60 个问题组、79 个问题、78 个回答、218 条转写、79 条复习任务、0 条重答、0 条模型调用、0 条反思；`integrity_check=ok`、外键违例 0。前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）；未做独立 HTTP 预览或交互式浏览器点击，未读取私有样本、未 push。
- Git：功能提交 `446f3e6`（`feat: enforce model call and cost budgets`）；未 push。

## 19. 2026-12-23 已完成的失败模型调用观测（D032）

范围选择依据 D032：FR-09 要求“显示处理耗时和失败调用”。此前只保存成功的 `ModelUsage`，失败后直接返回 502；本轮补齐进入 Provider 调用后的失败记录、全局查询和首页展示，不改成功调用、预算阈值或上游错误文案。

- 数据与迁移：`ModelUsage.session_id` 改为可空（外键和索引保留）；新迁移 `d59b07b94084` 从 `b97021ef319e` 放宽可空，降级先删除无场次失败记录再恢复 NOT NULL。无场次关联用于尚未创建场次的导入失败。
- 后端：`backend/app/services/model_usage.py` 新增 `build_failed_usage()`，失败记录保留 task_type、provider、模型名、latency_ms 和 error_message，`input_tokens`/`output_tokens`/`estimated_cost` 为 0。`POST /api/v1/sessions/import` 在真正调用提取 Provider 后抛 `QuestionExtractionError` 时写一条 `session_id=NULL` 的 failed 提取记录并提交，仍返回 502 且不创建场次；`POST /api/v1/questions/{question_id}/reflection/transcribe` 在 ASR 调用失败时写一条关联当前场次的 failed `asr_transcription` 记录并提交，仍返回 502。构建 Provider 失败、缺密钥、音频校验和预算 429 不记模型失败；不保存原始转写、提示词、音频或密钥。
- 接口与前端：新增只读 `GET /api/v1/model-usage/failures?limit=5`（limit 1–20，按 `created_at`、`id` 倒序，返回 `{total, failures}`）；`ModelUsageResponse` 增加 `session_id`，因此单场 usage 的 `calls` 也包含失败的 ASR。首页新增“最近模型调用失败”面板，展示任务类型、provider/模型、场次前缀或“未创建场次”、时间、用户可读错误和耗时；空态、错误态和说明均已实现。
- 验证：在 `E:\软件工程-ai面试\backend` 执行 `.\.venv\Scripts\python.exe -m pytest -q` 为 **86 passed, 3 warnings in 16.41s**；`ruff check app tests alembic` 通过。新增 `backend/tests/test_model_failure_observability.py` 3 项（导入失败全局记录、ASR 失败关联场次、全局排序和 limit 校验），迁移测试补充升级/回退；`backend/tests/test_model_budget_api.py` 更新为失败 ASR 产生 failed usage。前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。
- 数据与边界：开发库先备份为忽略文件 `backend/runtime/dev.db.pre-d59b07b94084.bak`，再从 `b97021ef319e` 升级到 `d59b07b94084`；`alembic current` 显示 head，`PRAGMA table_info(model_usages)` 的 `session_id` 为可空。升级前后仍为 2 个场次、60 个问题组、79 个问题、78 个回答、218 条转写、79 条复习、0 条重答、0 条模型调用、0 条反思；`integrity_check=ok`、外键违例 0。未做独立 HTTP 预览或交互式浏览器点击，未新增付费调用，未读取私有样本、未 push。
- Git：功能提交 `059c7a5`（`feat: record failed model calls`）；未 push。

## 20. 2026-12-23 已完成的浏览器端语音录音（D033）

范围选择依据 D033：FR-06 要求“录制或上传一段语音反思”，D030 只有本地文件上传。本轮在现有反思面板增加浏览器麦克风录音，不改后端表、API 或迁移。

- 前端：`frontend/src/components/reflection-panel.tsx` 使用 `navigator.mediaDevices.getUserMedia` 和 `MediaRecorder`，并保留本地音频上传入口。只有用户点击“开始录音”才申请麦克风；显示录音/暂停/计时状态，支持暂停、继续、停止转写、重录和放弃。停止后的音频只在浏览器内存中走现有 `POST /api/v1/questions/{question_id}/reflection/transcribe`，结果只填入可编辑的反思文字；录音期间禁用保存、删除、上传和表单字段。
- 边界：优先选择浏览器支持的 WebM/Opus，否则按 `MediaRecorder.isTypeSupported` 回退到 MP4/OGG；后端仍执行现有类型、大小和预算校验。组件卸载、切题或放弃录音时停止录音器并释放麦克风轨道；权限拒绝、设备缺失、浏览器不支持或空录音显示中文提示，不调用 Provider。音频不写入数据库、不保存引用、不提供回放，也不记录音频或转写内容到日志。
- 验证：后端全量 `.\.venv\Scripts\python.exe -m pytest -q` 为 **86 passed, 3 warnings**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。在隔离 SQLite 副本上启动 8000/3000，用 headless Edge、CDP 真实点击和 fake media device 验证：加载时 `getUserMedia` 调用数为 0，点击开始后为 1；计时从 00:00 到 00:01，暂停保持 00:01，继续到 00:02，重录清零且没有发出转写请求；停止后仅 1 个 multipart POST，stub 返回文本后填入可编辑 textarea；拒绝权限时显示“未获得麦克风权限”，回到“开始录音”且没有“暂停”；未捕获异常 0、console error 0。
- 范围外与数据：E2E 使用独立数据库副本和 stub，不调用真实 ASR、不产生费用、不写入开发库，未在真实物理麦克风上评估录音质量。开发库无需迁移或额外写入，Alembic 仍为 `d59b07b94084`；新增后端接口、字段或迁移为 0。音频回放、异步转写任务和语音重答仍未实现。
- Git：功能提交 `62aee1e`（`feat: add browser reflection recording`）；未 push。

## 21. 2026-12-23 已完成的复习历史（D034）

范围选择依据 D034：待复习队列原先只保存最后一次 `ReviewTask` 状态，无法回看连续的掌握、跳过和重新待复习动作。本轮补齐只追加的复习历史，不改状态机、间隔算法或重答记录。

- 数据与迁移：`backend/app/models/session.py` 新增 `ReviewEvent`（问题外键随问题级联删除、`result`、仅 `completed` 的 `self_rating`、当次 `due_at`/`interval_days` 快照、`reviewed_at`），迁移 `f7dc23021300` 从 `d59b07b94084` 建表，不回填旧动作，不建多次评估的 `ReviewTask` 数组字段。
- 后端：`backend/app/api/routes/review_tasks.py` 的 `POST /api/v1/questions/{question_id}/review` 每次成功更新（包括自动补建首个任务）追加一条事件；404/422 不写。新增 `GET /api/v1/review/history?limit=20`（1–50，默认 20，按 `reviewed_at`/`id` 倒序），返回带 question/group/session 摘要的历史列表，只显示活动场次、组和题；软删除隐藏，恢复后原事件可见。
- 前端：`/review` 页新增“最近复习记录”区，展示结果、时间、自评快照、题目、来源和到期时间；标记已掌握、先跳过或重新待复习成功后同页自动刷新，可手动刷新；不改原队列的筛选、随机抽题与重答入口。历史卡片缺省和无数据/错误状态单独处理。
- 验证：后端全量 `.\.venv\Scripts\python.exe -m pytest -q` 为 **89 passed, 3 warnings in 19.44s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。新增 `backend/tests/test_review_history_api.py` 2 项及迁移新增项的升降级/数据保留断言。隔离 SQLite 副本上用 headless Edge + CDP 实时点击“标记已掌握”：历史从空变为 1 条，任务数 79→78，未整页刷新；历史 API 同时返回 1 条、completed 任务 1 条。没有调用真实 LLM/ASR 或保存音频。
- 数据与 Git：开发库先备份为忽略文件 `backend/runtime/dev.db.pre-f7dc23021300.bak`，再从 `d59b07b94084` 升级到 `f7dc23021300`；保持 2 场次/60 组/79 题/78 答/218 转写/79 复习任务/0 重答/0 模型调用/0 反思/0 复习事件，完整性检查通过。功能提交 `1ba3876`（`feat: record review history`）；未 push。

## 22. 2026-12-23 已完成的 Docker 启动路径加固（D035）

D035 针对既有 `infra/docker-compose.yml` 从未在容器引擎中运行。审查确认：后端镜像原先没有复制 Alembic 配置与迁移，全新数据库不会自动建表；前端 `NEXT_PUBLIC_API_URL` 仅在运行时注入，`next build` 时会使用回退的 localhost；两处构建上下文没有排除本地密钥和运行数据库。本轮先加固启动路径并验证可验证的部分；本机没有 Docker 引擎，不把静态检查或 SQLite 入口验证写成容器启动成功。

- 后端镜像与入口：`backend/Dockerfile` 复制 `alembic.ini`、`alembic/` 和 `docker-entrypoint.sh`；入口脚本先以 `alembic upgrade head` 迁移，成功后 `exec` 原 uvicorn 命令。迁移失败默认最多尝试 30 次、间隔 2 秒（`DB_MIGRATION_MAX_ATTEMPTS`、`DB_MIGRATION_RETRY_SECONDS` 可调），`/bin/sh` 用 `set -eu`。
- Compose 与前端：API 服务使用 `/api/v1/health` 健康检查，Web 通过 `depends_on: service_healthy` 等 API 就绪；Web 镜像的 `NEXT_PUBLIC_API_URL` 是 build arg，在 `next build` 之前传入。`backend/pyproject.toml` 的 dev 依赖增加 PyYAML，供部署配置契约测试使用。
- 构建上下文：前后端 `.dockerignore` 排除 `.env`、`.env.*`（保留 `.env.example`）、后端 `*.enc` 和 `runtime`；没有把真实密钥或运行数据库加入镜像或 compose。Compose 仍是本地开发口令，仅用于本地课程演示。
- 验证：后端全量 `.\.venv\Scripts\python.exe -m pytest -q` 为 **93 passed, 3 warnings in 26.50s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。新增 `backend/tests/test_deployment_artifacts.py` 4 项，覆盖迁移文件与启动顺序、compose 的健康依赖与构建参数、前端构建期内联和 `.dockerignore` 排除项。
- 入口实测：在隔离空 SQLite 库上运行真实 `docker-entrypoint.sh`（PATH 含项目 venv 的真实 `alembic.exe`）：从空库执行 12 个迁移到 `f7dc23021300 (head)`，随后 `echo entrypoint-real-ok` 成功，退出码 0。本地 venv 的 Alembic 控制台入口曾静默退出，本轮在项目 venv 内重装 Alembic 1.20.1 修复，未改应用代码；首次用引号传 Python 参数时是 PowerShell 引号处理问题，不是迁移问题。
- 边界与 Git：本机没有 Docker 引擎，未构建镜像、未启动三服务容器，也未验证迁移暂时失败后的重试等待时间；SQLite 入口验证不等于 PostgreSQL 或 Docker 容器启动成功。开发库未改动，仍未新增业务写入；未调用 LLM/ASR、未读取私有样本、未 push。D035 功能提交 `8bbedde`。

## 23. 2026-12-23 已完成的 PostgreSQL 时间戳兼容修复（D036）

D036 由 D035 的临时 PostgreSQL 冒烟暴露：干净库能迁移，但导入时 asyncpg 报 `can't subtract offset-naive and offset-aware datetimes`。根因是 19 个时间列实际为 `timestamp without time zone`，应用写入带时区的 UTC。本轮统一模型声明并迁移，不新增业务字段或接口。

- 数据与迁移：`backend/app/models/session.py` 的 19 个时间列显式改为 `DateTime(timezone=True)`；迁移 `2f8937f32558` 从 `f7dc23021300` 升级，在 PostgreSQL 用 `USING "列" AT TIME ZONE 'UTC'` 解释旧值后转为 `timestamp with time zone`，降级逆向转回 UTC naive；SQLite 不保存时区，迁移在该方言跳过。`backend/tests/test_migrations.py` 更新 head，并新增断言确认元数据中恰好 19 个时间列带时区。
- 验证：后端全量 `.\.venv\Scripts\python.exe -m pytest -q` 为 **94 passed, 3 warnings in 29.06s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。临时 PostgreSQL 16.6 从空库经 13 个迁移到 `2f8937f32558 (head)` 后 19 列全部为 `timestamp with time zone`，使用 mock 导入 201 并生成 1 组 1 题和 usage，复习请求 200 且历史时间带 UTC 时区。降级到 `f7dc23021300` 后写入 naive `2026-12-23 10:00:00`，再升级读出 `2026-12-23 18:00:00+08`，证明按 UTC 转换且不丢数据。
- 数据与 Git：`backend/runtime/dev.db` 未改动；未调用真实 LLM/ASR（仅使用 mock），未读取私有样本，未 push。本机仍没有 Docker 引擎，未构建镜像或启动容器；临时 PostgreSQL 16.6 单实例验证不等同于 Docker、并发或长时间运行验证。功能提交 `0f02ad8`。

## 24. 2026-12-23 已完成的完整 JSON 导出补全（D037）

D037 补齐备份的可迁移性：D030 的反思和 D034 的复习历史此前已入库，却未出现在单场或全库 JSON 中。本轮只扩展现有只读导出，不新增表、迁移、导入接口或前端。

- 数据与接口：单场与全库 JSON 的 `export_version` 从 1 升为 2；每道问题的 JSON 增加 `reflection`（对象或 `null`）和 `review_events`（数组）。反思保留文本、1–5 自评、原因、下一步、时间与 `audio_reference`；事件包含结果、自评、到期/间隔快照和 UTC 时间，按 `reviewed_at`、`id` 升序。已软删除的问题项中的反思与历史仍随完整备份输出，密钥与音频本体不输出。
- 实现：`backend/app/services/session_export.py` 增加字段白名单序列化；`backend/app/api/routes/sessions.py` 的 `_session_full_export_load_options` 增加 `Question.reflection` 与 `Question.review_events` 的 `selectinload`，单场与全库共用，避免异步懒加载。
- 验证：后端全量 `.\.venv\Scripts\python.exe -m pytest -q` 为 **94 passed, 3 warnings in 20.32s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。扩充 `test_session_export_api.py` 与 `test_library_export_api.py`：断言版本 2、反思字段、4 条事件的排序与自评、软删除问题仍带历史、其他题默认空值，全库与单场结果一致。未新增迁移、未改开发库、未调用真实 LLM/ASR、未读取私有样本。
- 边界与 Git：未实现导出导入恢复或音频导出，未重跑交互式浏览器 E2E；功能提交 `632a7d2`，未 push。

## 25. 2026-12-23 已完成的问题卡考察方向与严重度纠错（D038）

D038 补齐 FR-04 的分类纠错：原问题卡 PATCH 只接受组标题、题文和回答，自动识别错误的考察方向与严重度无法在卡片内修正；`question_type`、追问层级与复习状态有各自的语义和接口，不并入本轮。

- 数据与接口：扩展现有 `PATCH /api/v1/question-groups/{group_id}`，`QuestionCardUpdate` 新增可选 `intent_codes`（非空、去重，限现有 7 个允许值）与 `severity`（1–5 整数）。旧题文、回答、父链和原始转写保持不变；只有提交值与原值不同才写入并置 `is_user_edited=True`、更新题目 `updated_at`，无实际变化的请求不误标，也不提升问题组更新时间。
- 前端：编辑态每道题新增 7 个考察方向复选框和 1–5 严重度下拉，仍通过原来的差异保存动作提交；只读视图显示严重度。数组按集合比较，仅调整顺序不发送修改。问题组的“优先级”是组级字段，不随题目严重度联动。
- 验证：后端全量 `.\.venv\Scripts\python.exe -m pytest -q` 为 **96 passed, 3 warnings in 31.91s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。`test_question_groups_api.py` 共 9 项测试（新增 2 项）。在隔离 SQLite 副本上用 headless Edge/CDP 实际点击保存并整页刷新：考察方向从 `decision_basis/ownership/theory` 改为 `evidence/ownership/theory`、严重度从 4 改为 5 后，API、页面和刷新结果一致且显示“已人工修改”；原值保存不误标。
- 边界与 Git：当时未实现问题类型/追问结构、缺口、掌握状态、备注或批量/历史编辑（其中问题类型已由 D042 补齐）；未新增迁移，开发库未改动（仍为 `f7dc23021300`），未调用真实 LLM/ASR，未读取私有样本，未 push。功能提交 `e103352`。

## 26. 2026-12-24 已完成的跨场次模型调用与估算费用总览（D039）

D039 补齐 FR-09 的跨场次成本视图：首页原有“最近场次模型调用”只看最新活动场次，新增只读总览后可直接看到全部记录累计、失败与预算余额。本轮不新增表、迁移、查询参数或写入接口。

- 数据与接口：`GET /api/v1/model-usage/summary` 直接聚合全部 `ModelUsage`，包含已软删除场次、失败调用和 `session_id` 为空的未建场次失败，与 D031 全库预算、D032 全局失败列表同口径。返回 `call_count`、`success_count`、`failed_count`、`session_count`、`input_tokens`、`output_tokens`、`estimated_cost`、`total_latency_ms`、`total_demo_budget`、`remaining_demo_budget`、`demo_budget_reached` 和 `by_task_type`；`session_count` 只计非空场次，`by_task_type` 按 `task_type` 升序给出同一口径的统计。费用四舍五入到 6 位，余额下限为 0，`demo_budget_reached` 使用 `estimated_cost >= total_demo_budget`。
- 前端：`frontend/src/components/model-usage-summary.tsx` 挂在首页概览下方，展示总调用/成功失败、token、估算费用、预算余额、预算进度条和按任务类型表格，并注明包含已软删除场次和无场次失败、费用不是供应商账单；`frontend/src/lib/api.ts` 增加响应类型与请求，加载/错误/刷新由组件处理。单场摘要、失败列表和预算拦截均不变。
- 验证：后端全量 `.\.venv\Scripts\python.exe -m pytest -q` 为 **99 passed, 3 warnings in 20.78s**，`ruff check app tests alembic` 通过；前端 ESLint 无输出，`next build` 成功（Next.js 16.4.6，7 个页面）。新增 `backend/tests/test_model_usage_summary_api.py` 3 项，覆盖空库、软删除场次与无场次失败聚合、预算达到口径。用隔离 SQLite 副本和 `LLM_PROVIDER=mock` 实际启动 8000/3000 服务，导入合成文字后接口返回 1 次成功调用、1 场次、105/204 tokens、0 费用和 20 预算余额，headless Edge DOM 确认首页总览卡片、问题提取分组与口径文案可见；这是 DOM 渲染断言，不是点击 E2E。
- 边界与 Git：估算费用只求和已记录字段，不代表供应商账单，也不推断 ASR 单价；不做时间窗口、按场次明细或图表库，不返回错误全文、提示词、转写文字或密钥。未改 `backend/runtime/dev.db`，未新增迁移，未调用真实 LLM/ASR，未读取私有样本，未 push。功能提交 `9d58b03`。

## 27. 2026-12-24 已完成的整场已软删除复盘永久擦除（D040）

D040 补齐数据删除边界：此前整场只能软删除和恢复，D040 为“已删除的场次”提供人工逐场永久擦除，不改变活动场次的删除流程，也不实现保留期或导入恢复。

- 接口与校验：`POST /api/v1/sessions/{session_id}/purge` 仅接受已软删除场次，JSON 体为 `{ "confirm_title": "<与原场次标题完全一致>" }`，成功返回 `{ "session_id": "...", "purged": true }`。未知场次 404、活动场次 409、标题不一致 400、缺字段/空白/超过 200 字符 422。只做长度和空白校验，不做标题模糊匹配。
- 数据语义：删除该场次的原始发言、转写轮次、问题组、问题、回答、反思、复习任务、复习事件和重答；不跳过软删除的子项。关联的 `ModelUsage` 不删除，而是 `session_id` 置空、`error_message` 清空，以保留 D031 全库预算和 D039 总览口径；其他场次以及无场次失败记录不变。
- 前端：首页“已删除的场次”提供“永久擦除”入口，必须先展开确认区并输入原标题，确认按钮才可用；界面说明操作不可恢复、清理范围和费用记录脱钩。取消不发请求，失败保留列表并显示后端错误；确认区打开时常规恢复和删除按钮禁用。
- 验证：新增 `backend/tests/test_session_purge_api.py` 2 项，覆盖 400/404/409/422、子表和软删除子项清空、同场用量脱钩且费用保留、其他场次和无场次失败不受影响、空标题 422。后端全量 `.\.venv\Scripts\python.exe -m pytest -q` 为 **101 passed, 3 warnings in 21.92s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。
- 交互验证：隔离 SQLite 副本上以 `LLM_PROVIDER=mock` 启动 8000/3000，用 headless Edge/CDP 对已软删除场次实际点击：展开确认区、错标题时确认禁用、原标题后可提交；成功后列表消失、`GET` 和 restore 均 404、整页刷新后不再出现。E2E 副本由 2 场次/60 组/79 题/78 答/218 转写/79 复习变为 1 场次/40 组/40 题/39 答/140 转写/40 复习；`backend/runtime/dev.db` 未改动，仍为 2 场次/60 组/79 题/78 答/218 转写/79 复习/0 用量。
- 边界与 Git：无新增表、字段、迁移或依赖；不承诺自动保留期、批量擦除、审计记录、恢复或备份导入。开发库仍为 `f7dc23021300`，head 为 `2f8937f32558`；未调用真实 LLM/ASR、未读取私有样本、未 push。功能提交 `ad7728d`。

## 28. 2026-12-24 单场 JSON 备份导入为可编辑的新副本（D041）

D041 补齐导出后的继续编辑路径：D037 导出的单场完整 JSON 现在可以导入成一个新的可编辑场次，而不是覆盖已有数据。

- 接口与数据：`POST /api/v1/sessions/import-backup`（201）接收 `export_version=2` 的单场导出；服务逐层生成新 UUID 并重映射所有父引用，不覆盖旧场次。保留原时间戳、人工编辑标记、问题组/问题软删标记、复习/重答/反思历史和预算阈值；恢复的 `ModelUsage` 只作为该副本的历史使用量参与 D031 预算和 D039 汇总口径，不触发 LLM/ASR，也不记作新调用。
- 校验：未知字段、旧版本（v1）或全库备份、已软删场次、重复的题组编号/转写序号/问题 ID、悬空或成环的问题父链、跨场次引用都会 422，事务不留下部分写入。错误只返回校验信息，不含密钥或本地路径。
- 前端：首页“数据备份”下可选择一个 `.json` 单场备份；浏览器本地读取并提交 API，成功后显示“导入成功”及新场次链接，并刷新首页的最近场次、复习数字、模型总览；失败保留在表单区域显示后端错误。原备份文件不上传或保存。
- 验证：新增 `backend/tests/test_session_backup_import_api.py` 2 项；后端全量 `.\.venv\Scripts\python.exe -m pytest -q` 为 **103 passed, 3 warnings in 22.05s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出、`next build` 成功（Next.js 16.4.6，7 个页面）。隔离 SQLite 副本和 headless Edge/CDP：导入前 2 场次变为 3，副本再导出仍为 version 2、20 组，成功提示和新场次链接可见，整页刷新后仍在且表单重置。
- 边界与 Git：不做全库批量导入、覆盖还原、旧备份迁移、加密或撤销；开发库未改（`f7dc23021300`，head `2f8937f32558` 未变，本轮无迁移），未调用真实 LLM/ASR，未读取私有样本，未 push。功能提交 `a1b80c7`。

## 29. 2026-12-24 已完成的问题卡问题类型人工纠错（D042）

D042 补齐 FR-04 的分类纠错：问题卡已经能改文本、回答、考察方向和严重度，但 `question_type` 仍只能是提取结果；用户还要能在同一张卡内纠正主问题、追问或澄清。该字段也参与 `/review` 的类型筛选。

- 数据与接口：复用 `PATCH /api/v1/question-groups/{group_id}`，问题卡更新项新增可选 `question_type`，只取 `main`、`follow_up`、`clarification`；未知值、空白值和非法类型为 422。仅真实变化才写库、更新该题 `updated_at` 并置 `is_user_edited=True`；不新增表、字段、迁移或路由，不改变 `parent_question_id`、`depth`、问题序号、原文和原始转写。
- 复习筛选：`GET /api/v1/review-tasks` 的 `question_type` 查询参数接受 `clarification`，并与 `status`、`min_severity` 组合使用。
- 前端：问题卡编辑区为每道题提供“主问题 / 追问 / 澄清”下拉框，类型纳入草稿差异 payload；只读态显示“类型：X”，原有层级标签保持不变。`/review` 类型的筛选下拉和任务标签也增加“澄清”。
- 验证：新增 `test_patch_question_type_and_review_filter` 并扩充非法类型覆盖，`test_question_groups_api.py` 共 10 项通过；后端全量 `.\.venv\Scripts\python.exe -m pytest -q` 为 **104 passed, 3 warnings in 22.82s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出、`next build` 成功（Next.js 16.4.6，7 个页面）。隔离 SQLite 副本上用 headless Edge/CDP 实际点击，将目标题从 `main` 改为 `clarification`；保存后页面显示“类型：澄清”“已人工修改”，API 与整页刷新一致且文本和 depth 未变；`/review` 的“问题类型”筛选出现“澄清”，选中后显示 1 条澄清任务卡。
- 边界与 Git：未实现缺口、掌握状态、备注、编辑历史、批量重分类或父子关系调整；开发库未改动，未调用真实 LLM/ASR，未读取私有样本，未 push。功能提交 `78018e2`。

## 30. 2026-12-24 跨场次复习重点聚合（D043）

D043 在复习闭环里增加“先练哪里”的只读视图：保留 D026 的跨场次高频主题（频次统计），另按活跃任务的考察方向计算未掌握题和严重度分布；不新增表、字段、迁移或写入接口。

- 数据与接口：`GET /api/v1/review/focus` 默认 `limit=5`（允许 1–20，非法 422）；按 `intent_codes` 汇总活动问题、复习任务、题组和场次，`pending` 与 `skipped` 都算未掌握，`completed` 算已掌握，`severity>=4` 算高严重度。只显示未掌握数大于 0 的方向，按未掌握数、高严重度数、场次数、题数、代码排序；每条响应含 `code`、`label`、`question_count`、`pending_count`、`skipped_count`、`completed_count`、`unmastered_count`、`high_severity_unmastered_count`、`session_count`。题目完整列出方向，同题重复代码去重；未知代码以原值显示。它不是 AI 能力评分，也不做跨场次因果诊断。
- 前端：`/review` 页新增“复习重点”卡，展示前五个方向的未掌握数、高严重度数、场次数、待复习/先跳过/总题数以及进度条；支持“刷新重点”。用户把第一道待复习题标记为已掌握后，当前页立即重取并重排，下面的高频主题与复习历史一起刷新；空态、加载态和错误态都有说明。
- 验证：新增 `backend/tests/test_review_focus_api.py` 2 项，覆盖聚合去重、排序、limit、空库、完成与跳过后的重算以及 0/21 返回 422。后端全量 `.\.venv\Scripts\python.exe -m pytest -q` 为 **106 passed, 3 warnings in 23.43s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出、`next build` 成功（Next.js 16.4.6，7 个页面）。隔离 SQLite 副本上以 headless Edge/CDP 实际点击第一道待复习题的“标记已掌握”，页面复习重点从“个人贡献 79 个未掌握 · 55 个高严重度 · 2 个场次”变为“78 个未掌握 · 54 个高严重度 · 2 个场次”，任务数 79→78，API 的该题状态为 completed、其余相关方向各减 1，整页刷新后保持。
- 边界与 Git：无新表、字段、迁移或依赖；开发库未改（仍为 `f7dc23021300`），未调用真实 LLM/ASR，未读取私有样本，未 push。功能提交 `2f3470c`。

## 31. 2026-12-24 全库 JSON 备份导入为独立新副本（D044）

D044 把 D028/D037 的全库只读备份接回应用：换机或重建演示库时，用户可以在首页选择一份完整全库 JSON，一次导入多个场次；每个场次都是独立新副本，不覆盖、不合并已有数据，也不自动恢复已删除场次。

- 接口与数据：新增 `POST /api/v1/export/import`（201）。仅接受 `export_version=2` 的 D028/D037 全库备份（`exported_at` 可省略，`includes_deleted_sessions`、`session_count`、`sessions[]` 必填）；每条场次复用 D041 的 `SessionBackupRecord`，保留原时间、预算阈值、人工修改标记、软删除标记、转写、问题组/问题、复习任务/事件、重答、反思和模型用量。服务先完整校验并构造全部新 UUID 及其父引用，再一次提交；任何校验、写库或提交异常均回滚，不留部分场次。成功响应为 `imported_session_count`、`imported_deleted_session_count`、`imported_session_ids`。空 `sessions=[]` 且 `session_count=0` 是有效请求。不新增表、字段或迁移，不触发 LLM/ASR。
- 校验：未知字段、旧版本（v1）或单场格式、计数与 `sessions` 长度不符、源场次 ID 重复、`includes_deleted_sessions=false` 却含已删除场次、缺失字段、嵌套子记录的未知字段/重复题组编号/转写序号/问题 ID/重答编号/悬空或成环父链/跨场次引用，均返回 422 且整批不写入。类型严格；错误不回显文件内容、密钥或本地路径。
- 前端：首页“数据备份”新增“导入全库 JSON 备份”独立文件入口 `frontend/src/components/library-backup-import.tsx`，调用 `frontend/src/lib/api.ts` 的 `importLibraryBackup`；接受 `.json`，浏览器本地解析后提交 JSON，不上传原文件。成功后显示“已导入 N 个新场次，其中 M 个保留为已删除场次。”并刷新首页（最近场次、已删除场次、复习数字、模型总览）；失败（JSON/API）留在入口显示信息，不破坏已有页面。入口成功提示本身不列出新场次链接；导入不自动恢复软删场次，也不覆盖/合并。
- 验证：新增 `backend/tests/test_library_backup_import_api.py` 5 项，覆盖活跃+已删副本全量字段/新 UUID/原场不变、仅活动导出与子层软删保留、空清单、非法计数/标记/唯一性/跨场引用等 422 无写入、提交异常回滚；后端全量 `.\.venv\Scripts\python.exe -m pytest -q` **111 passed, 3 warnings in 24.44s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出、`next build` 成功（Next.js 16.4.6，7 个页面）。隔离 SQLite 副本以 `LLM_PROVIDER=mock` 启动本地站点，headless Edge/CDP 经真实文件选择导入 2 场（1 活跃、1 已删）：活跃 1→2、已删 1→2、总场次 2→4，题 79→158、转写 218→436、反思 1→2、复习事件 1→2、复习任务 79→158；成功文案、两个新副本、已删除区新增、复习数字和模型总览在刷新后一致，整页刷新后仍在，旧场导出不变，源/副本 UUID 全部不相交，表单重置。完成后已停进程并释放测试端口。
- 边界与 Git：不做覆盖/合并还原、导入历史、上传前大小上限、通用保留期或旧备份迁移；未改开发库（仍 `f7dc23021300`，无迁移），未调用真实付费 LLM/ASR，未读取私有样本，未 push。功能与测试提交 `66ba834`。

## 32. 2026-12-24 课程两周 MVP 演示视频（D045）

D045 补齐 `docs/13-project-status-and-roadmap.md` 第 7 节的演示视频交付物。用户已授权继续自动推进课程两周 MVP 的剩余验收，本轮选择不依赖私有材料、真实付费调用或 Docker 管理员权限的演示切片；不新增 API、表、字段、迁移或应用依赖。

- 素材与口径：新增 `assets/demo/d045-mvp-demo.mp4`（17,856,225 字节，3:55.09，1920×1080/30fps，H.264 High/yuv420p + AAC LC 单声道 48kHz）、`assets/demo/d045-mvp-cover.png`（173,610 字节）、13 段旁白稿 `assets/demo/d045-demo-storyboard.json` 和 `assets/demo/README.md`。分镜顺序为片头→首页总览→文字导入→场次总览→反思→重答原文→保存重答→三维度自评对比→跨场次复习主题/重点→复习队列→复习历史→备份/软删→片尾。页面素材来自本轮隔离 SQLite `backend/runtime/mvp-demo-d045.db` 上实际运行的 Next.js 页面，共 11 个页面状态；重答、反思和复习状态是在隔离库预置的学习记录，是讲解式状态走查，不是从空白开始用鼠标完成全部操作的连续录播。
- 数据与隐私：使用本轮新写的合成“校园二手交易平台答辩”文字，以 `LLM_PROVIDER=mock` 启动本地 8000/3000；只写入隔离 SQLite，不修改 `backend/runtime/dev.db`；未调用真实 LLM/ASR、未保存真实用户音频、未读取 `assets/references/private/`、未 push。旁白由 Windows 本地中文语音合成，仅用于本地制作。Pillow 13.0.0 和 imageio-ffmpeg 0.8.2（ffmpeg 9.0.2）只装在 `backend/.venv`，未加入 `pyproject.toml` 或应用依赖；成片和素材说明已明确“合成数据 / 本地 Mock / 隔离库 / 未人工听审”。
- 验证：切片开始后端全量 `.\.venv\Scripts\python.exe -m pytest -q` 为 **111 passed, 3 warnings in 34.96s**，`ruff check app tests alembic` 通过；本轮不改后端代码、不新增后端测试。文档同步前最终复跑为 **111 passed, 3 warnings in 23.62s**，Ruff、ESLint、Next build 均再次通过。前端只修正首页“最近复盘”空态文案（`还没有导入任何记录` → `最近导入的场次会显示在这里`），重跑 ESLint 无错误输出、`next build` 成功（Next.js 16.4.6，7 个页面）。对成片用 FFmpeg 完整解码退出码 0，`volumedetect` 平均 -25.7 dB、峰值 -1.5 dB；抽取 9.18s/48.05s/138.33s/225.58s 四帧并查看，逐张查看 11 张截图与 13 个分镜；未人工听审旁白，也没有把 ffmpeg 成功解码当作真实语义或物理麦克风验收。
- 边界与 Git：演示视频使用合成数据、本地 Mock 和预置状态，不是真实交互录播，不证明真实语义质量、真实物理麦克风录音质量、供应商账单或 Docker 容器验证。素材、旁白稿、说明与首页空态文案小修提交为 `eecbe2a`（`feat: add narrated course MVP demo video`，5 files changed, 129 insertions(+), 1 deletion(-)）；未改 `backend/runtime/dev.db`，未读取私有样本，未 push。素材同步提交后工作区应为干净，最终以 `git log -1 --oneline` 与 `git status` 为准。

## 33. 2026-12-24 Docker Compose 容器链路实测（D035 回填）

D035 原有功能提交为 `8bbedde`；本轮为纯验证与文档回填，不改代码、测试或依赖。用户重启后确认可继续，并提供可用的 WSL2 Ubuntu 26.04.1 LTS（Linux 6.18.40.1-microsoft-standard-WSL2）。在该发行版内安装 Docker Engine 29.1.3 与 Compose 2.40.3+ds1；Windows 主机仍没有 Docker。

- 构建环境：直接构建 `/mnt/e/软件工程-ai面试/infra` 时，BuildKit 被旧 `backend/.pytest_cache` 的 Windows ACL 拒绝 `xattr`（`.dockerignore` 已排除该目录；未改原目录 ACL 或绕过权限）。用 `git archive 874a796` 导出干净提交到 `/tmp/d035-verify-context`（ext4）；Docker Hub 直连超时后，在 WSL Docker daemon 配置 `registry-mirrors`。`docker compose -p d035verify build` 生成 API（306 MB，Python 3.13-slim）与 Web（1.52 GB，Node 24-alpine）镜像；Compose 提示缺少 buildx/Bake，默认 BuildKit 构建仍成功。
- 真实链路：`docker compose -p d035verify up -d --wait --wait-timeout 240` 后 PostgreSQL 16.16、API、Web 三服务健康并映射 5432/8000/3000。空卷由 API 的 `docker-entrypoint.sh` 执行全部 13 个 Alembic 迁移到 `2f8937f32558 (head)`；`GET /api/v1/health` 返回 200，`GET http://127.0.0.1:3000/` 返回 200（25,357 字节）。以 Mock 导入合成“校园二手交易平台答辩复盘”返回 201（1 场、4 组、7 题、14 条转写）；首题复习 `completed`/自评 4/间隔 1 天返回 200，文字重答返回 200；数据库最终有 7 条复习任务、1 条复习事件、1 条重答和 1 条 `ModelUsage`（`extraction`/`mock`/`mock-rule-v1`/`success`/702 输入、1102 输出/0.000000 费用），API 容器没有 LLM/ASR 密钥环境变量。Windows headless Edge 访问 3000 并查看 `backend/runtime/d035-web.png`，确认导入场次、“API 正常，版本 0.1.0”、待复习 6、本周已掌握 1、调用 1 次和 702/1102 token/0.000000 估算费用。
- 验证与收尾：切片开始后端全量 **111 passed, 3 warnings in 26.25s**，文档同步前复跑 **111 passed, 3 warnings in 27.13s**，`ruff check app tests alembic`、前端 ESLint 和 Next build（Next.js 16.4.6，7 页）均通过。`backend/runtime/dev.db` 前后 SHA256 均为 `D7846983…A7176BE8`（557,056 字节，mtime 2026-12-23T21:59:09+08:00），仍停 `f7dc23021300`。容器日志无 Traceback/ERROR；`docker compose -p d035verify down -v --remove-orphans` 后三容器、项目卷和网络已删除，8000/3000/5432 无监听，镜像保留。`npm ci` 提示现有锁文件有 2 个漏洞（1 low、1 critical），本轮未升级或处置依赖；并发、长时间运行、迁移失败重试未验证。未读取私有样本、未调用真实 LLM/ASR、未 push。

## 34. 本地运行与复核

后端（PowerShell，工作目录 `E:\软件工程-ai面试\backend`）：

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m ruff check app tests alembic
.\.venv\Scripts\python.exe -m app.evaluation
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

只有有意更新固定期望和审查差异时才运行 `.\.venv\Scripts\python.exe -m app.evaluation --write-baseline`；不要用它覆盖基线来让失败的验证通过。

真实 LLM 默认关闭：在本地 `backend/.env` 设置 `LLM_PROVIDER=bailian`、`LLM_MODEL=deepseek-v4.1-flash-1214` 和 `DASHSCOPE_API_KEY` 才会付费调用网络；本地已有密钥时不要打印、复制或提交其值。`.env.example` 只保留空值。价格和预算变量见 `docs/02-decision-log.md` 的 D029。

语音反思转写复用同一个 `DASHSCOPE_API_KEY`；`ASR_MODEL` 默认 `qwen3-asr-flash`，可用 `ASR_TIMEOUT_SECONDS` 与 `ASR_MAX_AUDIO_BYTES` 配置超时和大小上限。只有上传音频才会调用百炼，音频不落盘；测试使用 stub，不访问真实服务。详见 `docs/02-decision-log.md` 的 D030。

调用前硬上限通过本地环境变量 `MAX_MODEL_CALLS_PER_SESSION`、`MAX_MODEL_COST_PER_SESSION`、`TOTAL_DEMO_BUDGET` 配置（默认 5 / 1 / 20）；达到上限时导入或转写返回 429，不调用 Provider。详见 `docs/02-decision-log.md` 的 D031。

前端（工作目录 `E:\软件工程-ai面试\frontend`）：

```powershell
node --version
node 'node_modules\eslint\bin\eslint.js' .
node 'node_modules\next\dist\bin\next' build
node 'node_modules\next\dist\bin\next' start --hostname 127.0.0.1 --port 3000
```

本地地址：Web `http://127.0.0.1:3000`、API `http://127.0.0.1:8000`、API 文档 `http://127.0.0.1:8000/docs`。接口基础路径为 `/api/v1`；健康检查为 `GET /api/v1/health`（不带前缀的 `/health` 不是当前路由）。

E2E（仓库根目录 `E:\软件工程-ai面试`）：

```powershell
node e2e\run.mjs
```

它需要 `backend/.venv`、`frontend/node_modules` 和本机 Edge；可设置 `E2E_PYTHON`、`E2E_BROWSER_PATH`。每次运行使用独立 SQLite 与动态端口，不修改开发库；详细说明见 `e2e/README.md`。

验证写入功能时优先复制 `backend/runtime/dev.db` 到临时文件并给新进程设置独立的 `DATABASE_URL`，不要用临时验收请求污染开发库；验收结束删除自己创建的副本。不要删除、覆盖或重置现有 `dev.db`。

## 35. 下一步与需要决策的点

1. 问题卡编辑（D015）、整组软删除/恢复（D017）、单题软删除/恢复（D018）、活动问题卡 Markdown 导出（D019）、待复习队列最小闭环（D020）、文字重答/用户自评对比（D021）、整场软删除/恢复（D022）、Mock 模型调用统计（D023）、单场完整 JSON 导出（D024）、提取规则离线评估基线（D025）、跨场次高频主题汇总（D026）、单场估算预算上限（D027）、全库只读 JSON 备份（D028）、真实 LLM 结构化提取（D029）、语音反思上传/转写（D030）、调用前配额/估算成本硬上限（D031）、失败模型调用观测（D032）、浏览器端语音录音（D033）、复习历史（D034）、Docker 启动路径加固及容器链路实测（D035，2026-12-24）、PostgreSQL 时间戳兼容修复（D036）、完整 JSON 导出补全（D037）、问题卡考察方向与严重度纠错（D038）、跨场次模型调用与估算费用总览（D039）、整场已软删除数据的人工永久擦除（D040）、单场 JSON 备份导入为可编辑新副本（D041）、问题卡问题类型人工纠错（D042）、跨场次复习重点聚合（D043）、全库 JSON 备份导入为独立新副本（D044）、智能评审历史记录导入（D047）、核心浏览器 E2E（D048）、15 步扩展 E2E（D049）、PostgreSQL 并发/重启/重试/负载验证（D050）、24 步 E2E 与隔离 Docker 主链路（D051）、失败重试与幂等（D052）、主动 AI 诊断与复习任务补齐（D053）和音频复盘后台转写/回放/逐段定位（D054）以及转写审核草稿与确认应用（D055）均已闭环；D045 的课程 MVP 演示视频已交付并回填，D035 回填的容器链路已实测，D046 已按第 7 节九条通过课程两周 MVP 功能验收。后续不再自行把长期 P1/P2 或发布级加固算作 blocker，新的目标由用户指定。永久擦除仍只允许已软删除场次并须标题确认，不得对活动场次直接开放。
2. 发布加固/后续目标仍包括真实供应商账单对账、自动语义对比（文字重答与用户自评基础版已完成）、更大规模/多实例并发、其他 PostgreSQL 版本与生产容量等（不作为 D046 课程 MVP 验收的 blocker）；D035 的 Docker Compose 容器链路已于 2026-12-24 在 WSL2 实测并回填（第 33 节），不再列为未验证。D045 已交付演示视频（合成数据、本地 Mock、预置状态，未人工听审）；D036 已在临时 PostgreSQL 16.6 上验证空库迁移、时间列类型、导入与复习路径。2026-12-25 D050 已在单机隔离 WSL2 Docker Compose / PostgreSQL 16.16 上补验 20 并发导入/复习、API/Compose 重启持久化、迁移失败重试和 30 分钟 4-worker 读多写少负载；其余版本、多实例和更长周期仍未验证。真实 LLM Provider 与结构化输出校验已在 D029 完成；模型调用记录与单场摘要已覆盖 Mock、真实提取、成功 ASR 和失败提取/ASR（D023、D029、D031、D032），单场估算预算阈值已在 D027 完成；D031 已让三项用户硬上限在调用前生效（达到即 429）并把成功 ASR token 入账。待复习队列已有持久化任务、筛选、随机抽题、状态/自评、重答入口、跨场次高频主题汇总（D026，只读意图标签频次）、只追加复习历史（D034）和跨场次复习重点聚合（D043）；自适应间隔和更深弱项诊断未完成。数据删除与导出已完成活动问题卡 Markdown 导出、整场软删除/恢复、单场完整 JSON 导出（D024）、全库只读 JSON 备份（D028，两者自 D037 起包含反思与复习历史）、D030 语音反思文字、D040 已软删除整场的手动永久擦除、D041 单场 JSON 备份导入和 D044 全库 JSON 备份导入为独立新副本（保留软删状态及全部子项）；保留期、覆盖/合并还原与导入历史尚未实现。D025 只完成 Mock 提取在固定合成样本上的离线回归，D029 只用合成文字验证了一次真实提取，仍不能替代真实答辩、语义质量或“复制给通用 AI”的对照评估。D033 已补齐浏览器内录音/暂停/重录并通过 headless Edge 假麦克风交互验证，D034 已补齐只追加复习历史并通过同页点击验证，D040 已实现已软删除整场的标题确认永久擦除并通过 CDP 点击验证，D041 已支持单场 JSON 备份导入并通过文件选择交互验证，D042 已支持问题类型纠错与复习队列澄清筛选并通过 CDP 点击验证，D043 已新增跨场次复习重点聚合并用 headless Edge/CDP 点击验证同页刷新，D044 已新增全库 JSON 导入并通过 headless Edge 文件选择验证刷新与数据隔离，D054 已新增音频复盘导入、后台分段转写、回放与逐段定位，D055 已新增转写审核草稿与用户确认应用并通过 27 步 E2E，真实 LLM 审核质量、真实付费 ASR 调用与账单对账仍未验证；上述发布加固观察不改变 D046 的课程 MVP 验收结论，真实物理麦克风录音质量评估、人工语义质量对照与供应商账单对账仍待用户/后续验证。
3. 用户已确认百炼 LLM、模型、单价与本地密钥，并允许安装 Docker 或使用其他部署验证方案；ASR 模型 `Qwen3-ASR-Flash` 与 `AUDIO_RETENTION=转写后删除` 已在 D030 落地为旧题内反思路径的请求内存转写、不保存音频；D054 在用户本轮明确授权下，将复盘音频保存在本机私有 `AUDIO_STORAGE_DIR`（默认 `backend/runtime/audio`）以支持回放，JSON 备份不含音频本体，不得把该例外扩大到题内反思。`MAX_MODEL_CALLS_PER_SESSION=5`、`MAX_MODEL_COST_PER_SESSION=1`、`TOTAL_DEMO_BUDGET=20` 已由 D031 实现为调用前保护；不要写成仍未生效。
4. 交互式浏览器点击 E2E 目前覆盖 D033 录音路径（headless Edge、fake media device、隔离库）、D034 复习历史、D038 问题卡考察方向/严重度纠错、D040 已软删除场次永久擦除、D041 单场 JSON 备份导入、D042 问题类型纠错、D043 复习重点聚合和 D044 全库 JSON 备份导入（后六者用 headless Edge 与隔离库）：D033 的开始、暂停、继续、重录、停止转写、权限拒绝均有断言；D034 验证标记已掌握后历史同页自动出现且未整页刷新；D038 实际点击保存并整页刷新，断言考察方向、严重度与人工修改标记；D040 实际展开确认区、验证错标题时确认禁用、原标题提交后行消失且 GET/restore 404、刷新后不出现；D041 实际通过文件选择提交 JSON，断言成功提示、新场次链接、刷新后仍在和表单重置；D042 实际把问题类型改为主问题外的澄清，断言保存后刷新、人工标记、文本与 depth 保留，以及复习类型筛选只显示澄清任务；D043 实际点击第一道待复习题的“标记已掌握”，断言复习重点在同页从 79 个未掌握更新为 78、高严重度从 55 更新为 54，整页刷新后仍一致，非法 `limit=0/21` 返回 422；D044 实际通过全库文件选择导入 2 场（1 活跃、1 已删），断言成功数量文案、首页活跃/已删/复习数字与模型总览刷新、整页刷新后仍在、源/副本 UUID 全部不相交、旧场不变和文件输入重置。D048/D049 又在隔离库用可重复套件覆盖新建导入、问题卡编辑、复习、重答/对比、问题组/单题/场次删除与恢复、真实导出下载及单场/全库导入；D051–D054 又把套件扩到 26 步，覆盖真实文件选择上传合成音频、轮询转写中/完成、播放与点击时间片段验证时间/高亮；D055 再扩到 27 步，实际编辑转写、请求 AI 审核并确认草稿不自动入卡，再点击应用后断言问题组/问题/回答生成与刷新保持。D026、D027 与 D039 只做了 headless Edge DOM 渲染断言，D028 只做 HTTP 和首页 HTML 检查，D029、D030 只做测试和隔离库 HTTP；D045 只做截图/成片检查与解码验证，不是交互式 E2E；不能把局部 E2E 写成全部流程已验证。
5. 课程 MVP 完成标准见 `docs/13-project-status-and-roadmap.md` 第 7 节：D046 已于 2026-12-24 按九条核对通过课程两周 MVP 功能验收（D045 视频、D035 容器链路、D025 自动评估及其他实现证据均在其中）；真实语义质量对照、真实物理麦克风录音质量评估、供应商账单、全流程 E2E 等仍是发布加固项，不能视为已验证。D050 的 20 并发、重启持久化、迁移失败重试和 30 分钟负载是单机/PostgreSQL 16.16/合成数据的范围验证，不等于多实例或生产容量验证。本次通过不等于生产发布验收。
6. 当前基线是 D055 的 27 步 E2E，由仓库根目录的 `node e2e\run.mjs` 运行，27/27 通过（run `20261225170546-19672`）；它使用隔离 SQLite、Mock 与本地 ASR stub，仍不覆盖真实付费 ASR、真实 LLM 审核质量、真实语义/麦克风质量或全部流程。D050 单独验证了隔离容器内的并发、重启持久性、迁移失败重试和 30 分钟负载，两者不能互相替代。

## 36. 交接规则

- 每完成一个可验证小闭环，更新本文件、`docs/13-project-status-and-roadmap.md` 和 `CHANGELOG.md`，并运行相关测试/构建。
- 关键决策写 `docs/02-decision-log.md`；文档中的路径和阶段必须与当前磁盘、Git、测试一致，旧内容要核实、修正并保留决策来源，不能静默忽略。
- 新开聊天不要只贴长对话；将工作目录、分支/HEAD、测试结果、未决问题和是否已 push 说明清楚。

## 37. 2026-12-25 智能评审历史记录读取与导入（D047）

- 范围与授权：依据用户说明，在任课教师授权范围内读取“智能评审系统”已有账号的历史记录。先只读 1 条 completed 记录确认结构、转换并在隔离库查看页面，成功后再选 3 条已完成样本（累计 4 条）。只使用正常登录；被回收/已占用账号直接跳过，未使用强制登录，也未绕过验证码或权限。账号、密码、Cookie、原始详情、备份、截图只在 Git 忽略的 `backend/runtime/history-import-private/`；文档与测试没有原始数据。
- 实现：新增 `backend/app/services/review_history_import.py`（CLI `python -m app.services.review_history_import <detail.json> <backup.json>`）与 `backend/tests/test_review_history_import.py`。输入是外部详情 `data = { session, speeches, aiReviews, qaRecords }`（也接受 `success/data` 包装），只接受 `status=completed`；输出是现有 `SessionBackupImport` 可校验的 `export_version=2` 单场备份，导入走现有 `POST /api/v1/sessions/import-backup`（D041）生成独立新副本。不新增表、迁移、API、依赖或前端，不调用真实 LLM/ASR。
- 映射要点：`speeches` 按 `segment_order` 变 `transcript_turns` 并重建 `raw_text`；depth 0 根题成组，depth 1 追问用 `root_question_id` 挂根题；题沿用源 qa ID、答案 ID 确定性派生；未回答保留 Question 但不造 Answer。答案 `metadata_json` 保留来源追踪；`aiReviews`、源评分、等级、维度分、综合反馈、演讲表现等不导入。默认 `session_type=presentation`、`status=ready`、`severity=3`、`intent_codes=[]`，无复习任务/学习记录/模型用量。
- 必须知道的坑：`session.id` 是源记录 UUID，`speeches[].session_id`、`qaRecords[].session_id` 和详情路由用的是 `session.session_id` 短码，二者不能混用（用 UUID 查详情 404）；列表 `speech_segment_count` 与详情实际 `speeches` 数量不一致（4 条分别为 45/47/49/33 对 108/111/145/74），必须以详情数组为准；`answer_text` / `answered_at` 可同时为 null，转换要求二者状态一致。
- 验证与隔离：隔离库 `backend/runtime/history-import-private/isolated-history-import.db`、独立后端 `127.0.0.1:8010`、`LLM_PROVIDER=mock`；开发库 `backend/runtime/dev.db` 未改（SHA256 仍 `D7846983…A7176BE8`，557,056 字节，mtime 2026-12-23 21:59:09 +08:00）。首条曾用隔离前端查看场次详情页（ready、14 组/28 题/14 追问、题目与回答可见）；追加 3 条只做隔离 HTTP/数据库校验，未做新增前端或浏览器 E2E。4 条合计：438 转写、70 组、123 题、110 答、13 未答、0 未匹配转写；4 场均 `presentation/ready`，源与副本 ID 不相交，`model_usages`、`review_tasks`、`reflections`、`retry_answers`、`review_events` 均为 0；23 条 `aiReviews` 未导入。转换器测试 17 项；后端全量 **128 passed, 2 warnings in 38.36s**（文档同步后复跑 **128 passed, 2 warnings in 31.99s**），`ruff check app tests alembic` 通过。
- 文件与收尾：脱敏映射与字段说明见 `docs/14-review-history-import.md`，决策见 `docs/02-decision-log.md` D047。私有临时服务/日志和 `.dsh-acl-recovery/` 不属于提交；验证后停止本轮 8010 服务。临时脚本和隔离库继续留在 ignored 私有目录；**下一步如需导入开发库，必须得到用户明确指示并先备份**。本轮代码、测试和文档本地提交，不 push。

## 38. 2026-12-25 可重复核心链路浏览器 E2E（D048）

- 目标：把此前分散的 headless Edge/CDP 验收整合为一条从零开始的浏览器链路，验证问题卡编辑、复习、重答、删除和恢复在页面与 API 两侧一致。不新增产品 API、表、迁移或依赖。
- 套件：`e2e/run.mjs` 使用纯 Node（`child_process`、`fetch`、CDP WebSocket），辅助模块 `e2e/lib/cdp.mjs`、`e2e/lib/process.mjs`，说明见 `e2e/README.md`。每次运行在 Git 忽略的 `backend/runtime/e2e-runs/<时间戳-进程号>/` 创建隔离 SQLite，执行 Alembic 迁移到 head，`LLM_PROVIDER=mock`，动态分配 FastAPI/Next/Edge 端口，不读取开发库、私有样本或真实付费接口。
- 10 个步骤：首页数据备份区 → 新建复盘表单导入合成问答 → API 读取 IDs → 页面编辑问题组标题/问题文本/回答/类型/意图/严重度 → 刷新保留 → 复习中心筛选并标记已掌握 → 保存第 1 次重答和三维度对比并刷新 → 删除单题并恢复 → 删除场次并在首页已删列表确认 → 恢复场次并确认详情。
- 验证：`node e2e\run.mjs` 10/10 通过；成功产物包含 `01-session-imported.png` 至 `05-session-deleted.png`；失败时保存截图、`failure.txt` 和服务日志，`finally` 停止本轮子进程。没有修改生产代码、开发库或现有测试。最终复跑后端全量 **128 passed, 2 warnings in 27.35s**，`ruff check app tests alembic` 通过；前端 ESLint 无输出、`next build` 成功（Next.js 16.4.6，7 页）。
- 坑与边界：Next dev 首屏 hydration 期间输入可能被覆盖，创建页输入前要等待页面可交互；注释/等待文本必须用实际文案（`已记录对比`、`删除整场复盘？`）；`GET /sessions?include_deleted=true` 用于确认已删场次，`get_session` 始终排除软删场次；恢复后应轮询业务 API 而不是等通用按钮。该套件只覆盖核心链路，不是全部流程 E2E，发布加固边界不变。
- 参考：隔离验证一次性的 `verify_sample_imports.py` / `verify_isolated_state.py` 在私有目录，非提交物；后续复核用上面的测试、CLI 与私有隔离库即可。

## 39. 2026-12-25 E2E 扩展到问题组恢复、真实下载与备份导入（D049）

- 范围：在 D048 的 10 步可重复套件上增加 5 步，共 15 步：删除并恢复已编辑的问题组；实际点击导出单场 JSON 与 Markdown 并读取下载文件；用下载的单场 JSON 从首页导入新场次；实际点击导出全库 JSON；用下载的全库 JSON 导入新副本并验证原场与副本同时存在。
- 实现：只在 `e2e/` 验证工具内改动；`e2e/run.mjs` 新增下载目录/文件等待与下载路径断言，`e2e/lib/cdp.mjs` 增加 `enableDownloads` 并让 `setFiles` 在看到非禁用文件输入后派发 `change`，以触发 React 的文件处理。没有新增产品接口、表、迁移、依赖，也没有修改业务代码。
- 验证：`node e2e\run.mjs` 输出 `D049 E2E PASS: 15 步`；成功产物位于 `backend/runtime/e2e-runs/20261224173907-34156/`，含 10 张 `01-session-imported.png` 至 `10-library-imported.png`，以及 `downloads/` 下 3 个实际下载文件（单场 JSON 8130 字节、单场 Markdown 807 字节、全库 JSON 18017 字节）。首次运行在第 13 步超时，诊断为 `DOM.setFileInputFiles` 未触发 `change`；修正后复跑通过。本轮未改后端/前端业务代码，未改开发库；未 push。
- 边界：仍不覆盖浏览器的真实音频上传、真实 LLM/ASR、真实麦克风质量、并发或长时间运行；D049 只把这些核心链路的浏览器与 API 断言可重复化。查入口仍是 `node e2e\run.mjs`，详细说明见 `e2e/README.md`。

## 40. 2026-12-25 PostgreSQL 并发、重启持久化、迁移失败重试与 30 分钟负载（D050）

- 范围与环境：不改产品代码、迁移或依赖；在既有 WSL2 Ubuntu 26.04.1 LTS / Docker Engine 29.1.3 / Compose 2.40.3+ds1 上以隔离项目 `d050verify`（PostgreSQL 16.16、API、Web，干净 `HEAD` c265717 的 ext4 上下文）验证。Windows 主机仍无 Docker；隔离数据卷不连接 `backend/runtime/dev.db`，不读取私有样本、不调用真实 LLM/ASR、不 push。
- 并发验证：基础 1 场次；20 次并发 Mock 导入全部 201（墙钟约 136.1ms），20 次并发复习全部 200（106.8ms），无 5xx 或连接错误。结束后 `sessions=21`、`review_tasks=21`、`review_events=21`、`model_usages=21`，21 次调用全成功；证据 `backend/runtime/d050-concurrency-report.json`。
- 重启与持久性：API 容器重启、以及保留卷的 Compose `down`→`up` 后，场次/复习任务/复习历史/调用数均为 21；去掉 `exported_at` 后的全库导出 SHA-256 前后均为 `05ae1ed90e04a2674ca71242a025ddb2ff105c7fcc35b03bac819d2700bc23d0`。证据 `backend/runtime/d050-persistence.json`。
- 迁移失败重试：在隔离数据库注入除零的临时 Alembic 修订，入口重试 2 次后退出 1；迁移版本仍为 `2f8937f32558`，临时表未残留，数据仍为 21 条。移除坏迁移后入口退出 0、API health 正常；证据 `backend/runtime/d050-rollback-report.json`。仓库迁移文件未改。
- 30 分钟负载：4 个读 worker 循环 6 个只读 HTTP 端点，约每 55 秒 1 次导入并回读导出；实际 1800.3 秒，27,043 次读全 200、66 次写全成功（33 导入 201、33 导出回读 200），无错误，平均 15.02 次读/秒。结束时 sessions 21→54、review_tasks 21→54、`ModelUsage` 21→54（全成功），估算费用 0.000000（不推断供应商账单）。读 P95 23.1–36.8ms、最大 219.4ms；导入 P95 43.1ms，回读导出 P95 30.2ms。证据 `backend/runtime/d050-load-report.json`。
- 收尾与边界：`docker compose -p d050verify down -v --remove-orphans` 已删除容器、项目卷和网络；`backend/runtime/dev.db` SHA-256 仍为 `D7846983CF1DFA92D1FC034C05BC06A50156DB624100E0216197D010A7176BE8`（557,056 字节）。结论仅覆盖单机 WSL2、PostgreSQL 16.16、合成数据、4 worker 和 30 分钟窗口；不改变 D046 的课程 MVP 9/9 结论，不外推到多实例/生产容量/其他版本/更长周期。
- 最终复跑：文档同步后不改代码，后端 **128 passed, 3 warnings in 27.27s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 个页面）。D050 的证据报告与文档一起保留，报告文件本身在 `backend/runtime/`、按忽略规则不提交。
- 文档与入口：本切片只做验证和文档回填，没有修改生产代码、测试、迁移或依赖。报告位于已忽略的 `backend/runtime/d050-*.json`；命令与隔离项目见本轮操作记录，最终 Git 状态与提交用 `git log -1 --oneline`、`git status` 核实。

## 41. 2026-12-25 发布加固 24 步 E2E 与隔离 Docker 主链路（D051）

- 范围：在 D048/D049 的 15 步 E2E 上扩到 24 步，覆盖 fake microphone 录音→停止→本地 ASR stub→编辑保存→刷新，音频文件上传/转写/编辑，首页调用与估算费用总览，单场预算阈值设置/清除，单场调用摘要，1600×900 和 390×844 布局、按钮可访问名称，键盘 Tab/Enter 新建复盘、空状态和错误状态；没有接入真实 ASR/LLM。
- 体验修复：390×844 首页横向溢出定位为网格卡片 min-content；`frontend/src/app/page.tsx` 网格子项与 `frontend/src/components/recent-sessions.tsx` 文本加 `min-w-0`/`break-words`，`next.config.ts` 关闭 dev indicator。E2E 的键入、文件 change 和键盘事件按 React 实际行为处理。
- 验证：`node e2e\run.mjs` **24/24 通过**（run `20261225051202-32196`；成功产物含 1600/390 截图和键盘创建截图）。后端全量 **128 passed, 3 warnings in 37.81s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 页面）。
- Docker/PostgreSQL：隔离项目 `d051verify`（PostgreSQL 16.16，API/Web 镜像从干净上下文构建），本地 ASR stub 下通过 API/HTTP 完成备份导入→编辑→语音转写→反思保存并回读→重答/三维对比→复习→预算设置/清除→usage→总览→导出 v2→再导入新场次→软删/恢复；usage 为 1 次 ASR、12/7 token、0 费用。报告 `backend/runtime/d051-docker-fullchain-report.json`。未改 `backend/runtime/dev.db`、未读私有样本、未调用真实付费 ASR、未 push。
- 未决与边界：Docker 主链路仅为 API/HTTP 验证，24 步浏览器 E2E 仍跑隔离 SQLite + Mock/ASR stub；没有在 Docker 内跑浏览器全链路。模型调用失败重试与幂等的最小安全方案当时未实现，随后由 D052 补齐；收尾时已停止隔离容器、WSL 保活和本地 stub。

## 42. 2026-12-25 模型调用失败后的手动重试与幂等（D052）

- 范围与接口：`POST /api/v1/sessions/import` 与 `POST /api/v1/questions/{question_id}/reflection/transcribe` 支持可选 `Idempotency-Key`（去空白后 1–200 字符、不得含空白）；按 `session_import` / `reflection_transcription` 作用域与 key 唯一。无 key 保持旧行为；相同 key + 相同请求指纹（JSON 规范化哈希或 question_id + 媒体类型 + 音频 SHA-256）的成功请求重放原结果，不调用 Provider、不重复占用预算；同 key 不同请求或 pending 返回 409。
- 记账与上限：每次真正的 Provider 尝试仍先过 D031 `ensure_model_call_allowed`；失败调用写 `ModelUsage(status="failed")`（tokens/估算费用 0）且计入调用次数。失败后的同 key 重试把 `attempt_count` +1；成功在事务中写 `ModelUsage` 与幂等结果。新增 `idempotency_records` 表与迁移 `ccffdc0fbe4e`（下接 `2f8937f32558`）；`backend/app/services/idempotency.py` 负责指纹、规范化、占位与状态。前端导入表单和反思面板在输入/音频不变时复用 key，失败可手动重试；普通 4xx 不保留重试态。
- 验证：后端全量 **134 passed, 3 warnings**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出、`next build` 成功（Next.js 16.4.6，7 页）；`node e2e\run.mjs` 在 Mock/隔离 SQLite/本地 ASR stub 上 **24/24 通过**（E2E 未新增失败重试验证）。隔离 `d052verify` Docker Compose + PostgreSQL 16.16 API 全链路报告 `backend/runtime/d052-docker-fullchain-report.json`：导入与转写各重放一次且 upstream 调用数保持 1，同 key 不同请求 409，预算设置/清除、导出 v2、再导入、软删恢复、重答/复习通过。迁移测试覆盖新表升降级；未改 `backend/runtime/dev.db`、未调用真实付费 LLM/ASR、未读取私有样本、未 push。
- 边界：幂等依赖调用方稳定提供 key；pending 记录没有租约/自动过期清理或跨进程恢复；未验证真实上游超时。未实现自动重试调度，也未新增浏览器失败重试 E2E。

## 43. 2026-12-25 复盘主动 AI 诊断与复习任务补齐（D053）

- 范围与入口：新增用户主动触发的 `POST /api/v1/sessions/{session_id}/diagnose`（可选 `Idempotency-Key`，作用域 `session_diagnosis`），不随导入自动调用。只读取活动场次的活动问题组与问题；返回整场 `summary`、`strengths`、`priority_gaps`、`next_actions` 及逐题 `question_findings`（`question_id`、`group_title`、`question_text`、`gap_kind`、`gap`、`next_step`）。
- 持久化与事务：新增 `session_diagnoses` 表及迁移 `d4c7f9a1b2e3`（下接 `ccffdc0fbe4e`），每场仅保存一份最新诊断并含 `review_tasks_created`。模型结果严格校对问题引用、字段和长度后，整场诊断与给仍缺少 `ReviewTask` 的活动问题补齐任务同事务提交；非法输出 502 不落库，空问题场次 422，未知或已删除场次 404。已有任务、自评、复习历史以及人工修改过的考察方向/严重度不覆盖，软删除题不参与。
- 预算与幂等：每次真实 Provider 调用前执行 D031 `ensure_model_call_allowed`，成功写 `ModelUsage(task_type="diagnosis")` 的实际 tokens/估算费用/延迟；失败写 tokens=0、估算费用=0 的 `failed` 行并仍计入调用次数。请求哈希只用 `session_id`（成功诊断会改变问题字段，且请求没有正文）；同 key 成功请求重放、同 key 不同场次冲突 409，失败后同 key 重试仍要重新通过前置上限。前端在 `title + question_groups` 变化时换新 key。
- 页面与验证：首页最近复盘为已诊断场次显示“已 AI 诊断”；场次详情可点击“开始 AI 诊断”，显示整场摘要、优势、缺口、下一步与逐题发现，也显示本次新增任务数。新增 `test_session_diagnosis_api.py` 6 项和 `test_bailian_provider.py` 2 项；后端全量 **142 passed, 3 warnings in 35.28s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 页）；`node e2e\run.mjs` **25/25 通过**（run `20261225152954-35928`），E2E 实际点击诊断并验证首页标签及刷新保持。文档同步后最终复跑 **142 passed, 3 warnings in 38.51s**，`ruff`、ESLint、`next build`（7 页）和 `node e2e\run.mjs` **25/25 通过**（run `20261225153902-36920`）均再次通过。未改 `backend/runtime/dev.db`、未调用真实付费 LLM/ASR、未读取私有样本、未 push。
- 边界：只支持活动场次手动、同步诊断，不做自动分析、批量/后台任务或调度；它不替代尚未实现的音频播放、逐句时间戳、转写清洗、导入后自动分析框架或真实付费调用验证。实现与决策详见 `docs/02-decision-log.md` 的 D053，更长的状态描述见 `docs/13-project-status-and-roadmap.md` 第 0 节。

## 44. 2026-12-26 音频复盘导入、后台转写、回放与逐段定位（D054）

- 范围与授权：用户明确要求先把一段复盘音频导入为复盘，保留原音频用于回放、后台转写、进度和逐段定位，并授权该链路使用已确认 0.00022 元/秒单价的百炼 ASR。D030/D033 题内语音反思仍只在请求内存转写、不落盘；本次许可只适用于新的复盘音频链路。转写后的模型清洗、要点合理性与是否成为复盘留给 D055，未在本切片实现。
- 接口与数据：新增 `POST /api/v1/sessions/import-audio`（multipart `audio`，≤100MB，支持 mp3/m4a/wav/ogg/webm 等常见后缀，可选 `title`/`session_type`），返回 201 `SessionResponse`。新增 `GET /api/v1/sessions/{session_id}/audio` 回放原音频；活动场次才可访问，软删除场次返回 404。`GET /api/v1/sessions/{session_id}` 的 `audio` 包含转写状态、进度、完整转写与分段。新增 `session_audios` 表及迁移 `e6a9c4b2d7f1`（下接 `d4c7f9a1b2e3`），一场至多一条音频（唯一外键、场次级联删除），保存原文件名、本机 `stored_name`、媒体类型、字节数、时长、`queued/transcribing/completed/failed`、进度、已处理毫秒、转写、分段、Provider/模型、错误和 UTC 时间；`stored_name` 不对外暴露，只返回 `has_file`。
- 后台处理：导入响应后由 FastAPI `BackgroundTasks` 调用 `transcribe_session_audio`，使用 `app.state.session_factory` 独立开会话；浏览器离开页面不会取消。FFmpeg 探测时长并转 16kHz 单声道 PCM WAV，按默认 200 秒、最多 4 段（约 800 秒；`AUDIO_CHUNK_SECONDS`、`AUDIO_MAX_CHUNKS`、`AUDIO_MAX_BYTES`、`AUDIO_STORAGE_DIR`）顺序转写。每段独立执行 D031 调用前硬上限并记录 ASR `ModelUsage`；成功后才追加该段文字、推进进度与 `processed_ms`，最终 `completed`/100%。失败保留音频、记录 `failed` 和可读错误，场次状态为 `audio_failed`。`segments` 为 `start_ms/end_ms/text`，按句末标点和换行切分，并在对应分段的时间范围内按字符权重估算边界；这是可点击跳播的显示分段，不是上游词级时间戳。转写全文同时写入场次 `raw_text`，为后续提取提供输入。
- 费用、隐私与生命周期：新增 `ASR_PRICE_PER_SECOND=0.00022`；每段 ASR 成功记录 tokens、延迟和按音频秒数估算的费用，失败写 0 token/0 费用并计次。音频保存在 Git 忽略的 `backend/runtime/audio`（`AUDIO_STORAGE_DIR`，本机私有目录，Docker 临时运行数据，不提交）。JSON 导出/备份仍不包含音频本体或 `stored_name`，也不提供音频备份恢复。软删除场次隐藏 `audio` 并让原音频 GET 404，恢复后可见；整场永久擦除删除音频行和对应文件。未使用真实用户音频，验证仅用合成音频和本地 ASR stub。
- 前端：新建复盘页提供“文字导入/音频导入”入口；音频表单选择本地文件（可填标题）后提交并跳转场次详情。详情页音频卡片显示播放器、转写状态/进度、完成后全文和可点击时间片段；点击片段跳到对应毫秒并高亮。仍以场次轮询读取，不引入 WebSocket/SSE。
- 验证：新增 `backend/tests/test_session_audio_api.py` 7 项及 ASR/迁移/预算相关断言，覆盖后台完成与时间片段、非法格式/空文件/超大/过长/无时长、由文件名生成标题、失败持久化、每段检查调用上限、软删除隐藏和擦除清理。后端全量 **149 passed, 3 warnings in 43.03s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出，`next build` 成功（Next.js 16.4.6，7 页）。`node e2e\run.mjs` **26/26 通过**（run `20261225161047-42988`，隔离 SQLite、Mock 和本地 ASR stub），实际文件选择上传合成音频、轮询转写中/完成、点击片段验证时间/高亮与播放器时间，截图 `20-audio-transcribing.png`、`21-audio-completed-segment-jump.png` 已查看。文档同步后最终复跑 **149 passed, 3 warnings in 50.15s**，`ruff`、ESLint、`next build`（7 页）和 `node e2e\run.mjs` **26/26 通过**（run `20261225162802-42352`）均再次通过。未使用真实付费 ASR、未改 `backend/runtime/dev.db`、未读取私有样本、未 push。
- 边界与下一步：后台是进程内 `BackgroundTasks`，没有持久任务队列、工作进程/重启恢复、取消、并发上传幂等或 SSE，仅本地单实例按序处理。本轮不做转写清洗、AI 合理性判断、自动问题提取、说话人分离或上游词级时间戳；`dev.db` 仍需另行备份并迁移后才可写入新表。实现与决策详见 `docs/02-decision-log.md` 的 D054 和 `docs/13-project-status-and-roadmap.md`。

## 45. 2026-12-26 转写后的 AI 审核草稿与用户确认应用（D055）

- 范围与用户决策：承接 D054，在音频转写完成后由用户主动编辑文本并请求 AI 审核；AI 判断合理性、列出问题、给出清洗稿和问题卡草稿，草稿是否成为复盘由用户再次确认。导入/转写本身不自动审核、不自动入卡、不自动触发 D053 诊断。
- 接口与前置条件：`POST /api/v1/sessions/{session_id}/audio/review` 接收 `{"transcript": "..."}`（trim 后 1–500000 字），支持可选 `Idempotency-Key`；要求活动场次、音频 `completed`、转写非空、尚无问题组/发言且未应用，否则按情况返回 404/409/422。返回完整 `SessionResponse`，审核状态位于 `audio.review_*`。`POST .../audio/review/apply` 无 body，同样支持可选幂等键；必须有已审核、`review_is_reasonable=true`、问题组草稿并通过再次校验，否则 409；重复应用 409。成功 review 的同键同输入重放返回当前场次，不重复调用/记账；失败后同键可重试。
- 审核输出与严格校验：新增 `transcript_review` Provider 任务（Mock/百炼，默认仍 Mock），输入用户编辑后的转写，输出 `is_reasonable`、`issues`、`cleaned_transcript`、`question_groups` 草稿与 provider/model；要求合法 JSON、字段严格、合理性结论一致（`is_reasonable=false` 时不得给可应用问题组）、清洗稿不得改写问题、问题组/题号一致、问题来源和回答引用通过既有提取校验。输出或网络错误返回 502，不保存半成品草稿。重新编辑转写需重新审核；新审核覆盖当前草稿，已应用后禁止再次审核/应用。
- 数据与确认应用：`session_audios` 通过迁移 `f8c2d4e6a1b3`（接 `e6a9c4b2d7f1`）新增 8 列：`review_is_reasonable`、`review_issues`（默认 `[]`）、`review_cleaned_transcript`、`review_question_groups`（默认 `[]`）、`review_provider`、`review_model_name`、`reviewed_at`、`review_applied_at`。用户确认应用后，仅对尚无问题组/发言且未应用的音频场次把清洗稿写入 `raw_text`、重建 `turns`，生成问题组/问题、回答、追问父子链和每题初始 `ReviewTask`，场次置 `ready` 并记录 `review_applied_at`；不覆盖已有问题卡、不删除旧审核证据。
- 费用与幂等：审核调用前执行 D031 的单场/全局调用次数和估算费用硬上限，耗尽返回 429；成功调用写 `ModelUsage(task_type="transcript_review")` 的真实 token、耗时、估算费用；进入 Provider 后失败写失败 usage（0 token/0 费用）并可同键重试。应用草稿不再调用模型，不产生费用；新审核/应用沿用现有幂等记录，成功重放不重复记账。
- 前端与 E2E：详情页音频转写卡新增“AI 审核转写”区，文本域默认填入当前转写；用户可编辑后请求审核，展示合理性结论、问题清单、可编辑清洗稿和问题组草稿，通过后才启用“应用草稿到问题卡”；说明审核会消耗一次模型调用且草稿在应用前不会写入问题卡。E2E 扩为 27 步，步骤27编辑文本、触发审核、断言草稿未写入问题卡，再确认应用生成 2 组/2 题并验证刷新保持；截图 `22-audio-review-draft.png`、`23-audio-review-applied.png` 已查看。
- 验证：新增 `backend/tests/test_session_audio_review_api.py` 4 项（审核/应用、需修改重审、失败同键重试、预算）及 `backend/tests/test_bailian_provider.py` 4 项审核 Provider 测试（成功/不一致/改写问题/超时）。后端全量 **157 passed, 3 warnings in 72.41s**，`ruff check app tests alembic` 通过；前端 ESLint 无错误输出、`next build` 成功（Next.js 16.4.6，7 页）；最终 `node e2e\run.mjs` **27/27 通过**（run `20261225170546-19672`，隔离 SQLite、Mock 与本地 ASR stub）。未改 `backend/runtime/dev.db`、未调用真实 LLM 审核/真实付费 ASR、未读取私有样本、未 push。
- 边界：这是一次用户确认制的审核草稿，不保存多轮审核历史、不自动重试/调度，不是真实 LLM 语义质量验收；只支持尚无问题卡的音频场次；草稿应用后不能再走“审核生成”流程（仍可走既有问题卡编辑）；不包含音频清洗后重新分段时间、说话人分离或低置信度标注。审核结果不自动触发 D053 诊断或覆盖人工学习状态。实现与决策详见 `docs/02-decision-log.md` 的 D055 和 `docs/13-project-status-and-roadmap.md`。

## 46. 2026-12-28 答辩演示与自测材料（非产品功能变更）

- 用户目标：为课程项目答辩准备约 26 页、可讲约 1 小时的 PPT，讲清楚问题与产品、核心演示、技术/数据边界、真实调用的成本与失败处理、工程取舍和不足；逐页给讲稿、时间分配与可能追问，另给可重跑测试和自测报告。
- 交付：`assets/presentation/defense-notebook-presentation-v1.0.pptx`（26 页、含逐页演讲者备注与核验后截图）；`defense-notebook-speaker-notes-and-qa-v1.0.pdf`（35 页可打印逐页讲稿 + 24 条追问准备，同名 DOCX 可编辑）；`self-test-report-2026-12-28.md`（结果总表、3 条 warning 原文、27 步 E2E 覆盖分组、边界、复现命令）。生成脚本与合成截图在 `assets/presentation/`，该目录为新增未跟踪材料；未提交、未 push。该同名 PPTX 后于 2026-12-30 由 23 页可编辑版覆盖（见第 49 节）；旧 35 页讲稿仍对应 26 页版。
- 实测结果（被测 HEAD `42f1a9b`，工作树 `feat/project-scaffold` 领先远端 76 个本地提交）：后端 **157 passed, 3 warnings in 67.03s**；前端 ESLint 无报错，`next build` 成功（Next.js 16.4.6，7 页）；`node e2e\run.mjs` **27/27 PASS**（run `20261228104634-17556`，隔离 SQLite、Mock、本地 ASR stub、合成 WAV/假麦克风）。开发库 `backend/runtime/dev.db` 的 SHA-256 与既有基线一致（未改）；本轮未调用真实付费 LLM/ASR、未读取私有样本。展示截图来自隔离 E2E 或合成数据，网页内没有真实用户/私有材料。
- 口径：以上是答辩前重新跑出的本地验证，不替代 D046 的既有 MVP 验收，也不证明真实 AI 语义质量、真实付费 ASR 账单/质量、真实物理麦克风音质、长期用户留存或生产容量。D050 的隔离 PostgreSQL 16.16 并发/重启/迁移失败/30 分钟负载（27,043 读 + 66 写全部成功）是既有验证，引用时须如实说明不是本轮重跑。演示 PPT 备注与本文件数字一致（后端耗时已统一为 `67.03 秒`，不是旧一轮的 `64.87 秒`）。
- 文档与一致性：同步 `docs/13-project-status-and-roadmap.md` 的 `## 0` 新节、`CHANGELOG.md` 的 Added 条与两份文档头部日期；不新增 D 编号，不改应用代码、测试、迁移或依赖，不改变 D046 结论。下一步由用户决定是否提交/推送演示材料或继续处理发布加固项。

## 47. 2026-12-29 MIT 开源、AI 使用说明与 v0.1.0 离线发布（D056）

- 用户目标与授权：用户明确授权选择开源许可、公开 push 当前项目到 GitHub `main`、创建 `v0.1.0` Release 并提供可脱离源码构建流程的离线 Docker Compose 部署包；同时要求如实说明 AI 辅助与项目负责人审查验收的分工，以及第三方素材/协作者需按实际列明。采用 MIT（Copyright (c) 2026 xqh300999 and contributors），发布 v0.1.0 源码、tag 与 Release。此前“单人开发”只反映早期规划，当前对外说明以 `docs/16-project-summary.md` 为准。
- 交付：新增 `LICENSE`、`docs/16-project-summary.md`、`docs/17-offline-deployment.md`、`infra/docker-compose.release.yml` 和 `infra/offline-release/`（启动/停止的 `.ps1` 与 `.sh`、包说明）；`docs/02-decision-log.md` 增加 D056。离线包 `assets/releases/v0.1.0/defense-notebook-v0.1.0-offline-deploy.zip` 为 682,577,830 bytes，SHA-256 `88341dd6ced4e5463ad7df3523e41c400ea82547a78c2ed582a82ca5dca244d6`，同目录有 `.zip.sha256`；包含 API/Web/PostgreSQL 三镜像 tar.gz、发布 Compose、启停脚本、LICENSE、VERSION、SHA256SUMS 与 README。zip 被 `.gitignore` 排除，只作为 Release asset，不提交到源码。
- 发布配置：`docker-compose.release.yml` 项目名 `defense-notebook`，API/Web 仅绑定 `127.0.0.1:8000/3000`，PostgreSQL 不暴露宿主端口，使用 `postgres_data` 与 `audio_data` 命名卷和健康检查；`stop` 保留数据，`down -v` 才删除。Windows 脚本以带 BOM 的 UTF-8 保存以兼容 PowerShell 5.1（`start.ps1`/`stop.ps1` 语法解析通过）；容器验证在 WSL2 完成，未在 Docker Desktop/macOS 实跑 Windows/PowerShell 和 macOS 脚本。
- 构建与包内镜像：WSL2 Ubuntu 26.04.1、Docker Engine 29.1.3、Compose 2.40.3+ds1，从本轮发布工作树构建 `defense-notebook-api:v0.1.0` 与 `defense-notebook-web:v0.1.0`（Next.js 16.4.6，7 页）；数据库为 `postgres:16-alpine`。npm audit 有 2 条告警（1 low、1 critical），未升级依赖，已列入已知边界。
- 实测：删除本地发布镜像和卷后，从解压 zip 运行 `sh start.sh`，加载三枚镜像，空卷应用 17 个迁移到 `f8c2d4e6a1b3`；三容器 healthy，API `/api/v1/health`、Web `/` 与 CORS 预检 HTTP 200，`sessions` 为空；Mock 导入成功生成 1 组，场次 `ready`。写入音频卷的 sentinel `/app/runtime/audio/d056-persistence-check.txt` 和 API 写入的场次在 `sh stop.sh` 后再次 `sh start.sh` 仍保留，迁移不重复执行、Web/API 再测 200。容器内无 `DASHSCOPE_API_KEY`/`API_KEY`，真实 LLM 仍默认 Mock；ASR 无 Mock 配置，未设密钥时音频会显示可读的失败状态。本轮未调用真实付费 LLM/ASR，未验证真实账单；也未在容器内重跑浏览器 E2E（27/27 仍是相同应用代码的历史结果）。
- 验证与文档：`backend/tests/test_deployment_artifacts.py` 新增 3 项发布契约断言，后端最终 **160 passed, 3 个非阻断警告**，`ruff check app tests alembic` 通过；最终复跑 ESLint 无报错（无输出），前端 `next build` 在镜像构建中成功。本轮不改应用行为、模型、API 或数据库迁移；`docs/13`、`docs/02`、`README.md`、`AGENTS.md`、`CHANGELOG.md` 与 `docs/16/17` 已按 v0.1.0 状态同步。`backend/runtime/dev.db` 未修改；未使用真实用户数据或私有样本。
- 发布与安全边界：MIT 许可、项目总结与 AI 使用说明、v0.1.0 GitHub Release、main 提交和离线 zip/sha256 是本轮交付。发布 Compose 使用 `APP_ENV=development`、本地演示口令、无鉴权/HTTPS/多用户，只能本机回环演示，不是生产部署；公开仓库不包含 `.env`、密钥、`backend/runtime`、`assets/references/private` 或发布二进制。tag/Release 与源码提交同步后，后续维护仍遵循 D046 的课程 MVP 验收边界，不把真实 AI 质量、供应商账单、生产容量或长期运维当成已交付证据。

## 48. 2026-12-30 答辩演示瑞士国际主义网页版（非产品功能变更）

- 用户目标：用 `guizang-ppt-skill` 重排答辩演示，去掉模板化的“AI 味”，但仍以课程项目汇报为主，按“对着页面就能讲清楚”的标准重做信息层级和讲述顺序。
- 交付：保留原 `assets/presentation/` 下的 26 页 PPTX、35 页讲稿 DOCX/PDF 与 12-28 自测报告；新增 `assets/presentation/deck-v2/index.html`（23 页、IKB 单强调色、全无衬线直角网格、单文件内嵌讲稿）与可重建脚本 `build_swiss_deck.py`，图片沿用隔离 E2E 的三张截图。支持 `P` 演讲者模式、`N` 讲稿、`ESC` 宫格与 `B` 低功耗；离线可用性边界与 motion 说明写在 `assets/presentation/README.md`。
- 内容口径：按“为什么做 → 做成什么 → 怎么做 → 怎么证明”组织；新增的 23 条逐页讲稿计划 35.9 分钟。对齐 D056：**160 passed / 3 非阻断警告、27/27 E2E（12-28 隔离套件）、17 个迁移、3/3 发布容器 healthy、Mock 导入生成 1 个问题组并进入 ready、发布验证未调用真实付费 LLM/ASR**。废弃旧稿中无依据的“两会话、0.14 秒、原始 JPG 未进入 JSON 导出”说法；复习重点口径按 D043：同一题重复标签只计一次，`pending`+`skipped` 合为未掌握，`completed` 计入已掌握。
- 验证：Swiss validator “23 slide(s)” 通过；演讲者校验 `23 slides, 23 notes, 35.9 planned minutes, 0 errors, 0 warnings.`；runtime sync 两项 PASS；本地 headless Chromium 以 1280×720、1280×800、1366×768、1440×900、1600×900、1920×1080、2560×1440 七种视口渲染并检查 23 页，正文不越出正文槽，kicker/标题/导语/正文/页脚不重叠，全部通过。按用户反馈修第 14 页图片压字，并加固第 11、7 页边界；另修正第 4、19 页事实口径，目视复查第 14、11、7 页。未改 backend/frontend/测试/迁移，未调用模型、未读取私有材料、未改变 D046 结论；本次改版尚未 push。
- 用户反馈（2026-12-30）：第 20 页“未验证”清单按用户确认删除真实物理麦克风/口音覆盖、供应商账单核对两项（口音覆盖暂不处理，费用估算口径不变）；项目负责人已口头确认人工实测真实物理麦克风并人工核对费用账单，原始记录未写入仓库。
- 文档：同步 `README.md`、本文件、`docs/13-project-status-and-roadmap.md` 的 `## 0` 新节与 `CHANGELOG.md`；`assets/presentation/README.md` 记录新交付与重建命令。临时 QA 脚本、截图与 `qa-text.txt` 仅作过程材料，不随 Web 版交付提交；用户已发布 v0.1.0 的源码/Release 不变。

## 49. 2026-12-30 答辩演示转为可编辑 PowerPoint（非产品功能变更）

- 用户目标：把 23 页瑞士国际主义网页演示改成普通、可编辑的 PowerPoint，覆盖仓库原有 PPTX，便于提交课程作业。
- 交付：新增 `assets/presentation/build_swiss_pptx.py`（python-pptx；`OUT = HERE / "defense-notebook-presentation-v1.0.pptx"`），重建成 23 页、327,246 字节、3 张图片的 `assets/presentation/defense-notebook-presentation-v1.0.pptx`。所有正文、标题、色块、网格、页脚均为原生可编辑框/形状，不是整页截图；把 `deck-v2/build_swiss_deck.py` 的 23 条 `NOTES` 写入对应备注，保留三张隔离 E2E 截图与源 deck-v2 的文案口径。原 26 页 PPTX 已由同名文件覆盖；旧 35 页讲稿 DOCX/PDF 与 12-28 自测报告没有重建。
- 验证与修复：LibreOffice 以 120 DPI 渲染全部 23 页并逐页目视检查；Python-pptx 读取检查 23 页、23 条非空备注（最短 198、最长 312 字符）、3 张图片、全部形状在 13.333×7.5 英寸画布内。修复形状主题投影、页码装饰断行、第 7 页备注孤字、第 8 页缺字箭头、额外重复句/页脚、第 16/17 页断行以及页脚安全边界；未发现正文越界或图注遮挡。`build_deck.py` 是 26 页旧版源，已改为输出 `defense-notebook-presentation-legacy-26p.pptx`，避免误覆盖。
- 边界：不改产品代码、测试、迁移、API、数据库或模型；不新增 D 编号。`assets/presentation/deck-v2/index.html` 仍是 23 页网页版，`deck-v2/build_swiss_deck.py` 的 `NOTES` 是讲稿源。临时 `_build_swiss_pptx.pptx` 与 `%TEMP%/pptx_qa` 渲染图不提交；本轮提交并推送 main，覆盖仓库原 PPTX（用户已授权）。仓库的 GitHub Release `v0.1.0` 离线部署包不变。
