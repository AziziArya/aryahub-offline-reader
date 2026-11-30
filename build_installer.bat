@echo off
cd /d "%~dp0"
where ISCC >nul 2>nul || if not exist "%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe" if not exist "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" (echo Installing Inno Setup... & winget install -e --id JRSoftware.InnoSetup --accept-package-agreements --accept-source-agreements)
set "PATH=%PATH%;%LOCALAPPDATA%\Programs\Inno Setup 6;%ProgramFiles(x86)%\Inno Setup 6"
".venv\Scripts\python.exe" build.py --skip-deps --installer
if errorlevel 1 (echo.
echo BUILD FAILED - screenshot this window and send it.) else (echo.
echo DONE. Installer: release\AryaHubOfflineReader-Setup.exe
explorer release)
pause
