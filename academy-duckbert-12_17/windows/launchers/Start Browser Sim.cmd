@echo off
setlocal
cd /d "%SystemDrive%\"
title Duckbert - browser simulator
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\start-sim.ps1"
if errorlevel 1 pause
endlocal
