#requires -Version 5.1
# Join the real Duckbert to the venue Wi-Fi over USB.

[CmdletBinding()]
param([string]$Port = "")

$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\common.ps1"

$Root = Split-Path -Parent $PSScriptRoot
Initialize-Toolkit -Root $Root

$python = Join-Path $Root 'venv\Scripts\python.exe'
$script = Join-Path $Root 'tools\wifi-join.py'

if (-not (Test-Path -LiteralPath $python) -or -not (Test-Path -LiteralPath $script)) {
    Write-Host 'The Wi-Fi join helper is not installed. Run the installer again.' -ForegroundColor Red
    Read-Host 'Press Enter to close'
    exit 1
}

try { $Host.UI.RawUI.WindowTitle = 'Duckbert - join Wi-Fi' } catch { }

Write-Host 'Joining Duckbert to Wi-Fi over USB.' -ForegroundColor Cyan
Write-Host 'Use a 2.4 GHz WPA2 network. The password is typed hidden and is not saved by this tool.'
Write-Host 'Stop any running Lab 1 window first: the serial port allows one program at a time.'
Write-Host ''

$arguments = @($script, '--root', $Root)
if ($Port) { $arguments += @('--port', $Port) }
& $python @arguments

Write-Host ''
Write-Host 'Wi-Fi join helper finished.'
Read-Host 'Press Enter to close this window'
