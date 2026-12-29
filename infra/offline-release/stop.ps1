$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $MyInvocation.MyCommand.Path)
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    throw "未找到 docker。"
}
docker compose down
if ($LASTEXITCODE -ne 0) {
    throw "docker compose down 失败，请检查 Docker 是否已启动。"
}
Write-Host "已停止服务并保留数据卷。要永久删除数据库与音频，请运行 docker compose down -v。"
