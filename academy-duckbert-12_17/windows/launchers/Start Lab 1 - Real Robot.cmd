@echo off
setlocal
cd /d "%SystemDrive%\"
title Duckbert - Lab 1 (USB)
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\start-lab1.ps1"
if errorlevel 1 pause
endlocal
