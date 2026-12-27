# One-command Windows demo launcher. Run from the project folder.
$ErrorActionPreference = "Stop"
$repoRaw = "https://raw.githubusercontent.com/raimaikram33-crypto/python-learning/main/customer-support-agent"
$files = @("app.py", "web_app.py", "README.md")
Write-Host "Updating the demo code from GitHub..." -ForegroundColor Cyan
foreach ($file in $files) { Invoke-WebRequest -Uri "$repoRaw/$file" -OutFile (Join-Path $PSScriptRoot $file) }
$configPath = Join-Path $PSScriptRoot "business_config.json"
if (-not (Test-Path $configPath)) { Invoke-WebRequest -Uri "$repoRaw/business_config.json" -OutFile $configPath }
Set-Location $PSScriptRoot
python -m py_compile app.py web_app.py
if ($LASTEXITCODE -ne 0) { throw "Python syntax check failed." }
if (-not (Get-Command ollama -ErrorAction SilentlyContinue)) { throw "Ollama was not found. Install Ollama, then retry." }
$ollamaReady = $false
try { Invoke-RestMethod -Uri "http://localhost:11434/api/tags" -TimeoutSec 2 | Out-Null; $ollamaReady = $true } catch {
    Write-Host "Starting Ollama..." -ForegroundColor Yellow
    Start-Process -FilePath "ollama" -ArgumentList "serve" -WindowStyle Hidden
    for ($i=0; $i -lt 30; $i++) { Start-Sleep -Seconds 2; try { Invoke-RestMethod -Uri "http://localhost:11434/api/tags" -TimeoutSec 2 | Out-Null; $ollamaReady=$true; break } catch {} }
}
if (-not $ollamaReady) { throw "Ollama did not start. Open Ollama manually and retry." }
$models = (ollama list 2>$null | Out-String)
if ($models -notmatch "qwen2.5:7b") { Write-Host "Downloading the required model (one-time download)..." -ForegroundColor Yellow; ollama pull qwen2.5:7b; if ($LASTEXITCODE -ne 0) { throw "Could not download qwen2.5:7b." } }
Write-Host "Starting the customer-support demo..." -ForegroundColor Green
Start-Process "http://127.0.0.1:8000/"
python web_app.py
