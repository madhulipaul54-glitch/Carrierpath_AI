$ErrorActionPreference = "Stop"

$RootDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$BackendDir = Join-Path $RootDir "backend"
$FrontendDir = Join-Path $RootDir "frontend"
$VenvDir = Join-Path $BackendDir ".venv"
$VenvPython = Join-Path $VenvDir "Scripts\python.exe"

# 1. Ensure .env files exist from templates
if (-not (Test-Path (Join-Path $BackendDir ".env")) -and (Test-Path (Join-Path $BackendDir ".env.example"))) {
    Copy-Item (Join-Path $BackendDir ".env.example") (Join-Path $BackendDir ".env")
    Write-Host "Created backend/.env from .env.example"
}
if (-not (Test-Path (Join-Path $FrontendDir ".env")) -and (Test-Path (Join-Path $FrontendDir ".env.example"))) {
    Copy-Item (Join-Path $FrontendDir ".env.example") (Join-Path $FrontendDir ".env")
    Write-Host "Created frontend/.env from .env.example"
}

# 2. Setup backend virtual environment if missing or broken on this device
$NeedsSetup = -not (Test-Path $VenvPython)
if (-not $NeedsSetup) {
    try {
        & $VenvPython -c "import fastapi, uvicorn, sqlalchemy" 2>$null | Out-Null
        if ($LASTEXITCODE -ne 0) { $NeedsSetup = $true }
    } catch {
        $NeedsSetup = $true
    }
}

if ($NeedsSetup) {
    Write-Host "Setting up backend dependencies (first-time setup)..."
    if (Test-Path $VenvDir) {
        Remove-Item -Recurse -Force $VenvDir
    }
    $PythonCmd = Get-Command python -ErrorAction SilentlyContinue
    if (-not $PythonCmd) { $PythonCmd = Get-Command py -ErrorAction SilentlyContinue }
    if (-not $PythonCmd) { throw "Python 3 is not installed or not in PATH. Install Python 3.10+ first." }

    Push-Location $BackendDir
    try {
        if ($PythonCmd.Name -eq "py") {
            & py -3 -m venv .venv
        } else {
            & $PythonCmd.Source -m venv .venv
        }
        & $VenvPython -m pip install -r requirements.txt
    } finally {
        Pop-Location
    }
}

# 3. Run database migrations
Push-Location $BackendDir
try {
    & $VenvPython -m alembic upgrade head
} finally {
    Pop-Location
}

# 4. Install frontend dependencies if missing
if (-not (Test-Path (Join-Path $FrontendDir "node_modules"))) {
    Write-Host "Installing frontend dependencies..."
    Push-Location $FrontendDir
    try {
        npm install
    } finally {
        Pop-Location
    }
}

# 5. Start backend and frontend
Write-Host "Starting CareerPath AI Backend (port 8000) and Frontend (port 5173)..."
$BackendProc = Start-Process -FilePath $VenvPython -ArgumentList "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000" -WorkingDirectory $BackendDir -PassThru
$FrontendProc = Start-Process -FilePath "npm" -ArgumentList "run", "dev", "--", "--host", "0.0.0.0", "--port", "5173" -WorkingDirectory $FrontendDir -PassThru

Write-Host "App is running! Open http://localhost:5173 (or http://<your-device-ip>:5173)."
Write-Host "Press Ctrl+C to stop both servers."

try {
    Wait-Process -Id $BackendProc.Id, $FrontendProc.Id
} finally {
    if (-not $BackendProc.HasExited) { Stop-Process -Id $BackendProc.Id -Force -ErrorAction SilentlyContinue }
    if (-not $FrontendProc.HasExited) { Stop-Process -Id $FrontendProc.Id -Force -ErrorAction SilentlyContinue }
}
