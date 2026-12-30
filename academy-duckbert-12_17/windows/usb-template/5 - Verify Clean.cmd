@echo off
setlocal EnableExtensions
cd /d "%SystemDrive%\"
title Verify Duckbert course removal

set "SCRIPT="
if exist "%~dp0payload\course\windows\verify-clean.ps1" set "SCRIPT=%~dp0payload\course\windows\verify-clean.ps1"
if not defined SCRIPT if exist "%~dp0..\verify-clean.ps1" set "SCRIPT=%~dp0..\verify-clean.ps1"

if not defined SCRIPT (
    echo.
    echo  Verify script not found.
    echo  Copy the CONTENTS of windows\dist\DuckbertCourse-USB\ to the USB root,
    echo  or run this from the repo's windows\usb-template folder.
    echo.
    pause
    exit /b 1
)

powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT%" -Root "%SystemDrive%\DuckbertCourse" -NoPause
echo.
pause
endlocal
