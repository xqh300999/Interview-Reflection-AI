# 答辩错题本 v0.1.0 离线部署包

这是软件工程 AI 面试复盘助手（答辩错题本）的本地演示包。解压后用三条 Docker 镜像启动 PostgreSQL、API 和 Web；不需要 Python、Node.js。离线包**不包含 API Key**：文字提取、主动诊断和转写审核默认走 Mock，不调用真实大模型、不产生模型费用。复盘音频转写与题内语音转写始终走百炼 ASR，需要密钥并会产生费用；未配置密钥时会失败，所以请用文字导入演示，不要上传音频。

## 1. 准备

- 已安装并启动 Docker Desktop（Windows/macOS）或 Docker Engine（Linux），且 `docker compose version` 可用；
- 建议预留约 4 GB 内存和 4 GB 磁盘空间；
- 本机 `3000`、`8000` 端口未被占用；
- 安装 Docker 本身需要联网或事先取得安装包，不在压缩包内。

## 2. 启动

Windows PowerShell，在本目录运行：

```powershell
powershell -ExecutionPolicy Bypass -File .\start.ps1
```

Linux/macOS：

```sh
sh start.sh
```

脚本会校验并加载 `images/defense-notebook-v0.1.0-images.tar.gz`，然后启动并等待三个容器健康。首次启动需要初始化 PostgreSQL，通常只需等待几十秒。启动后打开：

- Web：<http://localhost:3000>
- API 健康检查：<http://localhost:8000/api/v1/health>
- API 文档：<http://localhost:8000/docs>

首次打开首页为空是正常的。在“新建复盘”使用一段合成问答文本即可演示；文字 Mock 链路不需要真实 LLM、密钥或外部网络。

## 3. 停止、重启和清空

停止并保留全部数据（再用启动脚本即可继续）：

```powershell
.\stop.ps1
```

Linux/macOS 用 `sh stop.sh`。等价命令是 `docker compose down`。

**彻底清空并删除所有数据（不可恢复）**：

```sh
docker compose down -v
```

这会删除 `postgres_data` 和 `audio_data` 两个命名卷，包括数据库、全部复盘记录和已上传的复盘音频。

## 4. 手动启动与校验

如果不使用启动脚本，可在这个目录执行：

```sh
sha256sum -c SHA256SUMS.txt
docker load -i images/defense-notebook-v0.1.0-images.tar.gz
docker compose up -d --pull never --wait --wait-timeout 300
```

Windows 可用 `Get-FileHash -Algorithm SHA256 .\images\defense-notebook-v0.1.0-images.tar.gz` 与 `SHA256SUMS.txt` 对照。`VERSION.txt` 记录包版本。压缩包本身的 SHA-256 见发布页的 `.sha256` 资产。

## 5. 故障排查

- **`docker` 命令不存在或引擎未运行**：启动 Docker Desktop 后重试；Linux 检查 Docker 服务与当前用户权限。
- **端口占用**：先释放 `3000` 或 `8000`；不要随意只改一个服务端口，因为 Web 镜像中的 API 地址是构建时写入的。
- **`docker load` 失败或磁盘不足**：检查磁盘空间，重新下载压缩包并核对校验值。`docker images` 应包含 `defense-notebook-api:v0.1.0`、`defense-notebook-web:v0.1.0`、`postgres:16-alpine`。
- **启动后 web 未就绪**：`docker compose ps` 看健康状态，`docker compose logs api` 或 `docker compose logs web` 看原因。
- **想启用真实 LLM/ASR 或演示音频**：离线包不包含密钥和真实调用配置，也不提供 Mock ASR。复盘音频卡片在无密钥时会转写失败；需要从主仓库的 `.env.example` 配置本地百炼密钥后再演示，注意会产生真实费用且仍受调用前硬上限约束；不要在截图或提交材料中出现密钥。

## 6. 边界

本包面向单机课程答辩演示：服务只绑定 `127.0.0.1`，PostgreSQL 不向宿主机发布端口，`postgres` 是仅限本地演示的默认数据库口令。不要把它直接暴露到公网或共享网络。它不是高可用/多实例生产方案，也不包含真实用户数据或供应商凭据。

包内 `LICENSE` 是项目原创代码和文档的 MIT 许可。源码、工程文档、许可和问题反馈：<https://github.com/xqh300999/Interview-Reflection-AI>。镜像内第三方组件遵循各自许可。
