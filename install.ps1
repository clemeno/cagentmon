#Requires -Version 7
# Installs cagentmon on this PC; rerun it after a git pull or a Claude Code update.
# Builds and deploys the exe, installs the claude-hud plugin (the quotas), adds the question hook
# to Claude Code's settings, adds a Start menu shortcut, and checks that Submit answers knows the
# installed Claude Code version. Each step leaves what is already in place as it is.
$ErrorActionPreference = 'Stop'

if (-not (Get-Command cargo -ErrorAction SilentlyContinue)) { throw 'cargo not found: install Rust with rustup (README, Build and test)' }
if (-not (Get-Command claude -ErrorAction SilentlyContinue)) { throw 'claude not found: install Claude Code first' }

$claudeDir    = $env:CLAUDE_CONFIG_DIR ?? "$HOME\.claude"
$settingsPath = "$claudeDir\settings.json"
function Read-Settings { (Test-Path $settingsPath) ? (Get-Content -Raw $settingsPath | ConvertFrom-Json) : [pscustomobject]@{} }

# 1. The exe
& "$PSScriptRoot\build-prod.ps1"
if ($LASTEXITCODE) { exit $LASTEXITCODE }

# 2. claude-hud, whose copy of the status line's input holds the quotas (README, How it works);
# before the hook, as its install rewrites settings.json
$settings = Read-Settings
if (-not $settings.enabledPlugins.'claude-hud@claude-hud') {
	if (-not $settings.extraKnownMarketplaces.'claude-hud') {
		claude plugin marketplace add jarrodwatts/claude-hud
		if ($LASTEXITCODE) { throw 'claude-hud: adding its marketplace failed' }
	}
	claude plugin install claude-hud@claude-hud
	if ($LASTEXITCODE) { throw 'claude-hud: install failed' }
	$settings = Read-Settings
}
if ($settings.statusLine.command -notmatch 'claude-hud') {
	Write-Warning 'claude-hud: run /hud in a Claude Code session, which points the status line at it; until then cagentmon shows no quotas'
}

# 3. The hook that saves a terminal session's question (README, Submit answers)
$exe = "$PSScriptRoot\cagentmon.exe" -replace '\\', '/'
# unquoted, so that the line parses in Git Bash and in PowerShell alike
if ($exe.Contains(' ')) { throw "the hook cannot call $exe unquoted: clone the repository to a path without spaces" }
$command = "$exe --asked"
if (-not $settings.hooks) { $settings | Add-Member hooks ([pscustomobject]@{}) }
if (-not $settings.hooks.PreToolUse) { $settings.hooks | Add-Member -Force PreToolUse @() }
$hook = $settings.hooks.PreToolUse.hooks | Where-Object command -Match 'cagentmon(\.exe)? --asked' | Select-Object -First 1
if ($hook.command -eq $command) {
	Write-Host "hook: already in $settingsPath"
} else {
	if ($hook) {
		$hook.command = $command # the clone moved
	} else {
		$settings.hooks.PreToolUse += [pscustomobject]@{ matcher = 'AskUserQuestion'; hooks = @([pscustomobject]@{ type = 'command'; command = $command; timeout = 5 }) }
	}
	New-Item -ItemType Directory -Force $claudeDir | Out-Null
	if (Test-Path $settingsPath) { Copy-Item -Force $settingsPath "$settingsPath.bak" }
	Set-Content -LiteralPath $settingsPath -NoNewline -Value ((($settings | ConvertTo-Json -Depth 100) -replace "`r`n", "`n") + "`n")
	Write-Host "hook: written to $settingsPath (the previous file is settings.json.bak)"
}

# 4. The Start menu shortcut
$shortcut                  = (New-Object -ComObject WScript.Shell).CreateShortcut("$env:APPDATA\Microsoft\Windows\Start Menu\Programs\cagentmon.lnk")
$shortcut.TargetPath       = "$PSScriptRoot\cagentmon.exe"
$shortcut.WorkingDirectory = $PSScriptRoot
$shortcut.Save()
Write-Host 'Start menu: cagentmon'

# 5. Submit answers types the question dialog's keys only on the versions it maps (MAPPED, src/ask.rs)
$version = (claude --version) -replace ' .*'
$mapped  = [regex]::Matches((Select-String -Path "$PSScriptRoot\src\ask.rs" -Pattern 'const MAPPED').Line, '"([\d.]+)"') | ForEach-Object { $_.Groups[1].Value }
if ($version -in $mapped) {
	Write-Host "Claude Code $($version): Submit answers works"
} else {
	# the newest mapped version still on disk; Claude Code's updater deletes the old ones
	$base = Get-ChildItem -Name "$HOME\.local\share\claude\versions" -ErrorAction SilentlyContinue | Where-Object { $_ -in $mapped } | Sort-Object { [version]$_ } | Select-Object -Last 1
	$how  = $base ? "compare its dialog first: python -I -X utf8 tools/dialog-diff.py $base $version" : 'no mapped version is left on disk to compare its dialog with'
	Write-Warning "Claude Code $version is not in MAPPED ($($mapped -join ', ')), so Submit answers stays off: add it to src/ask.rs, then rerun install.ps1; $how"
}
