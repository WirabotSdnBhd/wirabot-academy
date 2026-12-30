#requires -Version 5.1
<#
    Verify that the Duckbert course has been fully removed from a Windows 11
    laptop. Run this from the USB stick after Remove/PANIC.

    It checks the install root, shortcuts, PATH, user environment, Add/Remove
    Programs entries, services, scheduled tasks, firewall application rules and
    leftover cleanup scripts. It cannot erase Windows' own Prefetch/event-log/
    USB-device history; those are expected and are called out in the report.
#>
[CmdletBinding()]
param(
    [string]$Root = "",
    [switch]$NoPause
)

$ErrorActionPreference = 'Stop'

if (-not $Root) {
    $Root = Join-Path $env:SystemDrive 'DuckbertCourse'
}
$Root = [System.IO.Path]::GetFullPath($Root).TrimEnd('\')
$script:Results = @()

function Add-Result {
    param(
        [Parameter(Mandatory = $true)][string]$Name,
        [Parameter(Mandatory = $true)][ValidateSet('PASS', 'FAIL', 'WARN', 'INFO')][string]$Status,
        [string]$Detail = ''
    )
    $script:Results += [pscustomobject]@{ Name = $Name; Status = $Status; Detail = $Detail }
    $colour = 'Green'
    if ($Status -eq 'FAIL') { $colour = 'Red' }
    if ($Status -eq 'WARN') { $colour = 'Yellow' }
    if ($Status -eq 'INFO') { $colour = 'Gray' }
    $line = "[$Status] $Name"
    if ($Detail) { $line += " - $Detail" }
    Write-Host $line -ForegroundColor $colour
}

function Get-DesktopDirectory {
    return [Environment]::GetFolderPath('Desktop')
}

Write-Host ''
Write-Host '  DUCKBERT COURSE - POST-REMOVAL CHECK' -ForegroundColor Cyan
Write-Host ("  Checking: {0}" -f $Root)
Write-Host ''

# ---------------------------------------------------------------- root
# A scheduled background cleanup may still be finishing right after removal.
if (Test-Path -LiteralPath $Root) {
    Start-Sleep -Seconds 3
}
Add-Result -Name 'Install root absent' -Status ($(if (Test-Path -LiteralPath $Root) { 'FAIL' } else { 'PASS' })) -Detail ($(if (Test-Path -LiteralPath $Root) { 'still exists: ' + $Root } else { $Root }))

# ---------------------------------------------------------------- processes
try {
    $processes = @(Get-CimInstance Win32_Process -ErrorAction Stop | Where-Object {
        $_.ProcessId -ne $PID -and
        $_.Name -notin @('powershell.exe', 'cmd.exe', 'conhost.exe', 'explorer.exe') -and (
            ($_.ExecutablePath -and $_.ExecutablePath.IndexOf($Root, [System.StringComparison]::OrdinalIgnoreCase) -ge 0) -or
            ($_.CommandLine -and $_.CommandLine.IndexOf($Root, [System.StringComparison]::OrdinalIgnoreCase) -ge 0)
        )
    })
    Add-Result -Name 'No toolkit process' -Status ($(if ($processes.Count) { 'FAIL' } else { 'PASS' })) -Detail ($(if ($processes.Count) { ($processes | ForEach-Object { $_.Name }) -join ', ' } else { 'none' }))
} catch {
    Add-Result -Name 'No toolkit process' -Status WARN -Detail $_.Exception.Message
}

# ---------------------------------------------------------------- shortcuts
$desktop = Get-DesktopDirectory
$wsh = $null
try { $wsh = New-Object -ComObject WScript.Shell } catch { }
foreach ($name in @('Duckbert Course.lnk', 'PANIC - Remove Duckbert Course.lnk')) {
    $path = Join-Path $desktop $name
    if (-not (Test-Path -LiteralPath $path)) {
        Add-Result -Name ("Shortcut absent: " + $name) -Status PASS
        continue
    }
    $target = ''
    if ($wsh) {
        try { $target = $wsh.CreateShortcut($path).TargetPath } catch { }
    }
    if ($target -and $target.IndexOf($Root, [System.StringComparison]::OrdinalIgnoreCase) -ge 0) {
        Add-Result -Name ("Shortcut absent: " + $name) -Status FAIL -Detail $path
    } elseif ($target) {
        Add-Result -Name ("Shortcut absent: " + $name) -Status PASS -Detail ("points elsewhere: " + $target)
    } else {
        Add-Result -Name ("Shortcut absent: " + $name) -Status WARN -Detail ("file exists, could not read target: " + $path)
    }
}

# ---------------------------------------------------------------- PATH / environment
$userPath = [Environment]::GetEnvironmentVariable('Path', 'User')
$machinePath = [Environment]::GetEnvironmentVariable('Path', 'Machine')
$allPath = (([string]$userPath) + ';' + ([string]$machinePath))
Add-Result -Name 'PATH clean' -Status ($(if ($allPath.IndexOf($Root, [System.StringComparison]::OrdinalIgnoreCase) -ge 0) { 'FAIL' } else { 'PASS' })) -Detail 'user + machine PATH'

try {
    $userEnv = Get-ItemProperty -Path 'HKCU:\Environment' -ErrorAction Stop
    $envText = ($userEnv.PSObject.Properties | ForEach-Object { [string]$_.Value }) -join "`n"
    Add-Result -Name 'User environment clean' -Status ($(if ($envText.IndexOf($Root, [System.StringComparison]::OrdinalIgnoreCase) -ge 0) { 'FAIL' } else { 'PASS' })) -Detail 'HKCU:\Environment'
} catch {
    Add-Result -Name 'User environment clean' -Status WARN -Detail $_.Exception.Message
}

# ---------------------------------------------------------------- uninstall entries
$uninstallRoots = @(
    'HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*',
    'HKLM:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*',
    'HKLM:\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*'
)
$uninstallMatches = @()
foreach ($uninstallRoot in $uninstallRoots) {
    $uninstallMatches += @(Get-ItemProperty -Path $uninstallRoot -ErrorAction SilentlyContinue | Where-Object {
        ($_.InstallLocation -and ([string]$_.InstallLocation).IndexOf($Root, [System.StringComparison]::OrdinalIgnoreCase) -ge 0) -or
        ($_.DisplayName -and ([string]$_.DisplayName) -match 'Duckbert Course')
    })
}
Add-Result -Name 'No Add/Remove Programs entry' -Status ($(if ($uninstallMatches.Count) { 'FAIL' } else { 'PASS' })) -Detail ($(if ($uninstallMatches.Count) { $uninstallMatches[0].DisplayName } else { 'none' }))

# ---------------------------------------------------------------- services
try {
    $services = @(Get-CimInstance Win32_Service -ErrorAction Stop | Where-Object {
        $_.PathName -and $_.PathName.IndexOf($Root, [System.StringComparison]::OrdinalIgnoreCase) -ge 0
    })
    Add-Result -Name 'No Windows service' -Status ($(if ($services.Count) { 'FAIL' } else { 'PASS' })) -Detail ($(if ($services.Count) { $services[0].Name } else { 'none' }))
} catch {
    Add-Result -Name 'No Windows service' -Status WARN -Detail $_.Exception.Message
}

# ---------------------------------------------------------------- scheduled tasks
try {
    $tasks = @(Get-ScheduledTask -ErrorAction Stop | Where-Object {
        $_.Actions | Where-Object {
            $_.Execute -and $_.Execute.IndexOf($Root, [System.StringComparison]::OrdinalIgnoreCase) -ge 0
        }
    })
    Add-Result -Name 'No scheduled task' -Status ($(if ($tasks.Count) { 'FAIL' } else { 'PASS' })) -Detail ($(if ($tasks.Count) { $tasks[0].TaskName } else { 'none' }))
} catch {
    Add-Result -Name 'No scheduled task' -Status WARN -Detail 'Get-ScheduledTask unavailable; check manually'
}

# ---------------------------------------------------------------- firewall
try {
    $firewall = @(Get-NetFirewallApplicationFilter -ErrorAction Stop | Where-Object {
        $_.Program -and $_.Program.IndexOf($Root, [System.StringComparison]::OrdinalIgnoreCase) -ge 0
    })
    Add-Result -Name 'No firewall application rule' -Status ($(if ($firewall.Count) { 'FAIL' } else { 'PASS' })) -Detail ($(if ($firewall.Count) { 'rule present' } else { 'none' }))
} catch {
    Add-Result -Name 'No firewall application rule' -Status WARN -Detail 'could not query firewall rules (may need elevation); check manually'
}

# ---------------------------------------------------------------- leftover cleanup script
$temp = Join-Path $env:LOCALAPPDATA 'Temp'
$cleanupLeftovers = @()
if (Test-Path -LiteralPath $temp) {
    $cleanupLeftovers = @(Get-ChildItem -LiteralPath $temp -Filter 'duckbert-remove-*.ps1' -File -ErrorAction SilentlyContinue)
}
Add-Result -Name 'No cleanup script leftover' -Status ($(if ($cleanupLeftovers.Count) { 'WARN' } else { 'PASS' })) -Detail ($(if ($cleanupLeftovers.Count) { ($cleanupLeftovers | ForEach-Object { $_.Name }) -join ', ' } else { 'none' }))

# ---------------------------------------------------------------- caches that may pre-exist
$appDataJupyter = Join-Path $env:APPDATA 'jupyter'
$localJupyter = Join-Path $env:LOCALAPPDATA 'jupyter'
if ((Test-Path -LiteralPath $appDataJupyter) -or (Test-Path -LiteralPath $localJupyter)) {
    Add-Result -Name 'Jupyter profile folders' -Status WARN -Detail 'found in AppData; may be pre-existing or from a student launching jupyter-lab.exe directly instead of the launcher'
} else {
    Add-Result -Name 'Jupyter profile folders' -Status PASS -Detail 'none'
}

Add-Result -Name 'Windows execution history' -Status INFO -Detail 'Prefetch, event logs and USB device history are expected; remove the disposable account or reimage for a factory-clean laptop'

$fail = @($script:Results | Where-Object { $_.Status -eq 'FAIL' }).Count
$warn = @($script:Results | Where-Object { $_.Status -eq 'WARN' }).Count
Write-Host ''
Write-Host ("  RESULT: {0} failed, {1} warning(s)" -f $fail, $warn) -ForegroundColor ($(if ($fail -eq 0) { 'Green' } else { 'Red' }))
if ($fail -eq 0) {
    Write-Host '  No installer footprint found. This laptop is clean at the software level.' -ForegroundColor Green
} else {
    Write-Host '  Leftovers found. Review the FAIL lines above before handing the laptop back.' -ForegroundColor Red
}
Write-Host ''
if (-not $NoPause) { Read-Host 'Press Enter to close' }
if ($fail -gt 0) { exit 1 }
exit 0
