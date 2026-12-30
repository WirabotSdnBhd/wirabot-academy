@echo off
setlocal EnableExtensions
cd /d "%SystemDrive%\"
title Install Duckbert course

set "PAYLOAD="
if exist "%~dp0payload\course\windows\install.ps1" set "PAYLOAD=%~dp0payload"
if not defined PAYLOAD if exist "%~dp0..\dist\DuckbertCourse-USB\payload\course\windows\install.ps1" set "PAYLOAD=%~dp0..\dist\DuckbertCourse-USB\payload"

if not defined PAYLOAD (
    echo.
    echo  Offline payload not found.
    echo.
    echo  This is the template folder, not the built USB bundle.
    echo  Build it on a machine with internet:
    echo.
    echo      python windows\prepare-bundle.py
    echo.
    echo  Then copy the CONTENTS of windows\dist\DuckbertCourse-USB\ to the
    echo  USB root and run 2 - Install Duckbert Course.cmd there.
    echo.
    pause
    exit /b 1
)

echo.
echo  Duckbert robotics course - offline installer
echo.
echo  Installs under: %SystemDrive%\DuckbertCourse
echo  Payload:        %PAYLOAD%
echo  No administrator rights, network or system changes required.
echo.
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%PAYLOAD%\course\windows\install.ps1" -BundlePath "%PAYLOAD%"
if errorlevel 1 (
    echo.
    echo  Installation failed. The log is in %SystemDrive%\DuckbertCourse\logs.
    pause
) else (
    echo.
    pause
)
endlocal
