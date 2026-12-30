@echo off
setlocal EnableExtensions
cd /d "%SystemDrive%\"
title Duckbert robotics course - Windows 11

set "PAYLOAD="
if exist "%~dp0payload\course\windows\install.ps1" set "PAYLOAD=%~dp0payload"
if not defined PAYLOAD if exist "%~dp0..\dist\DuckbertCourse-USB\payload\course\windows\install.ps1" set "PAYLOAD=%~dp0..\dist\DuckbertCourse-USB\payload"

if not defined PAYLOAD (
    echo.
    echo  Offline payload not found.
    echo.
    echo  Run 1 - Start-Here.cmd from inside the extracted DuckbertCourse-USB folder,
    echo  or build the bundle on a machine with internet:
    echo.
    echo      python windows\prepare-bundle.py
    echo.
    echo  Then copy the CONTENTS of windows\dist\DuckbertCourse-USB\ to the USB.
    echo.
    pause
    exit /b 1
)

:menu
cls
echo.
echo   ============================================================
echo     DUCKBERT ROBOTICS COURSE - WINDOWS 11
echo   ============================================================
echo.
echo     1  Install this course on the laptop
echo     2  Verify the installation
echo     3  [TEACHER / AFTER CLASS ONLY] Remove the course (normal, offers outputs)
echo     4  [TEACHER / AFTER CLASS ONLY] PANIC - remove everything now
echo     5  Verify clean after removal
echo     0  Exit
echo.
set "choice="
set /p "choice=Choose an option: "
rem set /p leaves the variable undefined when stdin is closed (a script or
rem scheduler driving this menu). Without this the menu would loop forever.
if not defined choice goto end
if "%choice%"=="1" goto install
if "%choice%"=="2" goto verify
if "%choice%"=="3" goto remove
if "%choice%"=="4" goto panic
if "%choice%"=="5" goto verifyclean
if "%choice%"=="0" goto end
echo.
echo  Unknown option.
timeout /t 2 /nobreak >nul
goto menu

:install
echo.
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%PAYLOAD%\course\windows\install.ps1" -BundlePath "%PAYLOAD%"
echo.
pause
goto menu

:verify
set "VERIFY=%SystemDrive%\DuckbertCourse\tools\verify-install.ps1"
if exist "%VERIFY%" (
    echo.
    powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%VERIFY%" -NoPause
    echo.
    pause
) else (
    echo.
    echo  Duckbert Course is not installed yet. Choose option 1 first.
    pause
)
goto menu

:remove
set "REMOVE=%SystemDrive%\DuckbertCourse\tools\uninstall.ps1"
if not exist "%REMOVE%" set "REMOVE=%PAYLOAD%\course\windows\uninstall.ps1"
echo.
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%REMOVE%" -Root "%SystemDrive%\DuckbertCourse"
echo.
pause
goto menu

:panic
set "REMOVE=%SystemDrive%\DuckbertCourse\tools\uninstall.ps1"
if not exist "%REMOVE%" set "REMOVE=%PAYLOAD%\course\windows\uninstall.ps1"
echo.
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%REMOVE%" -Root "%SystemDrive%\DuckbertCourse" -Panic -Countdown 5
echo.
pause
goto end

:verifyclean
echo.
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%PAYLOAD%\course\windows\verify-clean.ps1" -Root "%SystemDrive%\DuckbertCourse" -NoPause
echo.
pause
goto menu

:end
endlocal
exit /b 0
