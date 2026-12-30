@echo off
setlocal EnableExtensions
cd /d "%SystemDrive%\"
color 4F
title PANIC - remove Duckbert course

rem These buttons only work from the USB root. A copy inside an installed
rem course (course\windows\usb-template) must never run its own uninstaller.
echo "%~dp0" | findstr /i /c:"\course\windows\usb-template\" >nul
if not errorlevel 1 (
    echo.
    echo  This is the installed course copy, not the USB stick.
    echo  Use "%SystemDrive%\DuckbertCourse\PANIC - Remove Duckbert Course.cmd" instead.
    echo.
    pause
    exit /b 1
)

set "SCRIPT=%~dp0payload\course\windows\uninstall.ps1"
if not exist "%SCRIPT%" set "SCRIPT="

if not defined SCRIPT (
    echo.
    echo  Remove script not found.
    echo  Copy the CONTENTS of windows\dist\DuckbertCourse-USB\ to the USB root
    echo  and run this button from there.
    echo.
    pause
    exit /b 1
)

powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT%" -Root "%SystemDrive%\DuckbertCourse" -Panic -Countdown 5
if errorlevel 1 pause
endlocal
