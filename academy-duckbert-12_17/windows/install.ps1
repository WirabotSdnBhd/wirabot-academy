#requires -Version 5.1
<#
    Offline installer for the Duckbert robotics course on Windows 11 x64.

    Everything is installed under one root folder. Nothing is written to the
    system Python, PATH, registry, services, drivers or firewall. Remove the
    root with "Remove Duckbert Course.cmd" (or the PANIC button) to restore the
    laptop.

    Run from the USB stick:
        2 - Install Duckbert Course.cmd

    Or by hand:
        powershell -NoProfile -ExecutionPolicy Bypass -File install.ps1 -BundlePath D:\payload
#>
[CmdletBinding()]
param(
    [string]$BundlePath = "",
    [string]$Root = "",
    [switch]$Repair,
    [switch]$SkipSmokeTest,
    [switch]$NoDesktopShortcut,
    [switch]$CreatePanicShortcut
)

$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\common.ps1"

$script:Root = $null
$script:Bundle = $null

function Resolve-BundlePath {
    param([string]$Path)

    if ($Path) {
        if (-not (Test-Path -LiteralPath $Path)) {
            throw "Bundle path not found: $Path"
        }
        return (Resolve-Path -LiteralPath $Path).Path
    }

    $candidates = @(
        (Join-Path $PSScriptRoot '..\..'),
        (Join-Path $PSScriptRoot '..\dist\DuckbertCourse-USB\payload'),
        (Join-Path (Get-Location) 'windows\dist\DuckbertCourse-USB\payload')
    )

    foreach ($candidate in $candidates) {
        if (Test-Path -LiteralPath (Join-Path $candidate 'manifest.json')) {
            return (Resolve-Path -LiteralPath $candidate).Path
        }
    }

    throw 'Offline payload not found. Run "2 - Install Duckbert Course.cmd" from the USB stick, or pass -BundlePath.'
}

function Test-Payload {
    param([Parameter(Mandatory = $true)][string]$Payload)

    $sumsPath = Join-Path $Payload 'SHA256SUMS'
    $lines = @(Get-Content -LiteralPath $sumsPath | Where-Object { $_.Trim() -ne '' -and -not $_.Trim().StartsWith('#') })
    if ($lines.Count -eq 0) {
        throw "No checksums in $sumsPath"
    }

    Write-Step ("Verifying {0} payload file(s)..." -f $lines.Count)
    $index = 0
    foreach ($line in $lines) {
        if ($line -notmatch '^([0-9a-fA-F]{64})\s+(.+)$') {
            throw "Bad SHA256SUMS line: $line"
        }
        $expected = $Matches[1].ToLowerInvariant()
        $relative = $Matches[2].Trim()
        $file = Join-Path $Payload ($relative -replace '/', '\')
        if (-not (Test-Path -LiteralPath $file -PathType Leaf)) {
            throw "Payload file missing: $relative"
        }
        $actual = (Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash.ToLowerInvariant()
        if ($actual -ne $expected) {
            throw "Checksum mismatch: $relative"
        }
        $index++
        if (($index % 20) -eq 0 -or $index -eq $lines.Count) {
            Write-Progress -Activity 'Verifying offline payload' -Status ("{0} / {1}" -f $index, $lines.Count) -PercentComplete (($index * 100) / $lines.Count)
        }
    }
    Write-Progress -Activity 'Verifying offline payload' -Completed
    Write-ToolkitLog "Payload verified ($($lines.Count) files)."
}

function Assert-Preflight {
    param([Parameter(Mandatory = $true)][string]$TargetRoot)

    # GetVersionEx (and therefore Environment.OSVersion) can lie unless the
    # process is manifested for the current Windows version. WMI reports the
    # real build.
    $osBuild = 0
    try {
        $osInfo = Get-CimInstance Win32_OperatingSystem -ErrorAction Stop
        $osBuild = [int]$osInfo.BuildNumber
    } catch {
        $osBuild = [Environment]::OSVersion.Version.Build
    }
    if ($osBuild -lt 22000) {
        throw "Windows 11 or newer is required (found Windows build $osBuild)."
    }

    # Windows 11 Home often ships in S mode, which blocks .exe files outside
    # the Store. Check before we copy or extract anything.
    try {
        $sMode = (Get-ItemProperty -Path 'HKLM:\SYSTEM\CurrentControlSet\Control\CI\Policy' -Name 'SkuPolicyRequired' -ErrorAction Stop).SkuPolicyRequired
        if ($sMode -eq 1) {
            throw 'Windows is in S mode. Switch out of S mode (Settings > System > Activation) before installing.'
        }
    } catch {
        if ($_.Exception.Message -like 'Windows is in S mode*') { throw }
    }

    if (-not [Environment]::Is64BitOperatingSystem) {
        throw 'A 64-bit Windows installation is required.'
    }
    if ($env:PROCESSOR_ARCHITECTURE -ne 'AMD64') {
        throw "This bundle is built for x64 Windows (found $env:PROCESSOR_ARCHITECTURE)."
    }
    if ($PSVersionTable.PSVersion.Major -lt 5) {
        throw 'Windows PowerShell 5.1 or newer is required.'
    }
    if (-not (Get-Command tar.exe -ErrorAction SilentlyContinue)) {
        throw 'tar.exe is required. It is included with Windows 11; repair the Windows installation if it is missing.'
    }
    if (-not (Get-Command robocopy.exe -ErrorAction SilentlyContinue)) {
        throw 'robocopy.exe is required (it is included with Windows).'
    }

    $qualifier = Split-Path -Qualifier $TargetRoot
    try {
        $disk = Get-CimInstance Win32_LogicalDisk -Filter ("DeviceID='" + $qualifier + "'") -ErrorAction Stop
        if ($disk) {
            $freeGb = [math]::Round(($disk.FreeSpace / 1GB), 1)
            Write-ToolkitLog "Free space on $qualifier $freeGb GB."
            if ($freeGb -lt 2.0) {
                throw "At least 2 GB free is required on $qualifier (found $freeGb GB)."
            }
        }
    } catch {
        if ($_.Exception.Message -like 'At least 2 GB*') { throw }
        Write-ToolkitLog "Could not read free space: $($_.Exception.Message)" -Level WARN
    }

    try {
        $adapters = @(Get-CimInstance Win32_VideoController -ErrorAction Stop | Select-Object -ExpandProperty Name)
        if ($adapters -match 'Microsoft Basic Display') {
            Write-ToolkitLog 'The video adapter is using the Microsoft Basic Display Driver. Install the laptop vendor GPU driver before class; MuJoCo viewer/offscreen GIF rendering may fail without it.' -Level WARN
        }
    } catch {
        # A missing WMI video adapter is not fatal.
    }
}

function Get-SmokeResult {
    param(
        [Parameter(Mandatory = $true)][string]$Python,
        [Parameter(Mandatory = $true)][string]$SmokeScript
    )

    Write-Step 'Running the MuJoCo baseline smoke test...'
    $run = Invoke-Captured -FilePath $Python -Arguments @($SmokeScript)
    $code = $run.Code
    $output = $run.Output
    foreach ($line in @($output)) {
        $text = [string]$line
        if ($text.Trim()) { Write-ToolkitLog $text }
    }
    if ($code -ne 0) {
        throw "Smoke test failed with exit code $code. See the log above."
    }

    $resultLine = @($output | Where-Object { ([string]$_).StartsWith('RESULT:') } | Select-Object -Last 1)
    if ($resultLine.Count -eq 0) {
        throw 'Smoke test produced no RESULT line.'
    }
    $json = ([string]$resultLine[0]).Substring('RESULT:'.Length)
    $result = $json | ConvertFrom-Json
    if (-not $result.survived -or [double]$result.distance -lt 0.8) {
        throw ("Baseline failed: fell={0}, distance={1} m. Expected SURVIVED at about 0.95 m." -f $result.fell, $result.distance)
    }
    Write-ToolkitLog ("Baseline OK: SURVIVED 12 s, walked {0} m." -f $result.distance)
    return $result
}

try {
    if (-not $Root) {
        $Root = Join-Path $env:SystemDrive 'DuckbertCourse'
    }
    if ($Root -match '^[A-Za-z]:\\?$' -or $Root -match '^[A-Za-z]:$') {
        throw 'The root must not be a drive root.'
    }
    $Root = [System.IO.Path]::GetFullPath($Root).TrimEnd('\')
    $script:Root = $Root

    $BundlePath = Resolve-BundlePath -Path $BundlePath
    $script:Bundle = $BundlePath

    $manifestPath = Join-Path $BundlePath 'manifest.json'
    $manifest = Get-Content -LiteralPath $manifestPath -Raw | ConvertFrom-Json

    $rootExists = Test-Path -LiteralPath $Root
    if ($rootExists) {
        if (-not (Test-ToolkitMarker -Root $Root)) {
            $sanity = Test-Path -LiteralPath (Join-Path $Root 'course\labs\duckbert_common.py')
            if (-not ($Repair -and $sanity)) {
                throw "The target folder already exists but does not look like a Duckbert course install: $Root"
            }
            Write-Host 'The installer marker is missing; repairing a folder that looks like a course install.' -ForegroundColor Yellow
        }
        if (-not $Repair) {
            throw "Duckbert Course is already installed at $Root. Run Remove Duckbert Course.cmd, or re-run with -Repair."
        }
    }

    if (-not $rootExists) {
        New-Item -ItemType Directory -Force -Path $Root | Out-Null
    }

    Initialize-Toolkit -Root $Root

    # A repair replaces the venv and course files, so stop JupyterLab/Python
    # first; otherwise locked files make the repair fail halfway through.
    if ($Repair) {
        Write-Step 'Stopping running Duckbert toolkit processes before repair...'
        Stop-ToolkitProcesses -Root $Root
    }

    # Write the marker before anything else so a partial or failed install can
    # always be removed by the uninstaller, even if the payload turns out bad.
    $state = $null
    if ($Repair) {
        $state = Get-ToolkitState -Root $Root
        if ($state -and $state.root) {
            $stateRoot = [System.IO.Path]::GetFullPath([string]$state.root).TrimEnd('\')
            if ($stateRoot -ne $Root) {
                throw "The installer marker belongs to $stateRoot, not $Root."
            }
        }
    }
    if (-not $state) {
        $state = [pscustomobject][ordered]@{
            schema       = 1
            toolkitId    = [guid]::NewGuid().ToString()
            root         = $Root
            installedAt  = (Get-Date).ToString('o')
            updatedAt    = (Get-Date).ToString('o')
            status       = 'installing'
            bundle       = $manifest
            shortcuts    = @()
            versions     = @{}
            smoke        = $null
        }
    } else {
        $state.status = 'repairing'
        $state.updatedAt = (Get-Date).ToString('o')
        $state.bundle = $manifest
    }
    Save-ToolkitState -State $state

    $logName = 'install-' + (Get-Date).ToString('yyyyMMdd-HHmmss') + '.log'
    Initialize-ToolkitLog -Path (Join-Path $Root ('logs\' + $logName))

    Write-ToolkitLog 'Duckbert course Windows installer' -Level STEP
    Write-ToolkitLog "Root:   $Root"
    Write-ToolkitLog "Bundle: $BundlePath"
    if ($manifest.bundleVersion) { Write-ToolkitLog "Bundle version: $($manifest.bundleVersion)" }
    if ($manifest.course -and $manifest.course.commit) { Write-ToolkitLog "Course commit: $($manifest.course.commit)" }
    if ($manifest.duckbert -and $manifest.duckbert.commit) { Write-ToolkitLog "Duckbert commit: $($manifest.duckbert.commit)" }

    if ($env:USERNAME -and ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
        Write-ToolkitLog 'Running elevated. This installer does not need admin rights; no system-wide changes will be made.' -Level WARN
    }

    Assert-Preflight -TargetRoot $Root

    $required = @('manifest.json', 'SHA256SUMS', 'wheels', 'python', 'duckbert', 'course')
    foreach ($item in $required) {
        if (-not (Test-Path -LiteralPath (Join-Path $BundlePath $item))) {
            throw "Offline payload is incomplete: missing $item"
        }
    }
    Test-Payload -Payload $BundlePath

    # ---------------------------------------------------------------- course
    Write-Step 'Copying the course files...'
    $sourceCourse = Join-Path $BundlePath 'course'
    $destCourse = Join-Path $Root 'course'
    Copy-Tree -Source $sourceCourse -Destination $destCourse
    if (-not (Test-Path -LiteralPath (Join-Path $destCourse 'labs\duckbert_common.py'))) {
        throw 'Course copy is incomplete: labs\duckbert_common.py is missing.'
    }

    # ---------------------------------------------------------------- tools
    Write-Step 'Installing the Windows launchers...'
    $toolsDir = Join-Path $Root 'tools'
    New-Item -ItemType Directory -Force -Path $toolsDir | Out-Null

    $toolFiles = @(
        'common.ps1',
        'uninstall.ps1',
        'menu.ps1',
        'start-jupyter.ps1',
        'start-lab1.ps1',
        'start-sim.ps1',
        'join-wifi.ps1',
        'reset-sandbox.ps1',
        'check-environment.ps1',
        'open-slides.ps1',
        'verify-install.ps1',
        'verify-clean.ps1',
        'requirements-windows.txt',
        'requirements-lock.txt'
    )
    foreach ($name in $toolFiles) {
        $source = Join-Path $destCourse ('windows\' + $name)
        if (-not (Test-Path -LiteralPath $source)) {
            throw "Course file missing: windows\$name"
        }
        Copy-Item -LiteralPath $source -Destination (Join-Path $toolsDir $name) -Force
    }

    $sourcePy = Join-Path $destCourse 'windows\py'
    if (-not (Test-Path -LiteralPath $sourcePy)) {
        throw 'Course file missing: windows\py'
    }
    Get-ChildItem -LiteralPath $sourcePy -Filter '*.py' -File | ForEach-Object {
        Copy-Item -LiteralPath $_.FullName -Destination (Join-Path $toolsDir $_.Name) -Force
    }

    $sourceLaunchers = Join-Path $destCourse 'windows\launchers'
    if (-not (Test-Path -LiteralPath $sourceLaunchers)) {
        throw 'Course file missing: windows\launchers'
    }
    Get-ChildItem -LiteralPath $sourceLaunchers -Filter '*.cmd' -File | ForEach-Object {
        Copy-Item -LiteralPath $_.FullName -Destination (Join-Path $Root $_.Name) -Force
    }

    if (Test-Path -LiteralPath (Join-Path $destCourse 'windows\README.md')) {
        Copy-Item -LiteralPath (Join-Path $destCourse 'windows\README.md') -Destination (Join-Path $Root 'WINDOWS-README.md') -Force
    }
    if (Test-Path -LiteralPath (Join-Path $destCourse 'windows\TESTING.md')) {
        Copy-Item -LiteralPath (Join-Path $destCourse 'windows\TESTING.md') -Destination (Join-Path $Root 'TESTING.md') -Force
    }

    # ---------------------------------------------------------------- Python
    Write-Step 'Extracting portable Python 3.12...'
    $pythonExe = Join-Path $Root 'tools\python\python.exe'
    if (-not (Test-Path -LiteralPath $pythonExe)) {
        $archives = @(Get-ChildItem -LiteralPath (Join-Path $BundlePath 'python') -Filter '*.tar.gz' -File)
        if ($archives.Count -ne 1) {
            throw "Expected one Python archive in the payload, found $($archives.Count)."
        }
        $pythonDir = Join-Path $Root 'tools\python'
        if (Test-Path -LiteralPath $pythonDir) {
            Remove-Item -LiteralPath $pythonDir -Recurse -Force
        }
        & tar.exe -xzf $archives[0].FullName -C (Join-Path $Root 'tools')
        if ($LASTEXITCODE -ne 0) {
            throw "Could not extract Python (tar exit $LASTEXITCODE)."
        }
    }
    if (-not (Test-Path -LiteralPath $pythonExe)) {
        throw 'Portable Python extraction failed: python.exe is missing.'
    }
    $pyVersion = Invoke-Captured -FilePath $pythonExe -Arguments @('--version')
    foreach ($line in @($pyVersion.Output)) { $text = [string]$line; if ($text.Trim()) { Write-ToolkitLog $text } }

    # ---------------------------------------------------------------- Duckbert
    Write-Step 'Extracting the Duckbert snapshot...'
    $duckbertDir = Join-Path $Root 'duckbert'
    $duckbertFiles = @('dist\assets\robot.xml', 'dist\index.html', 'control\duckbert_web.py', 'control\drive.html', 'control\calibrate.html')
    $duckbertComplete = $true
    foreach ($file in $duckbertFiles) {
        if (-not (Test-Path -LiteralPath (Join-Path $duckbertDir $file))) {
            $duckbertComplete = $false
        }
    }
    if (-not $duckbertComplete) {
        $zips = @(Get-ChildItem -LiteralPath (Join-Path $BundlePath 'duckbert') -Filter '*.zip' -File)
        if ($zips.Count -ne 1) {
            throw "Expected one Duckbert archive in the payload, found $($zips.Count)."
        }
        $tempDir = Join-Path $Root 'tools\_duckbert_tmp'
        if (Test-Path -LiteralPath $tempDir) {
            Remove-Item -LiteralPath $tempDir -Recurse -Force
        }
        Expand-Archive -LiteralPath $zips[0].FullName -DestinationPath $tempDir -Force
        $children = @(Get-ChildItem -LiteralPath $tempDir -Directory)
        if ($children.Count -ne 1) {
            throw "Could not find the Duckbert folder inside the archive."
        }
        New-Item -ItemType Directory -Force -Path $duckbertDir | Out-Null
        Copy-Tree -Source $children[0].FullName -Destination $duckbertDir
        Remove-Item -LiteralPath $tempDir -Recurse -Force
    }
    New-Item -ItemType Directory -Force -Path (Join-Path $duckbertDir 'control\logs') | Out-Null

    foreach ($file in $duckbertFiles) {
        if (-not (Test-Path -LiteralPath (Join-Path $duckbertDir $file))) {
            throw "Duckbert snapshot is incomplete: missing $file"
        }
    }

    # ---------------------------------------------------------------- venv
    Write-Step 'Creating the Python virtual environment...'
    $venvDir = Join-Path $Root 'venv'
    if (Test-Path -LiteralPath $venvDir) {
        Remove-Item -LiteralPath $venvDir -Recurse -Force
    }
    & $pythonExe -m venv $venvDir
    if ($LASTEXITCODE -ne 0) {
        throw "Could not create the virtual environment (exit $LASTEXITCODE)."
    }
    $venvPython = Join-Path $venvDir 'Scripts\python.exe'
    if (-not (Test-Path -LiteralPath $venvPython)) {
        throw 'Virtual environment creation failed: Scripts\python.exe is missing.'
    }

    # ---------------------------------------------------------------- wheels
    Write-Step 'Installing MuJoCo, JupyterLab and the Windows helpers (offline)...'
    $wheelsDir = Join-Path $BundlePath 'wheels'
    $requirements = Join-Path $toolsDir 'requirements-lock.txt'
    if (-not (Test-Path -LiteralPath $requirements)) {
        $requirements = Join-Path $toolsDir 'requirements-windows.txt'
    }
    $pipArgs = @(
        '-m', 'pip', 'install',
        '--no-index',
        '--find-links', $wheelsDir,
        '--only-binary=:all:',
        '--disable-pip-version-check',
        '--no-warn-script-location',
        '-r', $requirements
    )
    $pipRun = Invoke-Captured -FilePath $venvPython -Arguments $pipArgs
    $pipExit = $pipRun.Code
    $pipOutput = $pipRun.Output
    foreach ($line in @($pipOutput)) {
        $text = [string]$line
        if ($text.Trim()) { Write-ToolkitLog $text }
    }
    if ($pipExit -ne 0) {
        throw "pip install failed with exit code $pipExit."
    }

    # msvc-runtime normally installs these into venv\Scripts, but make sure the
    # DLLs are beside the venv python.exe, which is where the Windows loader
    # looks for MuJoCo's MSVCP140 dependencies.
    Write-Step 'Placing the VC++ runtime DLLs beside the venv Python...'
    $runtimeNames = @('msvcp140.dll', 'msvcp140_1.dll', 'msvcp140_2.dll', 'msvcp140_atomic_wait.dll', 'msvcp140_codecvt_ids.dll', 'vcruntime140.dll', 'vcruntime140_1.dll', 'vcruntime140_threads.dll', 'concrt140.dll')
    $scriptsDir = Join-Path $venvDir 'Scripts'
    $runtimeSearch = @($scriptsDir, $venvDir, (Join-Path $venvDir 'Lib\site-packages'))
    foreach ($name in $runtimeNames) {
        $found = Get-ChildItem -Path $runtimeSearch -Filter $name -File -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($found) {
            $target = Join-Path $scriptsDir $name
            if ($found.FullName -ne $target) {
                Copy-Item -LiteralPath $found.FullName -Destination $target -Force
            }
        }
    }

    $jupyterExe = Join-Path $venvDir 'Scripts\jupyter-lab.exe'
    if (-not (Test-Path -LiteralPath $jupyterExe)) {
        throw 'jupyter-lab.exe was not installed.'
    }

    # ---------------------------------------------------------------- shortcuts
    Write-Step 'Creating launchers and shortcuts...'
    $shortcuts = @()
    if (-not $NoDesktopShortcut) {
        try {
            $desktop = Get-DesktopPath
            if ($desktop -and (Test-Path -LiteralPath $desktop)) {
                $wsh = New-Object -ComObject WScript.Shell
                $courseShortcut = Join-Path $desktop 'Duckbert Course.lnk'
                $link = $wsh.CreateShortcut($courseShortcut)
                $link.TargetPath = Join-Path $Root 'Start Duckbert Course.cmd'
                $link.WorkingDirectory = $Root
                $link.IconLocation = "$env:SystemRoot\System32\shell32.dll,13"
                $link.Description = 'Duckbert robotics course control panel'
                $link.Save()
                $shortcuts += $courseShortcut

                # Keep the panic button off a student desktop by default; the
                # teacher can opt in with -CreatePanicShortcut. The .cmd itself
                # is still installed under the root for emergency use.
                if ($CreatePanicShortcut) {
                    $panicShortcut = Join-Path $desktop 'PANIC - Remove Duckbert Course.lnk'
                    $panic = $wsh.CreateShortcut($panicShortcut)
                    $panic.TargetPath = Join-Path $Root 'PANIC - Remove Duckbert Course.cmd'
                    $panic.WorkingDirectory = $Root
                    $panic.IconLocation = "$env:SystemRoot\System32\shell32.dll,78"
                    $panic.Description = 'Remove the Duckbert course and all of its files'
                    $panic.Save()
                    $shortcuts += $panicShortcut
                }

                Write-ToolkitLog "Desktop shortcuts created."
            }
        } catch {
            Write-ToolkitLog "Could not create desktop shortcuts: $($_.Exception.Message)" -Level WARN
        }
    }
    $state | Add-Member -NotePropertyName shortcuts -NotePropertyValue $shortcuts -Force

    $readme = @(
        'Duckbert robotics course - Windows kit',
        '',
        'Start everything from:  Start Duckbert Course.cmd',
        'Verify installation:    Verify Install.cmd  (see TESTING.md)',
        '',
        'Emergency removal:      PANIC - Remove Duckbert Course.cmd',
        'Normal removal:         Remove Duckbert Course.cmd',
        '',
        'All course files, Python, the venv and the Duckbert snapshot live under:',
        "  $Root",
        '',
        'Nothing was installed system-wide: no PATH, registry, service, driver or firewall changes.',
        'The installer and uninstaller log their work under logs\.',
        '',
        'Full guide: WINDOWS-README.md'
    )
    Set-Content -LiteralPath (Join-Path $Root 'README.txt') -Value $readme -Encoding ASCII

    # ---------------------------------------------------------------- smoke
    $smoke = $null
    if (-not $SkipSmokeTest) {
        $smoke = Get-SmokeResult -Python $venvPython -SmokeScript (Join-Path $toolsDir 'smoke.py')
        $jupyterRun = Invoke-Captured -FilePath $jupyterExe -Arguments @('--version')
        $jupyterVersion = (($jupyterRun.Output | Out-String).Trim())
        Write-ToolkitLog ("JupyterLab: {0}" -f $jupyterVersion)
        $state | Add-Member -NotePropertyName smoke -NotePropertyValue $smoke -Force
    } else {
        Write-ToolkitLog 'Smoke test skipped by request.' -Level WARN
    }

    $state.status = 'installed'
    $state.updatedAt = (Get-Date).ToString('o')
    $state.versions = [pscustomobject][ordered]@{
        python = '3.12.16'
        mujoco = $smoke.mujoco
        bundle = $manifest.bundleVersion
    }
    Save-ToolkitState -State $state

    Write-Host ''
    Write-Host 'Duckbert course installed.' -ForegroundColor Green
    Write-Host ("  Start:  {0}" -f (Join-Path $Root 'Start Duckbert Course.cmd'))
    Write-Host ("  Remove: {0}" -f (Join-Path $Root 'Remove Duckbert Course.cmd'))
    Write-Host ("  PANIC:  {0}" -f (Join-Path $Root 'PANIC - Remove Duckbert Course.cmd'))
    if ($smoke) {
        Write-Host ("  Baseline: SURVIVED 12 s, walked {0} m" -f $smoke.distance) -ForegroundColor Green
    }
    Write-Host ''
    Write-Host 'The laptop was not modified outside the install folder and its shortcuts.' -ForegroundColor Gray
    exit 0
}
catch {
    $message = $_.Exception.Message
    if ($script:ToolkitLog) {
        Write-ToolkitLog ("INSTALL FAILED: " + $message) -Level ERROR
        Write-ToolkitLog ($_.ScriptStackTrace) -Level ERROR
    }
    Write-Host ''
    Write-Host ("INSTALL FAILED: " + $message) -ForegroundColor Red
    if ($script:Root) {
        Write-Host ("Install folder: " + $script:Root) -ForegroundColor Yellow
        Write-Host 'Run "Remove Duckbert Course.cmd" there (or the USB Remove button) before retrying.' -ForegroundColor Yellow
    }
    exit 1
}
