#requires -Version 5.1
# Serve the built browser simulator locally with the cross-origin isolation
# headers it needs. No Node.js and no internet connection required.

$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\common.ps1"

$Root = Split-Path -Parent $PSScriptRoot
Initialize-Toolkit -Root $Root

$python = Join-Path $Root 'venv\Scripts\python.exe'
$server = Join-Path $Root 'tools\serve-sim.py'

if (-not (Test-Path -LiteralPath $python) -or -not (Test-Path -LiteralPath $server)) {
    Write-Host 'The browser simulator server is not installed. Run the installer again.' -ForegroundColor Red
    Read-Host 'Press Enter to close'
    exit 1
}

try { $Host.UI.RawUI.WindowTitle = 'Duckbert - browser simulator' } catch { }

Write-Host 'Starting the offline browser simulator...' -ForegroundColor Cyan
Write-Host 'Controls: WASD or Arrow keys to walk & turn | Space to pause | R to reset'
Write-Host 'Keep this window open while using the simulator. Close it or press Ctrl+C to stop.'
Write-Host ''

& $python $server --root $Root --port 8768

Write-Host ''
Write-Host 'Simulator server stopped.'
Read-Host 'Press Enter to close this window'
