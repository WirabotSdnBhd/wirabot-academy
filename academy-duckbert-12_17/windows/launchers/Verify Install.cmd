@echo off
setlocal
cd /d "%SystemDrive%\"
title Duckbert - verify installation
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\verify-install.ps1" -NoPause
echo.
pause
endlocal
