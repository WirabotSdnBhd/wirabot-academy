#requires -Version 5.1
# Open one of the three HTML slide decks in the default browser.

$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\common.ps1"

$Root = Split-Path -Parent $PSScriptRoot
Initialize-Toolkit -Root $Root

$slides = Join-Path $Root 'course\slides'
$decks = @(
    @{ Number = '1'; Name = 'Meet the Machines'; File = '1_meet_the_machines.html' },
    @{ Number = '2'; Name = 'Break the Robot'; File = '2_break_the_robot.html' },
    @{ Number = '3'; Name = 'Robots That Learn'; File = '3_robots_that_learn.html' }
)

Write-Host ''
Write-Host '  DUCKBERT SLIDES' -ForegroundColor Cyan
foreach ($deck in $decks) {
    Write-Host ("  {0}  {1}" -f $deck.Number, $deck.Name)
}
Write-Host '  A  all three'
Write-Host ''
$choice = [string](Read-Host 'Choose a deck')
$choice = $choice.Trim().ToUpperInvariant()

$wanted = @()
if ($choice -eq 'A') {
    $wanted = $decks
} else {
    foreach ($deck in $decks) {
        if ($deck.Number -eq $choice) { $wanted = @($deck) }
    }
}
if ($wanted.Count -eq 0) {
    Write-Host 'Cancelled.'
    return
}

$edge = $null
$programFilesX86 = ${env:ProgramFiles(x86)}
if ($programFilesX86) {
    $candidate = Join-Path $programFilesX86 'Microsoft\Edge\Application\msedge.exe'
    if (Test-Path -LiteralPath $candidate) { $edge = $candidate }
}
if (-not $edge -and $env:ProgramFiles) {
    $candidate = Join-Path $env:ProgramFiles 'Microsoft\Edge\Application\msedge.exe'
    if (Test-Path -LiteralPath $candidate) { $edge = $candidate }
}
foreach ($deck in $wanted) {
    $path = Join-Path $slides $deck.File
    if (-not (Test-Path -LiteralPath $path)) {
        Write-Host ("Missing deck: {0}" -f $path) -ForegroundColor Red
        continue
    }
    try {
        Start-Process -FilePath $path | Out-Null
    } catch {
        if ($edge -and (Test-Path -LiteralPath $edge)) {
            Start-Process -FilePath $edge -ArgumentList ('"' + $path + '"') | Out-Null
        } else {
            Write-Host ("Could not open {0}" -f $path) -ForegroundColor Red
        }
    }
}
