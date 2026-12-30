# Shared helpers for the Windows Duckbert course toolkit.
# ASCII only: Windows PowerShell 5.1 reads BOM-less script files as ANSI.

$script:ToolkitRoot = $null
$script:ToolkitLog = $null

function Initialize-Toolkit {
    param([Parameter(Mandatory = $true)][string]$Root)

    $script:ToolkitRoot = [System.IO.Path]::GetFullPath($Root).TrimEnd('\')

    $dirs = @(
        'runtime',
        'runtime\jupyter\config',
        'runtime\jupyter\data',
        'runtime\jupyter\runtime',
        'runtime\ipython',
        'runtime\matplotlib',
        'runtime\pip-cache',
        'runtime\tmp',
        'logs'
    )
    foreach ($relative in $dirs) {
        New-Item -ItemType Directory -Force -Path (Join-Path $script:ToolkitRoot $relative) | Out-Null
    }

    # Keep every cache and config inside the toolkit root. Nothing goes to
    # %APPDATA%, %LOCALAPPDATA% or the user's temp directory.
    $env:JUPYTER_CONFIG_DIR = Join-Path $script:ToolkitRoot 'runtime\jupyter\config'
    $env:JUPYTER_DATA_DIR = Join-Path $script:ToolkitRoot 'runtime\jupyter\data'
    $env:JUPYTER_RUNTIME_DIR = Join-Path $script:ToolkitRoot 'runtime\jupyter\runtime'
    $env:JUPYTERLAB_SETTINGS_DIR = Join-Path $script:ToolkitRoot 'runtime\jupyter\config\lab\settings'
    $env:JUPYTERLAB_WORKSPACES_DIR = Join-Path $script:ToolkitRoot 'runtime\jupyter\config\lab\workspaces'
    $env:IPYTHONDIR = Join-Path $script:ToolkitRoot 'runtime\ipython'
    $env:MPLCONFIGDIR = Join-Path $script:ToolkitRoot 'runtime\matplotlib'
    $env:PIP_CACHE_DIR = Join-Path $script:ToolkitRoot 'runtime\pip-cache'
    $env:TMP = Join-Path $script:ToolkitRoot 'runtime\tmp'
    $env:TEMP = $env:TMP
    $env:PYTHONUTF8 = '1'
    $env:PYTHONIOENCODING = 'utf-8'
    $env:PIP_DISABLE_PIP_VERSION_CHECK = '1'

    New-Item -ItemType Directory -Force -Path $env:JUPYTERLAB_SETTINGS_DIR | Out-Null
    New-Item -ItemType Directory -Force -Path $env:JUPYTERLAB_WORKSPACES_DIR | Out-Null
}

function Initialize-ToolkitLog {
    param([Parameter(Mandatory = $true)][string]$Path)
    $script:ToolkitLog = $Path
    $parent = Split-Path -Parent $Path
    if ($parent) {
        New-Item -ItemType Directory -Force -Path $parent | Out-Null
    }
    Set-Content -LiteralPath $Path -Value ("Duckbert course log - " + (Get-Date).ToString('o')) -Encoding UTF8
}

function Write-ToolkitLog {
    param(
        # [AllowEmptyString] matters: pip and python print blank lines, and a
        # Mandatory [string] parameter rejects "" with "Cannot bind argument to
        # parameter 'Message' because it is an empty string."
        [Parameter(Mandatory = $true)][AllowEmptyString()][string]$Message,
        [ValidateSet('INFO', 'WARN', 'ERROR', 'STEP')][string]$Level = 'INFO',
        # Optional console colour, so callers that already know the severity
        # (PASS green / FAIL red) do not have to Write-Host the same line twice.
        [string]$Colour = ''
    )

    $line = '[' + (Get-Date).ToString('HH:mm:ss') + '] [' + $Level + '] ' + $Message
    $colour = 'Gray'
    if ($Level -eq 'WARN') { $colour = 'Yellow' }
    if ($Level -eq 'ERROR') { $colour = 'Red' }
    if ($Level -eq 'STEP') { $colour = 'Cyan' }
    if ($Colour) { $colour = $Colour }
    Write-Host $line -ForegroundColor $colour

    if ($script:ToolkitLog) {
        try {
            Add-Content -LiteralPath $script:ToolkitLog -Value $line -Encoding UTF8
        } catch {
            # Logging must never take the installer down.
        }
    }
}

function Write-Step {
    param([Parameter(Mandatory = $true)][string]$Message)
    Write-ToolkitLog -Message $Message -Level STEP
}

# Windows PowerShell 5.1 wraps a native command's stderr lines in ErrorRecord
# objects when they are redirected with 2>&1, and these scripts run with
# $ErrorActionPreference = 'Stop', so the first stderr line becomes a
# terminating error. pip, matplotlib and python --version legitimately write
# progress and warnings to stderr, so capture such commands with the preference
# relaxed and let the caller decide from the exit code.
function Invoke-Captured {
    param(
        [Parameter(Mandatory = $true)][string]$FilePath,
        [string[]]$Arguments = @()
    )

    $previous = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try {
        $output = & $FilePath @Arguments 2>&1
        $code = $LASTEXITCODE
    } finally {
        $ErrorActionPreference = $previous
    }

    return [pscustomobject]@{
        Code   = $code
        Output = @($output)
    }
}

function Get-ToolkitRoot {
    return $script:ToolkitRoot
}

function Get-ToolkitState {
    param([string]$Root = $script:ToolkitRoot)
    $statePath = Join-Path $Root 'state.json'
    if (-not (Test-Path -LiteralPath $statePath)) {
        return $null
    }
    try {
        return (Get-Content -LiteralPath $statePath -Raw | ConvertFrom-Json)
    } catch {
        return $null
    }
}

function Save-ToolkitState {
    param([Parameter(Mandatory = $true)]$State)
    $statePath = Join-Path $script:ToolkitRoot 'state.json'
    $json = $State | ConvertTo-Json -Depth 8
    Set-Content -LiteralPath $statePath -Value $json -Encoding UTF8
}

function Test-ToolkitMarker {
    param([Parameter(Mandatory = $true)][string]$Root)
    $statePath = Join-Path $Root 'state.json'
    if (-not (Test-Path -LiteralPath $statePath)) {
        return $false
    }
    try {
        $state = Get-Content -LiteralPath $statePath -Raw | ConvertFrom-Json
        return [bool]($state.toolkitId -and $state.root)
    } catch {
        return $false
    }
}

function Get-DesktopPath {
    return [Environment]::GetFolderPath('Desktop')
}

function Get-PythonExe {
    if (-not $script:ToolkitRoot) { throw 'Toolkit root is not initialised.' }
    return (Join-Path $script:ToolkitRoot 'tools\python\python.exe')
}

function Get-VenvPython {
    if (-not $script:ToolkitRoot) { throw 'Toolkit root is not initialised.' }
    return (Join-Path $script:ToolkitRoot 'venv\Scripts\python.exe')
}

function Find-FreeTcpPort {
    param([int]$Start = 8080, [int]$End = 8090)

    for ($port = $Start; $port -le $End; $port++) {
        $listener = $null
        try {
            $listener = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Loopback, $port)
            $listener.Start()
            $listener.Stop()
            return $port
        } catch {
            if ($listener) {
                try { $listener.Stop() } catch { }
            }
        }
    }
    return $Start
}

function Copy-Tree {
    param(
        [Parameter(Mandatory = $true)][string]$Source,
        [Parameter(Mandatory = $true)][string]$Destination
    )

    New-Item -ItemType Directory -Force -Path $Destination | Out-Null
    & robocopy.exe $Source $Destination /E /COPY:DAT /R:2 /W:2 /NFL /NDL /NJH /NJS /NP | Out-Null
    $code = $LASTEXITCODE
    $global:LASTEXITCODE = 0
    if ($code -ge 8) {
        throw "robocopy failed with exit code $code while copying $Source to $Destination"
    }
}

function Get-ToolkitComPorts {
    param([string]$Root = $script:ToolkitRoot)

    $python = Join-Path $Root 'venv\Scripts\python.exe'
    $script = Join-Path $Root 'tools\comports.py'
    if (-not (Test-Path -LiteralPath $python) -or -not (Test-Path -LiteralPath $script)) {
        return @()
    }

    try {
        # 2>$null keeps stderr out of the JSON parse; EAP is relaxed around the
        # native call because Windows PowerShell 5.1 turns redirected stderr
        # into ErrorRecords, and this script runs with 'Stop'.
        $previous = $ErrorActionPreference
        $ErrorActionPreference = 'Continue'
        try {
            $raw = & $python $script 2>$null
        } finally {
            $ErrorActionPreference = $previous
        }
        if ($LASTEXITCODE -ne 0 -or -not $raw) { return @() }
        $parsed = @(($raw -join "`n") | ConvertFrom-Json)
        foreach ($port in $parsed) {
            if ($port -and $port.PSObject.Properties['error']) { return @() }
        }
        return @($parsed)
    } catch {
        return @()
    }
}

function Stop-ToolkitProcesses {
    param([Parameter(Mandatory = $true)][string]$Root)

    $root = [System.IO.Path]::GetFullPath($Root).TrimEnd('\')
    $killed = @()

    try {
        $processes = Get-CimInstance Win32_Process -ErrorAction Stop
    } catch {
        $processes = @()
    }

    # Only toolkit processes are stopped. Browsers and editors that merely
    # mention the root in their command line (Edge/Chrome/Notepad with a course
    # file open) must keep running.
    $toolkitNames = @('python.exe', 'pythonw.exe', 'jupyter.exe', 'jupyter-lab.exe', 'cmd.exe', 'powershell.exe')

    foreach ($process in $processes) {
        if (-not $process.ProcessId -or $process.ProcessId -eq $PID) { continue }

        $ownedByPath = $false
        if ($process.ExecutablePath -and $process.ExecutablePath.StartsWith($root, [System.StringComparison]::OrdinalIgnoreCase)) {
            $ownedByPath = $true
        }
        $ownedByCommand = $false
        if ($toolkitNames -contains $process.Name -and $process.CommandLine -and
            $process.CommandLine.IndexOf($root, [System.StringComparison]::OrdinalIgnoreCase) -ge 0) {
            $ownedByCommand = $true
        }

        if ($ownedByPath -or $ownedByCommand) {
            try {
                Stop-Process -Id $process.ProcessId -Force -ErrorAction Stop
                $killed += [pscustomobject]@{ Name = $process.Name; Id = $process.ProcessId }
            } catch {
                # It may already be gone, or need a moment. The cleanup retry handles locks.
            }
        }
    }

    if ($killed.Count -gt 0) {
        Write-Host ("Stopped {0} toolkit process(es)." -f $killed.Count)
        Start-Sleep -Seconds 1
    }
}

function Remove-ToolkitShortcuts {
    param(
        [Parameter(Mandatory = $true)][string]$Root,
        $State = $null
    )

    $candidates = New-Object System.Collections.Generic.List[string]
    $desktop = Get-DesktopPath
    foreach ($name in @('Duckbert Course.lnk', 'PANIC - Remove Duckbert Course.lnk')) {
        $candidates.Add((Join-Path $desktop $name))
    }
    if ($State -and $State.shortcuts) {
        foreach ($shortcut in @($State.shortcuts)) {
            if ($shortcut) { $candidates.Add([string]$shortcut) }
        }
    }

    $wsh = $null
    try { $wsh = New-Object -ComObject WScript.Shell } catch { $wsh = $null }

    foreach ($path in ($candidates | Select-Object -Unique)) {
        if (-not (Test-Path -LiteralPath $path)) { continue }

        $remove = $false
        if ($wsh) {
            try {
                $shortcut = $wsh.CreateShortcut($path)
                if ($shortcut.TargetPath -and $shortcut.TargetPath.StartsWith($Root, [System.StringComparison]::OrdinalIgnoreCase)) {
                    $remove = $true
                }
                if ($shortcut.Arguments -and $shortcut.Arguments.IndexOf($Root, [System.StringComparison]::OrdinalIgnoreCase) -ge 0) {
                    $remove = $true
                }
            } catch {
                $remove = $false
            }
        }

        if ($remove) {
            try {
                Remove-Item -LiteralPath $path -Force -ErrorAction Stop
                Write-Host ("Removed shortcut: {0}" -f $path)
            } catch {
                Write-Host ("Could not remove shortcut: {0}" -f $path) -ForegroundColor Yellow
            }
        }
    }
}

function Start-ToolkitWindow {
    param([Parameter(Mandatory = $true)][string]$ScriptPath)

    $arguments = @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', ('"' + $ScriptPath + '"'))
    Start-Process -FilePath 'powershell.exe' -ArgumentList $arguments -WorkingDirectory $script:ToolkitRoot | Out-Null
}
