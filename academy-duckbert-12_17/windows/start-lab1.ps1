#requires -Version 5.1
# Start the Lab 1 bridge to the real Duckbert (USB serial or Wi-Fi).

[CmdletBinding()]
param(
    [string]$Port = "",
    [switch]$Usb,
    [switch]$Wifi,
    [string]$WifiUrl = 'tcp://duckbert.local:2323',
    [int]$HttpPort = 0
)

$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\common.ps1"

$Root = Split-Path -Parent $PSScriptRoot
Initialize-Toolkit -Root $Root

$python = Join-Path $Root 'venv\Scripts\python.exe'
$control = Join-Path $Root 'tools\run-control.py'

if (-not (Test-Path -LiteralPath $python) -or -not (Test-Path -LiteralPath $control)) {
    Write-Host 'The Lab 1 bridge is not installed. Run the installer again.' -ForegroundColor Red
    Read-Host 'Press Enter to close'
    exit 1
}

if (-not $Wifi) {
    $Usb = $true
}
if ($HttpPort -le 0) {
    $HttpPort = Find-FreeTcpPort -Start 8080 -End 8090
}

$arguments = @($control, '--root', $Root, '--http', ([string]$HttpPort))
if ($Wifi) {
    $arguments += @('--wifi', $WifiUrl)
} else {
    $arguments += '--usb'
    if ($Port) {
        $arguments += @('--port', $Port)
    }
}

try { $Host.UI.RawUI.WindowTitle = 'Duckbert - Lab 1 real robot' } catch { }

if ($Wifi) {
    Write-Host ("Starting Lab 1 over Wi-Fi ({0})..." -f $WifiUrl) -ForegroundColor Cyan
} else {
    Write-Host 'Starting Lab 1 over USB...' -ForegroundColor Cyan
}
if ($Wifi) {
    Write-Host 'Make sure the robot is switched ON and joined to the same Wi-Fi network, then try again.'
} else {
    Write-Host 'Plug the robot in with USB, switch him ON, then try again.'
}
Write-Host 'Keep this window open while driving. Close it or press Ctrl+C to stop.'
Write-Host ''

& $python @arguments

Write-Host ''
Write-Host 'Lab 1 bridge stopped.'
Read-Host 'Press Enter to close this window'
