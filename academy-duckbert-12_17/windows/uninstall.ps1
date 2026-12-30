#requires -Version 5.1
<#
    Remove the Duckbert course from a Windows laptop.

    Normal use:
        Remove Duckbert Course.cmd

    Emergency use:
        PANIC - Remove Duckbert Course.cmd

    The normal path asks the teacher to type REMOVE, then offers to save student
    outputs on the Desktop. The panic path asks the teacher to type PANIC and
    then deletes the whole install after a short countdown, which is what you
    want when a laptop must be handed back clean. Pass -Force to skip the typed
    confirmation in an unattended classroom script.

    This only ever deletes the install root, which must carry the state.json
    marker written by install.ps1. It never touches system Python, PATH,
    registry, services, drivers or firewall rules, because the installer never
    changed them.
#>
[CmdletBinding()]
param(
    [string]$Root = "",
    [switch]$Panic,
    [switch]$KeepOutputs,
    [switch]$KeepCourse,
    [switch]$Force,
    [int]$Countdown = -1
)

$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\common.ps1"

function Get-OutsideTempDirectory {
    $base = $env:LOCALAPPDATA
    if (-not $base) {
        $base = Join-Path $env:USERPROFILE 'AppData\Local'
    }
    $temp = Join-Path $base 'Temp'
    New-Item -ItemType Directory -Force -Path $temp | Out-Null
    return $temp
}

function Remove-InstalledRootNow {
    param([Parameter(Mandatory = $true)][string]$TargetRoot)

    try {
        Remove-Item -LiteralPath $TargetRoot -Recurse -Force -ErrorAction Stop
        return $true
    } catch {
        Write-Host ("Could not delete the folder yet: {0}" -f $_.Exception.Message) -ForegroundColor Yellow
        return $false
    }
}

function Schedule-InstalledRootRemoval {
    param([Parameter(Mandatory = $true)][string]$TargetRoot)

    $temp = Get-OutsideTempDirectory
    $cleanup = Join-Path $temp ('duckbert-remove-' + [guid]::NewGuid().ToString('N') + '.ps1')
    $escapedRoot = $TargetRoot.Replace("'", "''")
    $content = @"
Start-Sleep -Seconds 2
for (`$i = 0; `$i -lt 20; `$i++) {
    if (-not (Test-Path -LiteralPath '$escapedRoot')) { break }
    try {
        Remove-Item -LiteralPath '$escapedRoot' -Recurse -Force -ErrorAction Stop
    } catch {
        Start-Sleep -Seconds 1
    }
}
Remove-Item -LiteralPath `$PSCommandPath -Force -ErrorAction SilentlyContinue
"@
    Set-Content -LiteralPath $cleanup -Value $content -Encoding ASCII
    Start-Process -FilePath 'powershell.exe' -ArgumentList @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', ('"' + $cleanup + '"')) -WindowStyle Hidden | Out-Null
    Write-Host 'The folder is in use by this window; removal has been scheduled and will finish in a few seconds.' -ForegroundColor Yellow
    Write-Host 'Close any Explorer or terminal window pointing inside the folder if it does not disappear.' -ForegroundColor Yellow
}

function Save-StudentOutputs {
    param(
        [Parameter(Mandatory = $true)][string]$TargetRoot,
        [Parameter(Mandatory = $true)][string]$Destination
    )

    New-Item -ItemType Directory -Force -Path $Destination | Out-Null
    $copied = @()

    $labsOutput = Join-Path $TargetRoot 'course\labs\output'
    if (Test-Path -LiteralPath $labsOutput) {
        $dest = Join-Path $Destination 'labs-output'
        Copy-Item -LiteralPath $labsOutput -Destination $dest -Recurse -Force
        $copied += $dest
    }

    $recordings = Join-Path $TargetRoot 'duckbert\control\logs'
    if (Test-Path -LiteralPath $recordings) {
        $dest = Join-Path $Destination 'lab1-recordings'
        Copy-Item -LiteralPath $recordings -Destination $dest -Recurse -Force
        $copied += $dest
    }

    # Student notebook edits, the tuned gait and the edited robot XML live in
    # course\labs. Keep them too, otherwise a class of XML experiments is lost.
    $labs = Join-Path $TargetRoot 'course\labs'
    if (Test-Path -LiteralPath $labs) {
        $workFiles = @()
        foreach ($name in @('my_gait.json', 'my_robot.xml')) {
            $candidate = Join-Path $labs $name
            if (Test-Path -LiteralPath $candidate) { $workFiles += $candidate }
        }
        $workFiles += @(Get-ChildItem -LiteralPath $labs -Filter '*.ipynb' -File -ErrorAction SilentlyContinue | ForEach-Object { $_.FullName })
        if ($workFiles.Count -gt 0) {
            $dest = Join-Path $Destination 'labs-work'
            New-Item -ItemType Directory -Force -Path $dest | Out-Null
            foreach ($file in $workFiles) {
                Copy-Item -LiteralPath $file -Destination $dest -Force
            }
            $copied += $dest
        }
    }

    if ($copied.Count -gt 0) {
        Write-Host 'Saved student outputs:' -ForegroundColor Green
        foreach ($path in $copied) { Write-Host "  $path" }
    } else {
        Write-Host 'No student outputs were found; nothing to save.'
    }
}

try {
    if (-not $Root) {
        $Root = Join-Path $env:SystemDrive 'DuckbertCourse'
    }
    if ($Root -match '^[A-Za-z]:\\?$' -or $Root -match '^[A-Za-z]:$') {
        throw 'Refusing to remove a drive root.'
    }
    $Root = [System.IO.Path]::GetFullPath($Root).TrimEnd('\')

    if (-not (Test-Path -LiteralPath $Root)) {
        Write-Host "Nothing to remove: $Root does not exist." -ForegroundColor Green
        # The folder may be gone while shortcuts that point at it remain.
        Remove-ToolkitShortcuts -Root $Root
        exit 0
    }

    $state = $null
    $markerOk = $false
    $statePath = Join-Path $Root 'state.json'
    if (Test-Path -LiteralPath $statePath) {
        try {
            $state = Get-Content -LiteralPath $statePath -Raw | ConvertFrom-Json
            $markerOk = [bool]($state.toolkitId -and $state.root)
        } catch {
            $markerOk = $false
        }
    }

    if ($markerOk -and $state.root) {
        $stateRoot = [System.IO.Path]::GetFullPath([string]$state.root).TrimEnd('\')
        if ($stateRoot -ne $Root) {
            throw "The installer marker belongs to $stateRoot, not $Root. Pass the correct -Root."
        }
    }

    if (-not $markerOk) {
        $sanity = (Test-Path -LiteralPath (Join-Path $Root 'course\labs\duckbert_common.py')) -and
                  (Test-Path -LiteralPath (Join-Path $Root 'tools\run-control.py'))
        if (-not $Force -and -not $Panic) {
            throw "Refusing to delete $Root because it does not carry the Duckbert installer marker. Use -Force only if you are certain."
        }
        if (-not $sanity) {
            throw "Refusing to delete ${Root}: it does not look like a Duckbert course install."
        }
        Write-Host 'The installer marker is missing; continuing because the folder looks like a course install and -Force/-Panic was used.' -ForegroundColor Yellow
    }

    if ($Panic) {
        if (-not $Force) {
            $confirm = Read-Host "TEACHER ONLY - Type PANIC in all caps to permanently delete $Root"
            if ($confirm -cne 'PANIC') {
                Write-Host 'Cancelled.'
                exit 0
            }
        }
        $Force = $true
        $KeepOutputs = $false
        $KeepCourse = $false
        if ($Countdown -lt 0) { $Countdown = 5 }
        Write-Host ''
        Write-Host '  PANIC REMOVE - DUCKBERT COURSE' -ForegroundColor Red
        Write-Host '  This deletes the course, Python, Duckbert, notebooks and all outputs.' -ForegroundColor Red
        Write-Host '  The USB stick is not touched.' -ForegroundColor Red
        for ($i = $Countdown; $i -gt 0; $i--) {
            Write-Host ("  Removing in {0} s - press Ctrl+C to cancel..." -f $i) -ForegroundColor Red
            Start-Sleep -Seconds 1
        }
    } elseif (-not $Force) {
        $confirm = Read-Host ("TEACHER ONLY - Type REMOVE in all caps to uninstall Duckbert Course from {0}" -f $Root)
        if ($confirm -cne 'REMOVE') {
            Write-Host 'Cancelled.'
            exit 0
        }
        if (-not $KeepOutputs -and -not $KeepCourse) {
            $save = Read-Host 'Save student outputs (labs\output, Lab 1 recordings, notebooks and edits) to the Desktop? [y/N]'
            if ($save -match '^[yY]') { $KeepOutputs = $true }
        }
    }

    Write-Host 'Stopping toolkit processes...'
    Stop-ToolkitProcesses -Root $Root

    if ($KeepOutputs) {
        $desktop = Get-DesktopPath
        if (-not $desktop) { $desktop = Join-Path $env:USERPROFILE 'Desktop' }
        $stamp = Get-Date -Format 'yyyy-MM-dd_HHmmss'
        $destination = Join-Path $desktop ("Duckbert outputs " + $stamp)
        Save-StudentOutputs -TargetRoot $Root -Destination $destination
    }

    if ($KeepCourse) {
        $desktop = Get-DesktopPath
        if (-not $desktop) { $desktop = Join-Path $env:USERPROFILE 'Desktop' }
        $stamp = Get-Date -Format 'yyyy-MM-dd_HHmmss'
        $destination = Join-Path $desktop ("Duckbert course " + $stamp)
        $course = Join-Path $Root 'course'
        if (Test-Path -LiteralPath $course) {
            Write-Host 'Copying the course files to the Desktop...'
            Copy-Tree -Source $course -Destination $destination
            Write-Host ("Saved course files: {0}" -f $destination) -ForegroundColor Green
        }
    }

    Write-Host 'Removing shortcuts...'
    Remove-ToolkitShortcuts -Root $Root -State $state

    Set-Location -LiteralPath ($env:SystemDrive + '\')
    Write-Host 'Removing the install folder...'
    $removed = Remove-InstalledRootNow -TargetRoot $Root

    if (-not $removed) {
        Schedule-InstalledRootRemoval -TargetRoot $Root
    } else {
        Write-Host ''
        Write-Host 'Duckbert Course removed.' -ForegroundColor Green
    }

    Write-Host ''
    Write-Host 'The installer made no system-wide changes: no PATH, registry, service, driver or firewall edits.' -ForegroundColor Gray
    Write-Host 'Windows itself may retain execution history (Prefetch, event logs, USB history).' -ForegroundColor Gray
    Write-Host 'For a factory-clean laptop: remove the disposable Windows account as planned, or reimage.' -ForegroundColor Gray
    exit 0
}
catch {
    Write-Host ''
    Write-Host ("REMOVE FAILED: " + $_.Exception.Message) -ForegroundColor Red
    Write-Host 'You can run Remove Duckbert Course.cmd from the USB stick instead.' -ForegroundColor Yellow
    exit 1
}
