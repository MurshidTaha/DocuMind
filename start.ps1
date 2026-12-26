# Launch DocuMind locally
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if (Test-Path "runtime\tessdata\eng.traineddata") { $env:TESSDATA_PREFIX = (Resolve-Path "runtime\tessdata").Path }
if (-not (Test-Path '.venv\Scripts\python.exe')) {
    python -m venv .venv
}
& .venv\Scripts\python.exe -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed.' }
& .venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 8000

