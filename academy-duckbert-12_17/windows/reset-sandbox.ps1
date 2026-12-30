#requires -Version 5.1
# Restore the notebooks and student-edited files to their pristine state.

[CmdletBinding()]
param(
    [string]$Root = (Split-Path -Parent $PSScriptRoot),
    [switch]$NoPause,
    [switch]$Force
)

$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\common.ps1"

Initialize-Toolkit -Root $Root

$labs = Join-Path $Root 'course\labs'
$pristine = Join-Path $labs 'pristine'
$output = Join-Path $labs 'output'

if (-not (Test-Path -LiteralPath $pristine)) {
    Write-Host "Pristine folder not found: $pristine" -ForegroundColor Red
    if (-not $NoPause) { Read-Host 'Press Enter to close' }
    exit 1
}

# A reset while JupyterLab has the notebooks open can be overwritten by the
# browser's next autosave. Warn instead of silently losing the reset.
$jupyterRunning = $false
try {
    $processes = @(Get-CimInstance Win32_Process -ErrorAction Stop)
    foreach ($process in $processes) {
        if ($process.ProcessId -eq $PID) { continue }
        $underRoot = $false
        if ($process.ExecutablePath -and $process.ExecutablePath.StartsWith($Root, [System.StringComparison]::OrdinalIgnoreCase)) {
            $underRoot = $true
        }
        if ($process.CommandLine -and $process.CommandLine.IndexOf($Root, [System.StringComparison]::OrdinalIgnoreCase) -ge 0) {
            $underRoot = $true
        }
        if (-not $underRoot) { continue }
        if ($process.Name -match '^(python|pythonw|jupyter|jupyter-lab)\.exe$' -or
            ($process.CommandLine -and $process.CommandLine -match 'jupyter-lab')) {
            $jupyterRunning = $true
            break
        }
    }
} catch {
    # Process enumeration is best-effort; never block a reset on it.
}

if (-not $Force) {
    if ($jupyterRunning) {
        Write-Host 'WARNING: JupyterLab appears to be open. Resetting while notebooks are open can cause save conflicts.' -ForegroundColor Yellow
    }
    $ans = Read-Host 'Reset all notebooks, my_gait.json and my_robot.xml to pristine? [y/N]'
    if ($ans -notmatch '^[yY]') {
        Write-Host 'Cancelled.'
        if (-not $NoPause) { Read-Host 'Press Enter to close' }
        exit 0
    }
}

Write-Host 'Restoring pristine notebooks and data...' -ForegroundColor Cyan
Get-ChildItem -LiteralPath $pristine -File | ForEach-Object {
    Copy-Item -LiteralPath $_.FullName -Destination $labs -Force
}

if (Test-Path -LiteralPath $output) {
    Get-ChildItem -LiteralPath $output -Force | Where-Object { $_.Name -ne '.gitkeep' } | Remove-Item -Recurse -Force
} else {
    New-Item -ItemType Directory -Force -Path $output | Out-Null
}
if (-not (Test-Path -LiteralPath (Join-Path $output '.gitkeep'))) {
    New-Item -ItemType File -Force -Path (Join-Path $output '.gitkeep') | Out-Null
}

$checkpoints = Join-Path $labs '.ipynb_checkpoints'
if (Test-Path -LiteralPath $checkpoints) { Remove-Item -LiteralPath $checkpoints -Recurse -Force }

$clown = Join-Path $labs '_clown_tmp.xml'
if (Test-Path -LiteralPath $clown) { Remove-Item -LiteralPath $clown -Force }

Write-Host 'Sandbox clean.' -ForegroundColor Green
Write-Host 'Lab 1 recordings in duckbert\control\logs were kept for Lab 2e.'
Write-Host 'If JupyterLab is open in your browser, reload the tab and click Kernel -> Restart Kernel.' -ForegroundColor Yellow
if (-not $NoPause) { Read-Host 'Press Enter to close' }
