@echo off
title Core-Chill Engine Launcher
echo ──────────────────────────────────────────────────────────
echo  [LAUNCHER]: Requesting Kernel-Level Administrator Access...
echo ──────────────────────────────────────────────────────────
echo.

:: Automatically check for admin permissions and prompt the user if needed
openfiles >nul 2>&1
if %errorlevel% neq 0 (
    echo [SECURITY]: Elevating privileges...
    powershell Start-Process -FilePath '%0' -ArgumentList 'am_admin' -Verb runAs
    exit /b
)

cd /d "%~dp0"
python chill.py
pause