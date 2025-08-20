# Activate virtualenv and run pytest with coverage
$venv = Join-Path $PSScriptRoot '.venv\Scripts\Activate.ps1'
if (Test-Path $venv) {
    & $venv
} else {
    Write-Host "Warning: virtualenv activation script not found at $venv"
}

python -m pytest --maxfail=1 -q --disable-warnings --cov=src --cov-report=term-missing --cov-fail-under=80
