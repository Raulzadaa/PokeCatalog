$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ProjectRoot

$VenvDir = Join-Path $ProjectRoot ".pokevenv"

$Python = Get-Command py -ErrorAction SilentlyContinue
if ($Python) {
    $PythonCommand = @("py", "-3.12")
} else {
    $PythonCommand = @((Get-Command python -ErrorAction Stop).Source)
}

if (-not (Test-Path $VenvDir)) {
    Write-Host "Criando ambiente virtual em $VenvDir..."
    if ($PythonCommand.Count -eq 2) {
        & $PythonCommand[0] $PythonCommand[1] -m venv $VenvDir
    } else {
        & $PythonCommand[0] -m venv $VenvDir
    }
} else {
    Write-Host "Ambiente virtual já existe em $VenvDir."
}

$VenvPython = Join-Path $VenvDir "Scripts\python.exe"
& $VenvPython -m pip install --upgrade pip
& $VenvPython -m pip install -r (Join-Path $ProjectRoot "requirements.txt")

New-Item -ItemType Directory -Force (Join-Path $ProjectRoot "backend\db") | Out-Null

Write-Host ""
Write-Host "Instalação concluída!"
Write-Host "Execute o projeto com: .\.start.ps1"
Write-Host "Depois acesse: http://127.0.0.1:8000"
