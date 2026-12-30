#requires -Version 5.1
<#
    Verify an installed Duckbert course on Windows 11.

    Fast run:
        Verify Install.cmd

    Full run, including four headless notebooks:
        powershell -NoProfile -ExecutionPolicy Bypass -File verify-install.ps1 -RunNotebooks

    The script checks the OS, the install marker, files, Python packages, the
    MuJoCo baseline, the offline simulator headers, Lab 1 helper imports, COM
    ports, shortcuts and the "no system-wide changes" footprint. It writes a
    timestamped log under logs\ and exits non-zero if a check fails.

    Notebooks Lab 2a (interactive viewer) and Lab 2d (student foot dials, GIF) are intentionally
    left for the manual checklist in windows/TESTING.md.
#>
[CmdletBinding()]
param(
    [switch]$RunNotebooks,
    [switch]$SkipSimulator,
    [switch]$NoPause
)

$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\common.ps1"

$Root = Split-Path -Parent $PSScriptRoot
Initialize-Toolkit -Root $Root

$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$logPath = Join-Path $Root ('logs\verify-' + $stamp + '.log')
Initialize-ToolkitLog -Path $logPath

$script:Results = @()

function Add-Result {
    param(
        [Parameter(Mandatory = $true)][string]$Name,
        [Parameter(Mandatory = $true)][ValidateSet('PASS', 'FAIL', 'WARN')][string]$Status,
        [string]$Detail = ''
    )

    $item = [pscustomobject]@{ Name = $Name; Status = $Status; Detail = $Detail }
    $script:Results += $item

    $colour = 'Green'
    if ($Status -eq 'FAIL') { $colour = 'Red' }
    if ($Status -eq 'WARN') { $colour = 'Yellow' }
    $line = "[$Status] $Name"
    if ($Detail) { $line += " - $Detail" }
    Write-ToolkitLog -Message $line -Colour $colour
}

function Add-Check {
    param(
        [Parameter(Mandatory = $true)][string]$Name,
        [Parameter(Mandatory = $true)][bool]$Pass,
        [string]$Detail = ''
    )
    if ($Pass) {
        Add-Result -Name $Name -Status PASS -Detail $Detail
    } else {
        Add-Result -Name $Name -Status FAIL -Detail $Detail
    }
}

function Add-Warning {
    param([string]$Name, [string]$Detail = '')
    Add-Result -Name $Name -Status WARN -Detail $Detail
}

function Invoke-Native {
    param([string]$FilePath, [string[]]$Arguments = @())
    $result = Invoke-Captured -FilePath $FilePath -Arguments $Arguments
    foreach ($line in @($result.Output)) { $text = [string]$line; if ($text.Trim()) { Write-ToolkitLog $text } }
    return $result
}

Write-Host ''
Write-Host '  DUCKBERT COURSE - INSTALL VERIFICATION' -ForegroundColor Cyan
Write-Host ("  {0}" -f $Root)
Write-Host ''

# ---------------------------------------------------------------- operating system
try {
    $os = Get-CimInstance Win32_OperatingSystem -ErrorAction Stop
    $build = [int]$os.BuildNumber
    Add-Check 'Windows 11 build' ($build -ge 22000) ("{0}, build {1}" -f $os.Caption, $build)
} catch {
    Add-Check 'Windows 11 build' $false $_.Exception.Message
}

Add-Check '64-bit process' ([Environment]::Is64BitOperatingSystem) $env:PROCESSOR_ARCHITECTURE

try {
    $sMode = (Get-ItemProperty -Path 'HKLM:\SYSTEM\CurrentControlSet\Control\CI\Policy' -Name 'SkuPolicyRequired' -ErrorAction Stop).SkuPolicyRequired
    Add-Check 'Windows S mode off' ($sMode -ne 1) ("SkuPolicyRequired=$sMode")
} catch {
    Add-Warning 'Windows S mode check' 'registry value not present (normal on many installs)'
}

$isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
Add-Result -Name 'Running account' -Status PASS -Detail ($(if ($isAdmin) { 'administrator (installer itself makes no system changes)' } else { 'standard user' }))

# ---------------------------------------------------------------- install marker and files
$state = Get-ToolkitState -Root $Root
Add-Check 'Installer marker' ($null -ne $state) 'state.json'
if ($state) {
    Add-Check 'Install status' ($state.status -eq 'installed') ([string]$state.status)
    if ($state.bundle) {
        Add-Result -Name 'Bundle version' -Status PASS -Detail ([string]$state.bundle.bundleVersion)
        if ($state.bundle.duckbert) {
            Add-Result -Name 'Duckbert commit' -Status PASS -Detail ([string]$state.bundle.duckbert.commit)
        }
    }
}

$required = @(
    'tools\python\python.exe',
    'venv\Scripts\python.exe',
    'venv\Scripts\jupyter-lab.exe',
    'venv\Scripts\jupyter-nbconvert.exe',
    'course\labs\duckbert_common.py',
    'course\labs\duckbert_replay.py',
    'course\labs\pictures\five_dials.png',
    'course\labs\lab2b_five_dials.ipynb',
    'duckbert\dist\assets\robot.xml',
    'duckbert\dist\index.html',
    'duckbert\control\duckbert_web.py',
    'duckbert\control\drive.html',
    'duckbert\control\calibrate.html',
    'duckbert\control\wifi_join.py'
)
$missing = @($required | Where-Object { -not (Test-Path -LiteralPath (Join-Path $Root $_)) })
Add-Check 'Required files' ($missing.Count -eq 0) ($(if ($missing.Count) { 'missing: ' + ($missing -join ', ') } else { "$($required.Count) files present" }))

$venvPython = Join-Path $Root 'venv\Scripts\python.exe'
$pythonExe = Join-Path $Root 'tools\python\python.exe'

if (Test-Path -LiteralPath $venvPython) {
    $v = Invoke-Captured -FilePath $venvPython -Arguments @('--version')
    Add-Check 'Venv Python' ($v.Code -eq 0) (($v.Output | Out-String).Trim())
} else {
    Add-Check 'Venv Python' $false 'missing'
}

if (Test-Path -LiteralPath $pythonExe) {
    $v = Invoke-Captured -FilePath $pythonExe -Arguments @('--version')
    Add-Check 'Portable Python' ($v.Code -eq 0) (($v.Output | Out-String).Trim())
}

# ---------------------------------------------------------------- VC++ runtime DLLs
$runtimeNames = @('msvcp140.dll', 'msvcp140_atomic_wait.dll', 'vcruntime140.dll', 'vcruntime140_1.dll')
$scriptsDir = Join-Path $Root 'venv\Scripts'
$missingRuntime = @($runtimeNames | Where-Object { -not (Test-Path -LiteralPath (Join-Path $scriptsDir $_)) })
Add-Check 'MuJoCo VC++ runtime DLLs' ($missingRuntime.Count -eq 0) ($(if ($missingRuntime.Count) { 'missing: ' + ($missingRuntime -join ', ') } else { 'present beside venv python.exe' }))

# ---------------------------------------------------------------- packages, control import, baseline
$smokeScript = Join-Path $Root 'tools\smoke.py'
$smokeResult = $null
if ((Test-Path -LiteralPath $venvPython) -and (Test-Path -LiteralPath $smokeScript)) {
    Write-Host 'Running the 12 s MuJoCo baseline (this takes a few seconds)...' -ForegroundColor Cyan
    $run = Invoke-Native -FilePath $venvPython -Arguments @($smokeScript)
    $resultLine = @($run.Output | Where-Object { ([string]$_).StartsWith('RESULT:') } | Select-Object -Last 1)
    if ($run.Code -eq 0 -and $resultLine.Count -gt 0) {
        try {
            $smokeResult = ([string]$resultLine[0]).Substring('RESULT:'.Length) | ConvertFrom-Json
            Add-Check 'MuJoCo baseline' ([bool]$smokeResult.survived -and [double]$smokeResult.distance -ge 0.8) ("SURVIVED 12 s, walked {0} m" -f $smokeResult.distance)
            Add-Check 'Lab 1 control import' ([bool]$smokeResult.control) 'duckbert_console + curses + pyserial'
            Add-Result -Name 'Package versions' -Status PASS -Detail ("MuJoCo {0}, matplotlib {1}, JupyterLab {2}, pyserial {3}" -f $smokeResult.mujoco, $smokeResult.matplotlib, $smokeResult.jupyterlab, $smokeResult.pyserial)
        } catch {
            Add-Check 'MuJoCo baseline' $false ("could not parse smoke output: " + $_.Exception.Message)
        }
    } else {
        Add-Check 'MuJoCo baseline' $false ("exit code $($run.Code); see log")
    }
} else {
    Add-Check 'MuJoCo baseline' $false 'smoke.py or venv Python missing'
}

$jupyter = Join-Path $Root 'venv\Scripts\jupyter-lab.exe'
if (Test-Path -LiteralPath $jupyter) {
    $ver = Invoke-Native -FilePath $jupyter -Arguments @('--version')
    Add-Check 'JupyterLab version' ($ver.Code -eq 0) (($ver.Output | Out-String).Trim())
}

# ---------------------------------------------------------------- offline simulator
if (-not $SkipSimulator) {
    $server = Join-Path $Root 'tools\serve-sim.py'
    if ((Test-Path -LiteralPath $venvPython) -and (Test-Path -LiteralPath $server)) {
        $port = Find-FreeTcpPort -Start 8768 -End 8780
        $simOut = Join-Path $Root ('logs\sim-' + $stamp + '-out.log')
        $simErr = Join-Path $Root ('logs\sim-' + $stamp + '-err.log')
        $proc = $null
        try {
            $arguments = @(('"' + $server + '"'), '--root', ('"' + $Root + '"'), '--port', ([string]$port), '--no-open')
            $proc = Start-Process -FilePath $venvPython -ArgumentList $arguments -PassThru -WindowStyle Hidden -RedirectStandardOutput $simOut -RedirectStandardError $simErr
            $response = $null
            for ($i = 0; $i -lt 40; $i++) {
                Start-Sleep -Milliseconds 250
                try {
                    $response = Invoke-WebRequest -Uri ("http://127.0.0.1:{0}/" -f $port) -UseBasicParsing -TimeoutSec 5
                    break
                } catch {
                    if ($proc.HasExited) { break }
                }
            }

            if ($response -and $response.StatusCode -eq 200) {
                $coop = [string]$response.Headers['Cross-Origin-Opener-Policy']
                $coep = [string]$response.Headers['Cross-Origin-Embedder-Policy']
                Add-Check 'Offline simulator serves' ($response.Content -match 'Duckbert') ("HTTP 200, {0} bytes" -f $response.RawContentLength)
                Add-Check 'Simulator COOP/COEP' ($coop -eq 'same-origin' -and $coep -eq 'require-corp') ("COOP=$coop COEP=$coep")

                try {
                    $wasm = Invoke-WebRequest -Uri ("http://127.0.0.1:{0}/vendor/mujoco/mujoco.wasm" -f $port) -Method Head -UseBasicParsing -TimeoutSec 5
                    Add-Check 'Simulator wasm MIME' ($wasm.StatusCode -eq 200 -and ([string]$wasm.Headers['Content-Type']) -match 'application/wasm') ([string]$wasm.Headers['Content-Type'])
                } catch {
                    Add-Warning 'Simulator wasm MIME' $_.Exception.Message
                }
            } else {
                $err = ''
                if (Test-Path -LiteralPath $simErr) { $err = (Get-Content -LiteralPath $simErr -Raw).Trim() }
                Add-Check 'Offline simulator serves' $false ("could not reach the local server. $err")
            }
        } catch {
            Add-Check 'Offline simulator serves' $false $_.Exception.Message
        } finally {
            if ($proc) {
                try {
                    $proc.Refresh()
                    if (-not $proc.HasExited) { Stop-Process -Id $proc.Id -Force -ErrorAction SilentlyContinue }
                } catch { }
            }
        }
    } else {
        Add-Check 'Offline simulator serves' $false 'serve-sim.py or venv Python missing'
    }
} else {
    Add-Warning 'Offline simulator' 'skipped by request'
}

# ---------------------------------------------------------------- Lab 1 helpers and ports
$control = Join-Path $Root 'tools\run-control.py'
$wifiJoin = Join-Path $Root 'tools\wifi-join.py'
$comports = Join-Path $Root 'tools\comports.py'

if (Test-Path -LiteralPath $control) {
    $help = Invoke-Native -FilePath $venvPython -Arguments @($control, '--help')
    Add-Check 'Lab 1 control helper' ($help.Code -eq 0) 'argparse help OK'
}
if (Test-Path -LiteralPath $wifiJoin) {
    $help = Invoke-Native -FilePath $venvPython -Arguments @($wifiJoin, '--help')
    Add-Check 'Wi-Fi join helper' ($help.Code -eq 0) 'argparse help OK'
}
if (Test-Path -LiteralPath $comports) {
    $run = Invoke-Native -FilePath $venvPython -Arguments @($comports)
    if ($run.Code -eq 0) {
        try {
            $ports = @($run.Output | ConvertFrom-Json)
            if ($ports.Count -gt 0) {
                Add-Result -Name 'COM ports' -Status PASS -Detail (($ports | ForEach-Object { $_.device }) -join ', ')
            } else {
                Add-Warning 'COM ports' 'none found; connect a robot over USB to test Lab 1'
            }
        } catch {
            Add-Warning 'COM ports' 'could not parse comports.py output'
        }
    } else {
        Add-Warning 'COM ports' ("comports.py exit $($run.Code)")
    }
}

# ---------------------------------------------------------------- shortcuts and launchers
$desktop = Get-DesktopPath
foreach ($name in @('Duckbert Course.lnk', 'PANIC - Remove Duckbert Course.lnk')) {
    $path = Join-Path $desktop $name
    if (Test-Path -LiteralPath $path) {
        Add-Result -Name ("Desktop shortcut: " + $name) -Status PASS
    } elseif ($name -eq 'PANIC - Remove Duckbert Course.lnk') {
        Add-Result -Name ("Desktop shortcut: " + $name) -Status PASS -Detail 'not created (default; use -CreatePanicShortcut for a teacher laptop)'
    } else {
        Add-Warning ("Desktop shortcut: " + $name) 'missing (installer may have used -NoDesktopShortcut)'
    }
}

$rootLaunchers = @('Start Duckbert Course.cmd', 'Start JupyterLab.cmd', 'Start Lab 1 - Real Robot.cmd', 'PANIC - Remove Duckbert Course.cmd')
$missingLaunchers = @($rootLaunchers | Where-Object { -not (Test-Path -LiteralPath (Join-Path $Root $_)) })
Add-Check 'Root launchers' ($missingLaunchers.Count -eq 0) ($(if ($missingLaunchers.Count) { 'missing: ' + ($missingLaunchers -join ', ') } else { "$($rootLaunchers.Count) present" }))

# ---------------------------------------------------------------- no system-wide footprint
$userPath = [Environment]::GetEnvironmentVariable('Path', 'User')
$machinePath = [Environment]::GetEnvironmentVariable('Path', 'Machine')
$allPath = (([string]$userPath) + ';' + ([string]$machinePath))
Add-Check 'PATH has no install entry' ($allPath.IndexOf($Root, [System.StringComparison]::OrdinalIgnoreCase) -lt 0) 'user + machine PATH'

try {
    $userEnv = Get-ItemProperty -Path 'HKCU:\Environment' -ErrorAction Stop
    $envText = ($userEnv.PSObject.Properties | ForEach-Object { [string]$_.Value }) -join "`n"
    Add-Check 'User environment untouched' ($envText.IndexOf($Root, [System.StringComparison]::OrdinalIgnoreCase) -lt 0) 'HKCU:\Environment'
} catch {
    Add-Warning 'User environment untouched' $_.Exception.Message
}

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
Add-Check 'No Add/Remove Programs entry' ($uninstallMatches.Count -eq 0) ($(if ($uninstallMatches.Count) { $uninstallMatches[0].DisplayName } else { 'portable only' }))

try {
    $services = @(Get-CimInstance Win32_Service -ErrorAction Stop | Where-Object {
        $_.PathName -and $_.PathName.IndexOf($Root, [System.StringComparison]::OrdinalIgnoreCase) -ge 0
    })
    Add-Check 'No Windows service' ($services.Count -eq 0) ($(if ($services.Count) { $services[0].Name } else { 'none' }))
} catch {
    Add-Warning 'No Windows service' $_.Exception.Message
}

try {
    $tasks = @(Get-ScheduledTask -ErrorAction Stop | Where-Object {
        $_.Actions | Where-Object {
            $_.Execute -and $_.Execute.IndexOf($Root, [System.StringComparison]::OrdinalIgnoreCase) -ge 0
        }
    })
    Add-Check 'No scheduled task' ($tasks.Count -eq 0) ($(if ($tasks.Count) { $tasks[0].TaskName } else { 'none' }))
} catch {
    Add-Warning 'No scheduled task' 'Get-ScheduledTask unavailable; check manually'
}

try {
    $firewall = @(Get-NetFirewallApplicationFilter -ErrorAction Stop | Where-Object {
        $_.Program -and $_.Program.IndexOf($Root, [System.StringComparison]::OrdinalIgnoreCase) -ge 0
    })
    Add-Check 'No firewall rule' ($firewall.Count -eq 0) ($(if ($firewall.Count) { 'rule present' } else { 'none' }))
} catch {
    Add-Warning 'No firewall rule' 'could not query firewall rules (may need elevation); check manually'
}

# ---------------------------------------------------------------- optional headless notebooks
if ($RunNotebooks) {
    $nbconvert = Join-Path $Root 'venv\Scripts\jupyter-nbconvert.exe'
    $labs = Join-Path $Root 'course\labs'
    $runDir = Join-Path $Root ('logs\notebooks-' + $stamp)
    New-Item -ItemType Directory -Force -Path $runDir | Out-Null

    if (-not (Test-Path -LiteralPath $nbconvert)) {
        Add-Check 'Headless notebooks' $false 'jupyter-nbconvert.exe missing'
    } else {
        $notebooks = @('lab2b_five_dials', 'lab2c_make_him_fall', 'lab2e_model_vs_reality', 'lab3_race')
        foreach ($name in $notebooks) {
            $notebook = Join-Path $labs ($name + '.ipynb')
            if (-not (Test-Path -LiteralPath $notebook)) {
                Add-Check ("Notebook " + $name) $false 'notebook missing'
                continue
            }
            Write-Host ("Running notebook {0} (headless)..." -f $name) -ForegroundColor Cyan
            Push-Location -LiteralPath $labs
            try {
                $run = Invoke-Native -FilePath $nbconvert -Arguments @(
                    '--to', 'notebook',
                    '--execute',
                    '--ExecutePreprocessor.timeout=300',
                    '--output-dir', $runDir,
                    '--output', ($name + '.executed.ipynb'),
                    $notebook
                )
                Add-Check ("Notebook " + $name) ($run.Code -eq 0) ("headless exit $($run.Code); output in logs\notebooks-$stamp")
                # Drawing fails quietly so a lab never breaks; look for the picture itself.
                # (A text search: Windows PowerShell cannot parse JSON this large.)
                $executed = Join-Path $runDir ($name + '.executed.ipynb')
                if ($run.Code -eq 0 -and (Test-Path -LiteralPath $executed) -and
                    -not (Select-String -LiteralPath $executed -SimpleMatch '"image/gif"' -Quiet)) {
                    Add-Warning ("Replay " + $name) 'ran, but no replay was drawn; run Check Environment render test'
                }
            } finally {
                Pop-Location
            }
        }

        Add-Warning 'Labs 2a and 2d' 'manual: viewer/GIF fallback and foot dials are in windows/TESTING.md'

        $reset = Join-Path $Root 'tools\reset-sandbox.ps1'
        if (Test-Path -LiteralPath $reset) {
            $resetRun = Invoke-Native -FilePath 'powershell.exe' -Arguments @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', $reset, '-NoPause', '-Force')
            Add-Check 'Sandbox reset after notebook run' ($resetRun.Code -eq 0) 'pristine restored'
        }
    }
} else {
    Add-Warning 'Headless notebooks' 'not run (use -RunNotebooks for the full check)'
    Add-Warning 'Labs 2a and 2d' 'manual: viewer/GIF fallback and foot dials are in windows/TESTING.md'
}

# ---------------------------------------------------------------- summary
$pass = @($script:Results | Where-Object { $_.Status -eq 'PASS' }).Count
$fail = @($script:Results | Where-Object { $_.Status -eq 'FAIL' }).Count
$warn = @($script:Results | Where-Object { $_.Status -eq 'WARN' }).Count

Write-Host ''
Write-Host ("  RESULT: {0} passed, {1} failed, {2} warning(s)" -f $pass, $fail, $warn) -ForegroundColor ($(if ($fail -eq 0) { 'Green' } else { 'Red' }))
Write-Host ("  Log: {0}" -f $logPath)
Write-Host ''
if ($fail -eq 0) {
    Write-Host '  Installation verification passed.' -ForegroundColor Green
} else {
    Write-Host '  Installation verification found failures. Send the log with the laptop details.' -ForegroundColor Red
}
Write-Host ''

if (-not $NoPause) { Read-Host 'Press Enter to close' }
if ($fail -gt 0) { exit 1 }
exit 0
