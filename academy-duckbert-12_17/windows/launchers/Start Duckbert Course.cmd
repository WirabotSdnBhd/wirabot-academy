@echo off
setlocal
cd /d "%SystemDrive%\"
title Duckbert course
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\menu.ps1"
if errorlevel 1 pause
endlocal
