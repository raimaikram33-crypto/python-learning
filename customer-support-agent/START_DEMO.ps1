$ErrorActionPreference = "Stop"

$ProjectDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ProjectDir

$BaseUrl = "https://raw.githubusercontent.com/raimaikram33-crypto/python-learning/main/customer-support-agent"
$FilesToRefresh = @("app.py", "web_app.py", "README.md")

Write-Host ""
Write-Host "Updating the AI support demo from GitHub..." -ForegroundColor Cyan

foreach ($File in $FilesToRefresh) {
    $TempFile = Join-Path $ProjectDir ($File + ".download")
    Invoke-WebRequest -Uri "$BaseUrl/$File" -OutFile $TempFile
    Move-Item -Path $TempFile -Destination (Join-Path $ProjectDir $File) -Force
}

$ConfigPath = Join-Path $ProjectDir "business_config.json"
if (-not (Test-Path $ConfigPath)) {
    Invoke-WebRequest -Uri "$BaseUrl/business_config.json" -OutFile $ConfigPath
}

if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    throw "Python was not found. Install Python, then run this script again."
}

if (-not (Get-Command ollama -ErrorAction SilentlyContinue)) {
    throw "Ollama was not found. Install Ollama, then run this script again."
}

Write-Host "Checking Python files..." -ForegroundColor Cyan
python -m py_compile app.py web_app.py
if ($LASTEXITCODE -ne 0) {
    throw "The Python syntax check failed. The demo was not started."
}

$PortInUse = Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue
if ($PortInUse) {
    throw "Port 8000 is already in use. Close the previous demo server window, then run START_DEMO.ps1 again."
}

Write-Host "Starting the local AI model..." -ForegroundColor Cyan
Start-Process -FilePath "powershell.exe" -ArgumentList @(
    "-NoExit",
    "-Command",
    "ollama run qwen2.5:7b"
) -WorkingDirectory $ProjectDir

Start-Sleep -Seconds 4

Write-Host "Starting the customer-support website..." -ForegroundColor Cyan
$Server = Start-Process -FilePath "python" -ArgumentList "web_app.py" -WorkingDirectory $ProjectDir -PassThru
Start-Sleep -Seconds 2

if ($Server.HasExited) {
    throw "The web server stopped during startup. Check the Python error in the server window."
}

Start-Process "http://127.0.0.1:8000/"

Write-Host ""
Write-Host "The demo has been started on this computer." -ForegroundColor Green
Write-Host "Keep the Ollama and Python windows open while using the demo."
Write-Host "To stop it, close the Python web-server window."
