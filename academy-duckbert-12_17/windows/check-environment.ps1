#requires -Version 5.1
# Print a support-friendly summary of the installed course environment.

[CmdletBinding()]
param(
    [switch]$NoPause,
    [switch]$Render,
    [switch]$SkipBaseline
)

$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\common.ps1"

$Root = Split-Path -Parent $PSScriptRoot
Initialize-Toolkit -Root $Root

$python = Join-Path $Root 'venv\Scripts\python.exe'
$tools = Join-Path $Root 'tools'
$state = Get-ToolkitState -Root $Root

Write-Host ''
Write-Host '  DUCKBERT COURSE - ENVIRONMENT CHECK' -ForegroundColor Cyan
Write-Host ''
Write-Host ("Windows:        {0}" -f [Environment]::OSVersion.VersionString)
Write-Host ("PowerShell:     {0}" -f $PSVersionTable.PSVersion)
Write-Host ("Install root:   {0}" -f $Root)
if ($state) {
    Write-Host ("Bundle:         {0}" -f $state.bundle.bundleVersion)
    Write-Host ("Installed:      {0}" -f $state.installedAt)
    if ($state.bundle.course) { Write-Host ("Course commit:  {0}" -f $state.bundle.course.commit) }
    if ($state.bundle.duckbert) { Write-Host ("Duckbert commit:{0}" -f $state.bundle.duckbert.commit) }
}
Write-Host ''

$required = @(
    'tools\python\python.exe',
    'venv\Scripts\python.exe',
    'venv\Scripts\jupyter-lab.exe',
    'duckbert\dist\assets\robot.xml',
    'duckbert\dist\index.html',
    'course\labs\lab2b_five_dials.ipynb'
)
$missing = @()
foreach ($relative in $required) {
    if (-not (Test-Path -LiteralPath (Join-Path $Root $relative))) {
        $missing += $relative
    }
}
if ($missing.Count -gt 0) {
    Write-Host 'Missing files:' -ForegroundColor Red
    foreach ($item in $missing) { Write-Host "  $item" -ForegroundColor Red }
} else {
    Write-Host 'Required files: OK' -ForegroundColor Green
}

if (Test-Path -LiteralPath $python) {
    Write-Host ''
    Write-Host 'Python packages:' -ForegroundColor Cyan
    $probe = "import mujoco, matplotlib, jupyterlab, serial, curses, PIL; print('  mujoco', mujoco.__version__); print('  matplotlib', matplotlib.__version__); print('  jupyterlab', jupyterlab.__version__); print('  pyserial', serial.__version__); print('  pillow', PIL.__version__); print('  curses  OK (windows-curses)')"
    $probeRun = Invoke-Captured -FilePath $python -Arguments @('-c', $probe)
    foreach ($line in @($probeRun.Output)) { Write-Host ([string]$line) }
}

Write-Host ''
Write-Host 'COM ports:' -ForegroundColor Cyan
$ports = @(Get-ToolkitComPorts -Root $Root)
if ($ports.Count -eq 0) {
    Write-Host '  (none found)'
} else {
    foreach ($port in $ports) {
        Write-Host ("  {0}  {1}" -f $port.device, $port.description)
    }
}

if (-not $SkipBaseline) {
    Write-Host ''
    Write-Host 'Baseline simulation (12 s, expected ~0.95 m):' -ForegroundColor Cyan
    if (Test-Path -LiteralPath $python) {
        $run = Invoke-Captured -FilePath $python -Arguments @((Join-Path $tools 'smoke.py'))
        foreach ($line in @($run.Output)) {
            Write-Host ([string]$line)
        }
    }
}

if ($Render) {
    Write-Host ''
    Write-Host 'Offscreen renderer test (GIF fallback):' -ForegroundColor Cyan
    if (Test-Path -LiteralPath $python) {
        $run = Invoke-Captured -FilePath $python -Arguments @((Join-Path $tools 'render-test.py'))
        foreach ($line in @($run.Output)) {
            Write-Host ([string]$line)
        }
    }
}

Write-Host ''
Write-Host 'The interactive MuJoCo viewer is not opened by this check.'
Write-Host 'Run the Lab 2a notebook for the real viewer; use the GIF cell if the viewer cannot open.'
Write-Host ''
if (-not $NoPause) { Read-Host 'Press Enter to close' }
