$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ProjectRoot

$Python = Join-Path $ProjectRoot ".pokevenv\Scripts\python.exe"
if (-not (Test-Path $Python)) {
    Write-Error "Ambiente virtual não encontrado. Execute primeiro: .\setup.ps1"
}

$HostAddress = if ($env:HOST) { $env:HOST } else { "127.0.0.1" }
$Port = if ($env:PORT) { $env:PORT } else { "8000" }

& $Python -m uvicorn backend.src.app:app --host $HostAddress --port $Port --reload
