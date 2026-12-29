#!/bin/sh
set -eu
cd "$(dirname "$0")"

if ! command -v docker >/dev/null 2>&1; then
    echo "未找到 docker。请先安装并启动 Docker Engine。" >&2
    exit 1
fi

archive="images/defense-notebook-v0.1.0-images.tar.gz"
if [ ! -f "$archive" ]; then
    echo "缺少镜像包：$archive" >&2
    exit 1
fi

echo "校验镜像包..."
if command -v sha256sum >/dev/null 2>&1; then
    sha256sum -c SHA256SUMS.txt >/dev/null
elif command -v shasum >/dev/null 2>&1; then
    shasum -a 256 -c SHA256SUMS.txt >/dev/null
else
    echo "未找到 sha256sum 或 shasum，无法校验离线包。" >&2
    exit 1
fi

echo "加载离线镜像（约需数十秒）..."
docker load -i "$archive"

echo "启动并等待服务健康..."
docker compose up -d --pull never --wait --wait-timeout 300

echo
echo "答辩错题本已启动："
echo "  Web:      http://localhost:3000"
echo "  API 健康: http://localhost:8000/api/v1/health"
echo "  API 文档: http://localhost:8000/docs"
echo "停止并保留数据：sh stop.sh（等价于 docker compose down）"
echo "彻底清空数据：docker compose down -v（不可恢复）"
