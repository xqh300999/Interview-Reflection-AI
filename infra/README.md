# 本地基础设施

默认使用 Mock LLM，不需要 API Key。安装 Docker Engine 与 Compose v2 后，在仓库根目录启动完整环境：

```powershell
docker compose -f infra/docker-compose.yml up --build
```

启动顺序由 Compose 管理：PostgreSQL 的 `pg_isready` 健康后 API 容器启动；API 容器的 `docker-entrypoint.sh` 先执行 `alembic upgrade head`，迁移成功后才启动 uvicorn；API 的 `/api/v1/health` 健康后 Web 才启动。迁移暂时失败时默认最多重试 30 次、每次间隔 2 秒，可用 `DB_MIGRATION_MAX_ATTEMPTS` 和 `DB_MIGRATION_RETRY_SECONDS` 调整；重试耗尽仍是失败退出，不会用空库继续提供服务。

`NEXT_PUBLIC_API_URL` 是 Next.js 构建时变量。compose 将它作为 Web 镜像的 build arg（默认 `http://localhost:8000/api/v1`）；如果浏览器需要访问别的 API 地址，要修改该 build arg 后重新构建，而不是只改容器运行时的环境变量。

后端与前端各自的 `.dockerignore` 已排除 `.env*`（只保留示例文件）、本地运行时数据和本地密钥文件。不要为了“方便”把真实 `.env` 或 `.enc` 加入构建上下文或 compose 文件。

服务地址：

- Web: http://localhost:3000
- API: http://localhost:8000
- API 文档: http://localhost:8000/docs
- PostgreSQL: localhost:5432

当前维护环境的检查结果见 `docs/13-project-status-and-roadmap.md`。2026-12-24 在 WSL2 Ubuntu 26.04.1 LTS 的 Docker Engine 29.1.3 + Compose 2.40.3+ds1 上完成一次三容器实测：从 HEAD 的干净 ext4 导出构建 API/Web 镜像，空卷执行 13 个 Alembic 迁移到 head，PostgreSQL 16.16、API、Web 启动，健康检查、Mock 导入、复习和文字重答冒烟通过，随后 `down -v` 清理。Windows 主机仍没有 Docker；直接构建 E: 目录时旧 `backend/.pytest_cache` 的 Windows ACL 可能让 BuildKit 报 `xattr` 拒绝，建议使用 POSIX 文件系统上的干净导出上下文。Docker Hub 直连超时后，本机通过 WSL Docker daemon 的 `registry-mirrors` 拉取。并发、长时间运行和迁移失败重试仍未验证；分步证据与边界见 `docs/02-decision-log.md` 的 D035 回填和 `docs/13-project-status-and-roadmap.md`。

如果本机没有 Docker，可以分别运行前后端：

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

不连接 PostgreSQL 时，先在本地 `backend/.env` 按主 README 设置 `DATABASE_URL=sqlite+aiosqlite:///./runtime/dev.db`，并保留现有 `backend/runtime/dev.db`。

```powershell
cd frontend
npm install
npm run dev
```
