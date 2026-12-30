@echo off
setlocal
cd /d "%SystemDrive%\"
title Remove Duckbert course
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\uninstall.ps1" -Root "%~dp0."
if errorlevel 1 pause
endlocal
