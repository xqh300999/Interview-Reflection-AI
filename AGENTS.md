# 项目级工作说明

## 项目身份

- 项目名：软件工程 AI 面试复盘助手
- 暂定产品名：答辩错题本
- 项目根目录：`E:\软件工程-ai面试`
- 当前阶段：v0.1.0 交付版本（2026-12-29）；课程两周 MVP 已按九条验收标准通过（D046），D047–D055 完成历史记录导入、浏览器 E2E、隔离 Docker/PostgreSQL 验证、失败重试幂等、主动 AI 诊断、复盘音频与转写审核；D056 完成 MIT 许可、AI 使用说明、离线部署包与发布文档；权威状态见 `docs/13-project-status-and-roadmap.md`
- 执行方式：主要使用 DeepSeek Harness 辅助，项目负责人审查与验收；协作与 AI 使用边界见 `docs/16-project-summary.md`
- 计划周期：两周 MVP

## 每轮工作开始前必须阅读

1. `README.md`
2. `docs/13-project-status-and-roadmap.md`
3. `docs/02-decision-log.md`
4. `docs/03-context-handoff.md`
5. `docs/00-project-charter.md`
6. `docs/05-seed-sample-analysis.md`
7. `docs/06-question-bank-v0.1.md`
8. `docs/07-requirements-baseline.md`
9. `docs/08-data-model.md`
10. `docs/09-api-and-ai-flow.md`
11. `docs/10-low-fidelity-prototype.md`
12. `docs/11-technical-architecture.md`
13. `docs/12-git-workflow.md`
14. `docs/16-project-summary.md`
15. `docs/17-offline-deployment.md`
16. 与当前任务直接相关的文档

不要主动读取项目根目录之外的其他项目文件，除非用户明确要求。

文档与现状冲突时，以当前代码、Git、测试和 `docs/13-project-status-and-roadmap.md` 为准；发现旧路径或旧阶段说明时应当核实并修正，不能静默忽略。不得用旧阶段说明阻止已经授权的产品开发。

## 当前核心决策

- 产品核心是事后复盘，不是实时 AI 评审。
- 首版用户是应届生和在校生，重点解决“学生如何讲清楚自己的软件项目”。
- 实际面试现场辅助不作为首版核心，模拟实时提示可以作为后续增强。
- 产品需要长期低成本运行，优先使用异步处理、结构化存储、小模型和本地能力。
- 项目负责人负责范围、验收与发布；AI 辅助实现和测试，对外如实说明分工。两周内先交付一条完整闭环，不追求大而全。
- 最终需要形成开源仓库、工程文档、演示视频和答辩材料。

## 工作原则

- 先确认需求和验收标准，再实现代码。
- 重要技术或产品决策必须写入 `docs/02-decision-log.md`。
- 每个阶段结束时更新 `docs/03-context-handoff.md`，保证可以随时转移聊天。
- 代码、测试和文档一起提交，不把未经验证的 AI 输出当作完成结果。
- 不覆盖、不移动、不删除与本项目无关的文件。
- 不默认生成隐藏式面试答案，不帮助绕过面试规则。
- 涉及录音、简历、项目资料时，默认考虑隐私、授权、删除和导出。

## 命名规范

- 项目根目录使用中文，方便识别。
- 代码目录、配置文件和源文件使用英文 ASCII。
- 文档正文使用中文。
- 文档文件名使用英文短横线格式，例如 `project-charter.md`。
- 用户提供的参考材料放在 `assets/references/private/`，未经确认不得提交到公开仓库。

## 目录职责

- `docs/`：过程、需求、架构、测试、评估和决策文档。
- `assets/`：图片、示意图和演示素材。
- `assets/references/private/`：用户提供的竞品截图等私有参考材料。
- 代码位于 `backend/`（FastAPI、模型、迁移、测试）和 `frontend/`（Next.js）；新代码沿用现有结构，不创建平行的根级 `src/`、`tests/` 或 `scripts/` 脚手架。

## 当前下一步

1. 保持代码、测试、Git 与 `docs/13-project-status-and-roadmap.md` 一致；每个可验证闭环更新 `docs/03-context-handoff.md`、`docs/13-project-status-and-roadmap.md` 和 `CHANGELOG.md`。
2. 问题卡文本编辑、整组/单题/整场软删除与恢复、活动问题卡 Markdown 导出、单场完整 JSON 导出、全库只读 JSON 备份、单场 JSON 备份导入、全库 JSON 备份导入为独立新副本、待复习队列、复习历史、文字重答/用户自评对比、Mock/真实 LLM 调用统计、提取规则离线评估基线、跨场次高频主题汇总、单场估算预算上限、真实 LLM 结构化提取、语音反思上传/百炼 ASR 转写、调用前配额/估算成本硬上限、失败模型调用观测、浏览器端麦克风录音/暂停/重录、Docker 启动路径加固及容器链路实测（D035，2026-12-24）、PostgreSQL 时间戳兼容修复（D036）、完整 JSON 导出补全（D037）、问题卡考察方向与严重度纠错（D038）、跨场次模型调用与估算费用总览（D039）、整场永久擦除（D040）、单场 JSON 备份导入（D041）、问题卡问题类型人工纠错（D042）、跨场次复习重点聚合（D043）和全库 JSON 备份导入为独立新副本（D044）、智能评审历史记录导入（D047）、可重复核心链路浏览器 E2E（D048）及 15 步扩展 E2E（D049）均已闭环，课程两周 MVP 演示视频（D045）已交付，并于 2026-12-25 在隔离 PostgreSQL 16.16 Compose 环境完成并发、重启持久化、迁移失败重试与 30 分钟负载验证（D050）；收尾完成 24 步 E2E 与隔离 Docker/PostgreSQL 主链路验证（D051），并完成失败模型调用后的手动重试与幂等（D052）；D053 新增活动场次用户主动 AI 诊断、首页“已 AI 诊断”标记与缺失复习任务补齐（不自动调用、不覆盖人工修改）；D054 新增复盘音频导入、后台分段转写、回放与逐段定位（本机私有音频目录，进程内后台任务）；D055 新增转写后的用户主动 AI 审核草稿、可编辑清洗稿与问题组草稿，只有用户确认应用才写入场次内容/问题卡/复习任务，不自动触发 D053 诊断。真实 LLM 默认仍为 Mock。2026-12-24 已按 `docs/13-project-status-and-roadmap.md` 第 7 节九条完成 D046 验收核对：课程两周 MVP 功能验收通过（9/9），D045 演示视频和 D035 Docker Compose 容器链路均已交付；长期 P1/P2 与发布加固项不作为 blocker。未经用户新目标，不自动扩大范围；push、新付费接口、私有资料或需求冲突仍需先问用户。
3. 用户已确认北京地域百炼、`deepseek-v4.1-flash-1214`、`Qwen3-ASR-Flash`、单价、本地密钥与验证调用授权（D029/D030），并允许安装 Docker 或采用其他部署验证方案。D030/D033 题内语音反思转写仅用于当前上传或浏览器录制的临时音频，`AUDIO_RETENTION=转写后删除`，该链路不要保存音频或扩大付费用途；D054 的复盘音频按决策保存在本机私有、Git 忽略的 `AUDIO_STORAGE_DIR` 以支持回放，不进入 JSON 导出/备份，软删除场次隐藏、永久擦除删除，不得把该许可扩大到其他音频。D055 的审核草稿只存 `session_audios` 的审核列，随音频行删除，不保存多轮历史、额外提示词或原始 Provider 响应；审核与确认应用都需用户主动，仍是确认制。真实 LLM 默认仍关闭为 Mock。`MAX_MODEL_CALLS_PER_SESSION=5`、`MAX_MODEL_COST_PER_SESSION=1`、`TOTAL_DEMO_BUDGET=20` 已由 D031 在调用前强制执行；不要写成仍未生效。任何密钥都不得写入仓库或日志。

## 样本和隐私

- 第一份真实样本位于 `assets/references/private/`。
- `private/` 已在 `.gitignore` 中排除，不得提交到公开仓库。
- 分析和演示使用脱敏摘要，不复制原始全文到公开文档。
- 公开演示前必须替换为脱敏或重新编写的模拟样本。

## 交接要求

新开聊天时，把工作目录设置为 `E:\软件工程-ai面试`，并要求先读取本文件、`README.md`、`docs/13-project-status-and-roadmap.md` 和 `docs/03-context-handoff.md`。如果当前任务影响范围、成本或关键决策，先更新决策日志再继续。
