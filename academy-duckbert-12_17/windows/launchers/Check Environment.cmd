@echo off
setlocal
cd /d "%SystemDrive%\"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\check-environment.ps1"
if errorlevel 1 pause
endlocal
