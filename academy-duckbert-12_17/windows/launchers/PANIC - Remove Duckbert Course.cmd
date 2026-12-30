@echo off
setlocal
cd /d "%SystemDrive%\"
color 4F
title PANIC - remove Duckbert course
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\uninstall.ps1" -Root "%~dp0." -Panic -Countdown 5
if errorlevel 1 pause
endlocal
