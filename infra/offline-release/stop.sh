#!/bin/sh
set -eu
cd "$(dirname "$0")"
if ! command -v docker >/dev/null 2>&1; then
    echo "未找到 docker。" >&2
    exit 1
fi
docker compose down
echo "已停止服务并保留数据卷。要永久删除数据库与音频，请运行 docker compose down -v。"
