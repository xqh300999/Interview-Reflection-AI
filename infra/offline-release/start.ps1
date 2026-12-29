$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $here

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    throw "未找到 docker。请先安装并启动 Docker Desktop 或 Docker Engine。"
}

$archive = Join-Path $here "images/defense-notebook-v0.1.0-images.tar.gz"
if (-not (Test-Path $archive)) {
    throw "缺少镜像包：$archive"
}

$sumLine = Get-Content (Join-Path $here "SHA256SUMS.txt") |
    Where-Object { $_ -match "defense-notebook-v0\.1\.0-images\.tar\.gz$" } |
    Select-Object -First 1
if (-not $sumLine) {
    throw "SHA256SUMS.txt 中没有镜像包的校验值。"
}
$expected = ($sumLine -split "\s+")[0].ToUpperInvariant()
$actual = (Get-FileHash -Algorithm SHA256 -LiteralPath $archive).Hash
if ($actual -ne $expected) {
    throw "镜像包校验失败，请重新下载离线部署包。"
}

docker load -i $archive
if ($LASTEXITCODE -ne 0) {
    throw "docker load 失败，请检查 Docker 是否已启动以及磁盘空间。"
}

docker compose up -d --pull never --wait --wait-timeout 300
if ($LASTEXITCODE -ne 0) {
    throw "启动失败。请运行 docker compose logs 查看原因，修复后再次运行本脚本。"
}

Write-Host ""
Write-Host "答辩错题本已启动："
Write-Host "  Web:       http://localhost:3000"
Write-Host "  API 健康:  http://localhost:8000/api/v1/health"
Write-Host "  API 文档:  http://localhost:8000/docs"
Write-Host "停止并保留数据：.\stop.ps1（等价于 docker compose down）"
Write-Host "彻底清空数据：docker compose down -v（不可恢复）"
