# 离线部署包与 Docker Compose 启动说明

`v0.1.0` 的离线部署包发布在 [GitHub Release](https://github.com/xqh300999/Interview-Reflection-AI/releases/tag/v0.1.0)，资产名为 `defense-notebook-v0.1.0-offline-deploy.zip`。包内包含三枚镜像（PostgreSQL 16、API、Web）和 Compose 文件；运行时不需要拉取镜像，文字 Mock 主链路也不需要 API Key。安装 Docker 本身需要联网或事先获取安装包，这一步不在压缩包内。

## 1. 环境要求

- Windows、macOS 或 Linux，已安装并启动 Docker Desktop / Docker Engine，含 **Docker Compose v2**；
- 建议为 Docker 预留至少 4 GB 可用内存和约 4 GB 磁盘空间（镜像、数据库与音频卷）；
- 本机端口 `3000`、`8000` 未被占用；
- 不需要 Python、Node.js 或 PostgreSQL 客户端；文字 Mock 演示不需要配置真实 LLM/ASR。复盘音频与题内语音转写始终走百炼 ASR，离线包未配置密钥，上传这类音频会失败。

## 2. 解压后的内容

```text
defense-notebook-v0.1.0-offline/
├─ README.md                         # 本说明
├─ docker-compose.yml                # 只使用预构建镜像
├─ start.ps1 / stop.ps1              # Windows PowerShell 启停脚本
├─ start.sh / stop.sh                # Linux/macOS shell 启停脚本
├─ VERSION.txt
├─ LICENSE                            # 本项目 MIT 许可；第三方组件遵循各自许可
├─ SHA256SUMS.txt                    # 包内文件的校验值（压缩包校验值另见发布页的 .sha256 资产）
└─ images/
   └─ defense-notebook-v0.1.0-images.tar.gz
```

## 3. 启动（推荐用脚本）

Windows PowerShell，在解压目录执行：

```powershell
powershell -ExecutionPolicy Bypass -File .\start.ps1
```

Linux/macOS，在解压目录执行：

```sh
sh start.sh
```

脚本会做三件事：用 `docker load -i images\defense-notebook-v0.1.0-images.tar.gz` 加载三枚镜像；用 `docker compose up -d --pull never --wait --wait-timeout 300` 启动并等待健康；输出访问地址。首次启动时 PostgreSQL 需要初始化，通常等待几十秒即可。

也可以手动执行（Windows 将 `/` 换成 `\`）：

```sh
docker load -i images/defense-notebook-v0.1.0-images.tar.gz
docker compose up -d --pull never --wait --wait-timeout 300
```

打开：

- Web：<http://localhost:3000>
- API 健康检查：<http://localhost:8000/api/v1/health>
- API 文档：<http://localhost:8000/docs>

首次进入首页是空的，这是正常状态；在“新建复盘”中可使用合成问答文本开始演示。默认 `LLM_PROVIDER=mock`：文字提取、主动诊断和转写审核不调用百炼 LLM、不产生模型费用。**Mock 不覆盖 ASR**：复盘音频与题内语音转写仍调用百炼 ASR，需要 API Key 并按音频秒数计费；本包不携带密钥，不要用音频上传作为离线演示。该包也不读取 `assets/references/private/` 的私有材料。

## 4. 停止与数据

停止并保留全部数据：

```sh
docker compose down
```

或在 Windows 执行 `.\stop.ps1`。重新启动会继续使用已有的问题和复盘音频。

**彻底清空并删除数据（不可恢复）**：

```sh
docker compose down -v
```

这会删除 `postgres_data` 与 `audio_data` 两个命名卷，连同数据库、已上传的复盘音频和所有复盘记录。只应在确认不需要这些数据后执行。

## 5. 边界与排查

- **仅限本机演示**：Compose 只把 Web 和 API 绑定到 `127.0.0.1`，PostgreSQL 不向宿主机暴露端口；`POSTGRES_PASSWORD=postgres` 是本地演示默认值。不要把它直接发布到公网或共享网络。需要多人/公网使用时另做认证、密钥管理与反向代理，不属于本离线包范围。
- **端口已被占用**：先停止占用 `3000` 或 `8000` 的程序再启动。若改 API 的宿主机端口，必须用相同地址重新构建 Web 镜像，因为 `NEXT_PUBLIC_API_URL` 是 Next.js 构建期变量。
- **看到 `docker` 未找到或守护进程未运行**：先在 Docker Desktop 中启动引擎，再重新运行脚本；Linux 上确认当前用户可访问 Docker socket，或按 Docker 官方说明配置用户组。
- **镜像加载慢或磁盘不足**：镜像包约数 GB，请放在磁盘空间充足的目录；`docker images` 中应能看到 `defense-notebook-api:v0.1.0`、`defense-notebook-web:v0.1.0` 和 `postgres:16-alpine`。
- **只重置应用数据但保留镜像**：`docker compose down -v` 后再次运行启动脚本即可；不要删除解压目录里的 `images/`。
- **想启用真实模型或演示音频**：v0.1.0 离线包刻意不包含密钥和真实调用配置。需要的话在本地自行提供环境变量并参照主仓库 README 的百炼部分，不要在提交材料、截图或公共仓库中写入密钥。真实调用会产生费用，并受调用前硬上限约束；未配置 ASR 密钥时音频会停留在可读的失败状态。

本离线包面向课程答辩和本地演示；不是高可用或生产部署方案。生成方法、已验证的环境和结果见仓库的 [项目状态与路线图](13-project-status-and-roadmap.md) D056 节；从源码重建镜像可使用主仓库的 [`infra/docker-compose.yml`](../infra/docker-compose.yml)。

## 6. v0.1.0 验证记录（2026-12-29）

- **环境**：WSL2 Ubuntu 26.04.1、Docker Engine 29.1.3、Compose 2.40.3+ds1；从本轮发布工作树构建 `defense-notebook-api:v0.1.0` 和 `defense-notebook-web:v0.1.0`（Next.js 16.4.6，7 页），数据库镜像为 `postgres:16-alpine`。
- **空卷启动**：删除本地发布镜像与数据卷后，把 `defense-notebook-v0.1.0-offline-deploy.zip` 解压到 Linux 目录并运行 `sh start.sh`。三枚镜像从包内 tar.gz 载入，PostgreSQL/API/Web 三容器变为 healthy；17 个 Alembic revision 从空库迁移到 `f8c2d4e6a1b3`，`/api/v1/health`、Web `/` 与 CORS 预检均 HTTP 200，初始场次列表为空。
- **Mock 冒烟**：通过 API 导入一段合成文字后返回 201，生成 1 个问题组并进入 `ready` 状态；这是 Mock 提取，不调用付费 LLM。容器默认没有 `DASHSCOPE_API_KEY`/`API_KEY` 环境变量，真实 LLM 默认仍为 Mock；ASR 没有 Mock Provider，未配置密钥时音频会停留在可读的失败状态。
- **重启持久化**：向音频卷写入 `/app/runtime/audio/d056-persistence-check.txt`，先执行 `sh stop.sh` 再执行 `sh start.sh`；先前场次及其问题组、sentinel 文件仍存在，迁移不重复执行，Web 与 API 再次返回 200。`stop.sh` 保留命名卷；`docker compose down -v` 会删除数据库与音频数据（不可恢复），本记录没有用 `down -v` 做持久化验证。
- **边界**：这是针对离线包启动、迁移、健康检查、Mock 导入和卷持久化的容器冒烟；没有在容器内重新运行 27 步浏览器 E2E（该结果属于相同应用代码的历史隔离 SQLite 验证），没有调用真实付费 LLM/ASR 或核对供应商账单。Windows PowerShell/macOS 脚本只做静态与语法检查，容器实跑在 WSL2 Linux 完成。构建时 npm audit 报告 2 条告警（1 low、1 critical），未升级依赖；该包仍只适用于本机演示，不是带认证、HTTPS、备份或高可用的生产部署。
- **发布资产**：离线包 `defense-notebook-v0.1.0-offline-deploy.zip` 为 682,577,830 bytes，SHA-256 为 `88341dd6ced4e5463ad7df3523e41c400ea82547a78c2ed582a82ca5dca244d6`；与 Release 中的 `.zip.sha256` 一同校验。前端构建日志和完整测试结果见仓库 D056 条目。
