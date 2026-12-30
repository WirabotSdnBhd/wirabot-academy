@echo off
setlocal
cd /d "%SystemDrive%\"
title Duckbert - join Wi-Fi
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\join-wifi.ps1"
if errorlevel 1 pause
endlocal
