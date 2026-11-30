@echo off
cd /d "%~dp0"
echo Building AryaHub Offline Reader EXE (takes a few minutes)...
".venv\Scripts\python.exe" build.py --skip-deps
if errorlevel 1 (echo.
echo BUILD FAILED - screenshot this window and send it.) else (echo.
echo DONE. Your program: release\portable\AryaHubOfflineReader\AryaHubOfflineReader.exe
explorer release\portable\AryaHubOfflineReader)
pause
