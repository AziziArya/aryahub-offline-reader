# AryaHub Offline Reader — one-click setup (Windows). © 2026 Arya Azizi | AryaHub — https://aryahub.ir
$ErrorActionPreference = "Continue"
Set-Location $PSScriptRoot
function Step($m) { Write-Host "`n=== $m ===" -ForegroundColor Cyan }
function Fail($m) { Write-Host "`nERROR: $m" -ForegroundColor Red; Write-Host "Take a screenshot of this window and send it."; Read-Host "Press Enter to close"; exit 1 }

Step "1/5  Python 3.12"
function Has-Py312 { try { & py -3.12 -c "import sys" 2>$null; return ($LASTEXITCODE -eq 0) } catch { return $false } }
if (-not (Has-Py312)) {
    Write-Host "Python 3.12 not found - installing with winget (needs internet)..."
    winget install -e --id Python.Python.3.12 --accept-package-agreements --accept-source-agreements
    if (-not (Has-Py312)) { Fail "Python 3.12 is still not available. Install it from https://www.python.org/downloads/ (tick 'Add to PATH'), then run setup.bat again." }
}
Write-Host "OK"

Step "2/5  Virtual environment"
$venvPy = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
$ok = $false
if (Test-Path $venvPy) { try { $v = & $venvPy -c "import sys;print(sys.version_info[0],sys.version_info[1])" 2>$null; $ok = ($v -eq "3 12") } catch {} }
if (-not $ok) {
    if (Test-Path ".venv") { Remove-Item -Recurse -Force ".venv" }
    & py -3.12 -m venv .venv
    if (-not (Test-Path $venvPy)) { Fail "Could not create the virtual environment." }
}
Write-Host "OK"

Step "3/5  Installing libraries (a few minutes)"
& $venvPy -m pip install --upgrade pip
& $venvPy -m pip install -r requirements-dev.txt
if ($LASTEXITCODE -ne 0) { Fail "pip could not install the libraries (check your internet / proxy)." }

Step "4/5  Downloading the offline voice model (~120 MB, one time)"
$have = Get-ChildItem "models\kokoro\*.onnx" -ErrorAction SilentlyContinue
if (-not $have) {
    & $venvPy tools\fetch_models.py --variant int8
    if ($LASTEXITCODE -ne 0) { Fail "Model download failed." }
} else { Write-Host "Model already present - skipped." }

Step "5/5  Self-test (offline speech check)"
& $venvPy main.py --selftest
if ($LASTEXITCODE -ne 0) { Fail "Self-test failed. Open %LOCALAPPDATA%\AryaHub\OfflineReader\logs\app.log and send it." }

Write-Host "`nAll done! Starting AryaHub Offline Reader. Next time just double-click run.bat" -ForegroundColor Green
Start-Process -FilePath (Join-Path $PSScriptRoot ".venv\Scripts\pythonw.exe") -ArgumentList "main.py" -WorkingDirectory $PSScriptRoot
Read-Host "Press Enter to close this window"
