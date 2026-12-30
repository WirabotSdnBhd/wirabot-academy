@echo off
setlocal
cd /d "%SystemDrive%\"
title Duckbert - JupyterLab
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\start-jupyter.ps1"
if errorlevel 1 pause
endlocal
