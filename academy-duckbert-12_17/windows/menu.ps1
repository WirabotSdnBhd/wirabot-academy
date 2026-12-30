#requires -Version 5.1
# Control panel for the portable Duckbert course install.

$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\common.ps1"

$Root = Split-Path -Parent $PSScriptRoot
Initialize-Toolkit -Root $Root

function Show-Menu {
    try { Clear-Host } catch { }
    $state = Get-ToolkitState -Root $Root
    Write-Host ''
    Write-Host '  DUCKBERT ROBOTICS COURSE' -ForegroundColor Cyan
    Write-Host ("  {0}" -f $Root) -ForegroundColor DarkGray
    if ($state -and $state.versions -and $state.versions.mujoco) {
        Write-Host ("  MuJoCo {0}" -f $state.versions.mujoco) -ForegroundColor DarkGray
    }
    Write-Host ''
    Write-Host '  1  Start JupyterLab (the six labs)'
    Write-Host '  2  Lab 1 - drive the real robot over USB'
    Write-Host '  3  Lab 1 - drive the real robot over Wi-Fi'
    Write-Host '  J  Join the robot to Wi-Fi over USB'
    Write-Host '  4  Browser simulator (offline)'
    Write-Host '  5  Open the slide decks'
    Write-Host '  6  Reset the sandbox (between groups)'
    Write-Host '  7  Check environment / rerun baseline'
    Write-Host '  V  Verify this installation'
    Write-Host '  F  Full verification (headless notebooks)'
    Write-Host '  8  Open the labs folder (notebooks)'
    Write-Host '  0  Exit'
    Write-Host ''
    Write-Host '  ------------------------ TEACHER ONLY ------------------------' -ForegroundColor Yellow
    Write-Host '  9  [TEACHER ONLY] Remove the course from this laptop' -ForegroundColor Yellow
    Write-Host '  P  [TEACHER ONLY] PANIC - remove everything immediately' -ForegroundColor Red
    Write-Host ''
}

while ($true) {
    Show-Menu
    $choice = [string](Read-Host 'Choose an option')
    if (-not $choice) { continue }
    $choice = $choice.Trim().ToUpperInvariant()

    switch ($choice) {
        '1' {
            Start-ToolkitWindow -ScriptPath (Join-Path $PSScriptRoot 'start-jupyter.ps1')
        }
        '2' {
            Start-ToolkitWindow -ScriptPath (Join-Path $PSScriptRoot 'start-lab1.ps1')
        }
        '3' {
            $arguments = @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', ('"' + (Join-Path $PSScriptRoot 'start-lab1.ps1') + '"'), '-Wifi')
            Start-Process -FilePath 'powershell.exe' -ArgumentList $arguments -WorkingDirectory $Root | Out-Null
        }
        'J' {
            Start-ToolkitWindow -ScriptPath (Join-Path $PSScriptRoot 'join-wifi.ps1')
        }
        '4' {
            Start-ToolkitWindow -ScriptPath (Join-Path $PSScriptRoot 'start-sim.ps1')
        }
        '5' {
            & (Join-Path $PSScriptRoot 'open-slides.ps1')
        }
        '6' {
            & (Join-Path $PSScriptRoot 'reset-sandbox.ps1') -NoPause
            Read-Host 'Press Enter to return to the menu'
        }
        '7' {
            & (Join-Path $PSScriptRoot 'check-environment.ps1') -NoPause
            Read-Host 'Press Enter to return to the menu'
        }
        'V' {
            & (Join-Path $PSScriptRoot 'verify-install.ps1') -NoPause
            Read-Host 'Press Enter to return to the menu'
        }
        'F' {
            & (Join-Path $PSScriptRoot 'verify-install.ps1') -NoPause -RunNotebooks
            Read-Host 'Press Enter to return to the menu'
        }
        '8' {
            Start-Process -FilePath 'explorer.exe' -ArgumentList ('"' + (Join-Path $Root 'course\labs') + '"') | Out-Null
        }
        '9' {
            & (Join-Path $PSScriptRoot 'uninstall.ps1') -Root $Root
            return
        }
        'P' {
            & (Join-Path $PSScriptRoot 'uninstall.ps1') -Root $Root -Panic -Countdown 5
            return
        }
        '0' {
            return
        }
        default {
            Write-Host 'Unknown option.' -ForegroundColor Yellow
            Start-Sleep -Seconds 1
        }
    }
}
