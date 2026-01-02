@echo off
REM Simple batch wrapper for PowerShell sync script
REM Usage: sync-to-pi-simple.bat

echo Starting file sync to Raspberry Pi...
echo.

powershell.exe -ExecutionPolicy Bypass -File "%~dp0sync-to-pi-native.ps1"

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo Sync failed!
    pause
    exit /b %ERRORLEVEL%
)

echo.
echo Sync completed!
pause
