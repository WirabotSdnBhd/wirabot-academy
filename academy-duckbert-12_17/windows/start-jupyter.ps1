#requires -Version 5.1
# Start JupyterLab against the six course notebooks.

$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\common.ps1"

$Root = Split-Path -Parent $PSScriptRoot
Initialize-Toolkit -Root $Root

$jupyter = Join-Path $Root 'venv\Scripts\jupyter-lab.exe'
$labs = Join-Path $Root 'course\labs'

if (-not (Test-Path -LiteralPath $jupyter)) {
    Write-Host 'JupyterLab is not installed. Run the installer again.' -ForegroundColor Red
    Read-Host 'Press Enter to close'
    exit 1
}
if (-not (Test-Path -LiteralPath $labs)) {
    Write-Host "Course folder not found: $labs" -ForegroundColor Red
    Read-Host 'Press Enter to close'
    exit 1
}

try { $Host.UI.RawUI.WindowTitle = 'Duckbert - JupyterLab' } catch { }

Write-Host 'Starting JupyterLab...' -ForegroundColor Cyan
Write-Host "Notebooks: $labs"
Write-Host 'The browser should open by itself. Close this window or press Ctrl+C twice to stop.'
Write-Host ''

Set-Location -LiteralPath $labs
& $jupyter --notebook-dir $labs --ip 127.0.0.1

Write-Host ''
Write-Host 'JupyterLab stopped.'
Read-Host 'Press Enter to close this window'
