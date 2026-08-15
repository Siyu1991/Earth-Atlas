$ErrorActionPreference = "Stop"

$backendRoot = Split-Path -Parent $PSScriptRoot
$python = Join-Path $backendRoot ".venv\Scripts\python.exe"

Set-Location $backendRoot
& $python -m scripts.sync_local_to_remote --migrate-remote
exit $LASTEXITCODE
