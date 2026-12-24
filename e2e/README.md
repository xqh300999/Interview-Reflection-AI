# 核心链路浏览器 E2E（D049）

这是不依赖 Playwright/Puppeteer 的独立 Node E2E 套件，用本机 headless Edge 的 CDP 驱动真实页面，并用业务 API 双重断言。它验证的是核心复盘链路，不替代全部流程的发布验收。

## 运行

从仓库根目录执行：

```powershell
node e2e\run.mjs
```

前提：

- `backend/.venv` 可运行，且已安装后端依赖（脚本默认使用 `backend/.venv/Scripts/python.exe`；也可用 `E2E_PYTHON` 指定）。
- `frontend/node_modules` 已安装；脚本直接调用本地 Next CLI，不执行 npm install。
- 本机有 Microsoft Edge 或兼容 Chromium；找不到时可设置 `E2E_BROWSER_PATH` 为可执行文件绝对路径。
- Node 可用（本项目实测 Node v26.15.1）；不需要额外的 Node 依赖。

## 套件做什么

每次运行生成独立的 `backend/runtime/e2e-runs/<run-id>/`，执行 Alembic 迁移到 head，使用隔离 SQLite、动态端口和 `LLM_PROVIDER=mock`，不连接开发库、真实 LLM/ASR、私有目录或外网付费接口。测试用问题、回答和标题均为合成数据。

15 个步骤：

1. 首页数据备份区可见。
2. 通过“新建复盘”表单导入合成问答。
3. 通过 API 读取新场次与问题 ID。
4. 页面编辑问题组标题、问题文本、回答文本、问题类型、意图和严重度。
5. 整页刷新后确认编辑保留。
6. 在复习中心按澄清类型筛选，自评 5 分并标记已掌握。
7. 保存重答与三维度对比，刷新后确认“已记录对比”。
8. 删除单题并从已删除区恢复。
9. 删除场次并在首页已删除列表确认。
10. 恢复场次并确认详情可访问。
11. 删除已编辑的问题组，再从“已删除问题组”恢复。
12. 实际点击导出单场 JSON 与 Markdown，读取并断言浏览器下载文件。
13. 通过首页的单场 JSON 文件选择导入下载的文件，确认出现独立新场次。
14. 实际点击导出全库 JSON，断言文件同时包含原场与单场导入副本。
15. 通过首页的全库 JSON 文件选择导入下载的文件，确认新增独立副本。

## 产物与边界

- 成功时保留 10 张步骤截图与 3 个下载文件；失败时保留截图、`failure.txt`、后端/前端日志和 Edge profile，便于定位。
- 脚本结束时终止本次启动的子进程；如果终止失败，再执行会重新分配端口和目录。
- 该套件覆盖 15 步核心链路；浏览器音频上传、真实 LLM/ASR、真实物理麦克风、超大备份、并发与长时间运行仍未纳入。D046 的发布加固边界不变。
- 运行产物全部位于 Git 忽略的 `backend/runtime/` 下，不应提交或用于公开演示中的账号信息。

实现说明见 `docs/02-decision-log.md` 的 D048、D049；状态与缺口见 `docs/13-project-status-and-roadmap.md`。
