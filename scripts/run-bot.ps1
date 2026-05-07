$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot
$python = Join-Path $projectRoot ".venv\Scripts\python.exe"

if (-not (Test-Path $python)) {
    Write-Host "Creating local virtual environment..."
    python -m venv (Join-Path $projectRoot ".venv")
}

& $python -m pip install -e "$projectRoot"
& $python -m ac_time_attack_bot

