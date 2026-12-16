# Khindie Bridge installer for Windows.
# Makers double-click "Install on Windows.cmd", which runs this script. It checks the PC, copies the
# toolkit onto it, and switches it on in Claude Code for this user. Running it again updates the
# toolkit in place and keeps its audit log.
#
# For Group IT:
#   KHINDIE_INSTALL_DIR  where the toolkit is copied (default: %LOCALAPPDATA%\KhindieBridge)
#   CLAUDE_CONFIG_DIR    Claude Code's own setting; set it to test the installer in a throwaway folder
# Keep this file plain ASCII: Windows PowerShell 5.1 misreads other characters.

$ErrorActionPreference = 'Continue'

$source = Split-Path -Parent $PSScriptRoot
$target = if ($env:KHINDIE_INSTALL_DIR) { $env:KHINDIE_INSTALL_DIR } else { Join-Path $env:LOCALAPPDATA 'KhindieBridge' }
$pluginId = 'khindie-bridge@khindie'

function Write-Ok($text) { Write-Host "  OK   $text" -ForegroundColor Green }

function Stop-Install($text) {
    Write-Host ''
    Write-Host "NOT INSTALLED: $text" -ForegroundColor Red
    Write-Host 'Please send a screenshot of this window to Group IT (KIQ).'
    exit 1
}

function Find-Claude {
    $cmd = Get-Command claude -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($cmd) { return $cmd.Source }
    $places = @(
        "$env:USERPROFILE\.local\bin\claude.exe",
        "$env:APPDATA\npm\claude.cmd",
        "$env:LOCALAPPDATA\Programs\claude\claude.exe"
    )
    foreach ($p in $places) { if (Test-Path $p) { return $p } }
    return $null
}

function Find-Python {
    foreach ($py in @('python', 'py', 'python3')) {
        $cmd = Get-Command $py -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($cmd) {
            & $cmd.Source -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' *> $null
            if ($LASTEXITCODE -eq 0) { return $cmd.Source }
        }
    }
    return $null
}

function Test-Shell {
    # The toolkit's hooks run through "sh", which comes with Git for Windows.
    if (Get-Command sh -CommandType Application -ErrorAction SilentlyContinue) { return $true }
    $places = @(
        $env:CLAUDE_CODE_GIT_BASH_PATH,
        "$env:ProgramFiles\Git\bin\bash.exe",
        "${env:ProgramFiles(x86)}\Git\bin\bash.exe",
        "$env:LOCALAPPDATA\Programs\Git\bin\bash.exe"
    )
    foreach ($p in $places) { if ($p -and (Test-Path $p)) { return $true } }
    return $false
}

function Get-JsonOutput($claudeArgs) {
    $text = (& $claude @claudeArgs 2>$null) -join "`n"
    if ($LASTEXITCODE -ne 0) { return $null }
    try { return $text | ConvertFrom-Json -ErrorAction Stop } catch { return $null }
}

Write-Host ''
Write-Host 'Khindie Bridge installer' -ForegroundColor Cyan
Write-Host '-------------------------'
Write-Host 'Close Claude Code before installing. Checking this PC...'

if (-not (Test-Path (Join-Path $source '.claude-plugin\marketplace.json'))) {
    Stop-Install "the toolkit files are missing. The installer must stay in the same folder as the '.claude-plugin' and 'plugins' folders."
}

$claude = Find-Claude
if (-not $claude) { Stop-Install 'Claude Code is not installed on this PC. Ask Group IT to install it first.' }
Write-Ok 'Claude Code found'

$python = Find-Python
if (-not $python) { Stop-Install 'Python 3 is not installed on this PC. Ask Group IT to install Python 3 first: the safety checks need it.' }
Write-Ok 'Python 3 found'

if (-not (Test-Shell)) { Stop-Install 'Git for Windows is not installed on this PC. Ask Group IT to install it first: the safety checks need it.' }
Write-Ok 'Git for Windows found'

Write-Host ''
Write-Host 'Copying the toolkit to this PC...'
$sameFolder = (Resolve-Path $source).Path.TrimEnd('\') -eq [IO.Path]::GetFullPath($target).TrimEnd('\')
if (-not $sameFolder) {
    try {
        New-Item -ItemType Directory -Force $target -ErrorAction Stop | Out-Null
        foreach ($part in @('.claude-plugin', 'plugins')) {
            $dest = Join-Path $target $part
            if (Test-Path $dest) { Remove-Item -Recurse -Force $dest -ErrorAction Stop }
            Copy-Item -Recurse -Force (Join-Path $source $part) $dest -ErrorAction Stop
        }
    } catch {
        Stop-Install "could not copy the toolkit to $target. Close Claude Code and try again. $($_.Exception.Message)"
    }
}
Write-Ok "Copied to $target"

Write-Host ''
Write-Host 'Switching the toolkit on in Claude Code...'
# Keep an existing registration of this folder: removing it would also delete the toolkit's audit log.
$targetFull = [IO.Path]::GetFullPath($target).TrimEnd('\')
$known = Get-JsonOutput @('plugin', 'marketplace', 'list', '--json')
$current = $known | Where-Object { $_.name -eq 'khindie' } | Select-Object -First 1
$registered = $false
if ($current) {
    if ($current.source -eq 'directory' -and $current.path -and
        ([IO.Path]::GetFullPath($current.path).TrimEnd('\') -eq $targetFull)) {
        $registered = $true
    } else {
        & $claude plugin marketplace remove khindie *> $null
    }
}
if (-not $registered) {
    & $claude plugin marketplace add $target
    if ($LASTEXITCODE -ne 0) { Stop-Install 'Claude Code could not add the toolkit.' }
}

& $claude plugin install $pluginId --scope user
if ($LASTEXITCODE -ne 0) { Stop-Install 'Claude Code could not install the toolkit.' }

$plugins = Get-JsonOutput @('plugin', 'list', '--json')
if ($null -eq $plugins) { Stop-Install 'Claude Code could not list its plugins. Ask Group IT to update Claude Code.' }
$toolkit = $plugins | Where-Object { $_.id -eq $pluginId -and $_.scope -eq 'user' } | Select-Object -First 1
if ($toolkit -and $toolkit.enabled -ne $true) {
    & $claude plugin enable $pluginId --scope user *> $null
    $plugins = Get-JsonOutput @('plugin', 'list', '--json')
    $toolkit = $plugins | Where-Object { $_.id -eq $pluginId -and $_.scope -eq 'user' } | Select-Object -First 1
}
if (-not $toolkit -or $toolkit.enabled -ne $true) {
    Stop-Install 'the toolkit did not show as switched on in Claude Code.'
}
Write-Ok 'Toolkit installed and switched on'

& $python (Join-Path $target 'plugins\khindie-bridge\scripts\always_on.py') install *> $null
if ($LASTEXITCODE -eq 0) { Write-Ok 'Always-on rules added for every project' }

Write-Host ''
Write-Host 'DONE. The Khindie Bridge is installed.' -ForegroundColor Green
Write-Host ''
Write-Host 'Next steps:'
Write-Host '  1. Open Claude Code again.'
Write-Host '  2. To check, type  /khindie-bridge:always-on  in Claude Code. It should say ON for every project.'
Write-Host '  3. To start a new app, open Claude Code in your Apps folder and say what you need.'
exit 0
