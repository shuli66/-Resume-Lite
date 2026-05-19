$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
$Frontend = $Root
$Backend = Join-Path $Root "backend"
$BackendPython = Join-Path $Backend "venv\Scripts\python.exe"
$ViteCmd = Join-Path $Frontend "node_modules\.bin\vite.cmd"

function Assert-PortAvailable {
  param([int]$Port)

  $connection = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1
  if (-not $connection) {
    return
  }

  $process = Get-Process -Id $connection.OwningProcess -ErrorAction SilentlyContinue
  $processName = if ($process) { $process.ProcessName } else { "unknown" }
  Write-Host "[ERROR] Port $Port is already in use by PID $($connection.OwningProcess) ($processName)."
  Write-Host "Close the existing service window, or stop that process before running this script again."
  exit 1
}

function Stop-ProcessTree {
  param([int]$ProcessId)

  if ($ProcessId -le 0) {
    return
  }

  Get-CimInstance Win32_Process -Filter "ParentProcessId = $ProcessId" -ErrorAction SilentlyContinue |
    ForEach-Object { Stop-ProcessTree -ProcessId $_.ProcessId }

  Stop-Process -Id $ProcessId -Force -ErrorAction SilentlyContinue
}

if (-not (Test-Path $ViteCmd)) {
  Write-Host "[ERROR] Frontend dependencies are not installed. Run pnpm install first."
  exit 1
}

if (-not (Test-Path $BackendPython)) {
  Write-Host "Creating backend virtual environment..."
  Push-Location $Backend
  python -m venv venv
  if ($LASTEXITCODE -ne 0) {
    Pop-Location
    Write-Host "[ERROR] Failed to create backend venv. Make sure Python is installed."
    exit 1
  }
  & $BackendPython -m pip install -r requirements.txt
  if ($LASTEXITCODE -ne 0) {
    Pop-Location
    Write-Host "[ERROR] Backend dependency installation failed."
    exit 1
  }
  Pop-Location
}

Assert-PortAvailable -Port 3399
Assert-PortAvailable -Port 8888

Write-Host "Starting backend  http://127.0.0.1:3399"
$backendProcess = Start-Process `
  -FilePath $BackendPython `
  -ArgumentList @("-m", "uvicorn", "main:app", "--host", "127.0.0.1", "--port", "3399") `
  -WorkingDirectory $Backend `
  -NoNewWindow `
  -PassThru

Write-Host "Starting frontend http://127.0.0.1:8888"
$frontendProcess = Start-Process `
  -FilePath "cmd.exe" `
  -ArgumentList @("/d", "/c", "`"$ViteCmd`" --host 127.0.0.1 --port 8888") `
  -WorkingDirectory $Frontend `
  -NoNewWindow `
  -PassThru

try {
  Write-Host ""
  Write-Host "Frontend: http://127.0.0.1:8888"
  Write-Host "Backend : http://127.0.0.1:3399"
  Write-Host "Close this CMD window or press Ctrl+C to stop both services."
  Write-Host ""

  while ($true) {
    if ($backendProcess.HasExited) {
      throw "Backend stopped unexpectedly with exit code $($backendProcess.ExitCode)."
    }
    if ($frontendProcess.HasExited) {
      throw "Frontend stopped unexpectedly with exit code $($frontendProcess.ExitCode)."
    }
    Start-Sleep -Seconds 1
  }
}
finally {
  Write-Host ""
  Write-Host "Stopping services..."
  Stop-ProcessTree -ProcessId $frontendProcess.Id
  Stop-ProcessTree -ProcessId $backendProcess.Id
  Write-Host "Stopped."
}
