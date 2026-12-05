# Builds the release exe and deploys it beside this script as cagentmon.exe, from any folder.
$ErrorActionPreference = 'Stop'
cargo build --release --manifest-path "$PSScriptRoot\Cargo.toml"
if ($LASTEXITCODE) { exit $LASTEXITCODE }
$exe = "$PSScriptRoot\cagentmon.exe"
$new = "$PSScriptRoot\target\release\cagentmon.exe"
if ((Test-Path $exe) -and (Get-FileHash $exe).Hash -eq (Get-FileHash $new).Hash) { exit 0 }
# the exes earlier deploys set aside, but those still running
Get-ChildItem "$PSScriptRoot\cagentmon.old*.exe" | Remove-Item -ErrorAction SilentlyContinue
# Windows locks a running exe but lets it be renamed: a running cagentmon carries on under a name of its own
if (Test-Path $exe) { Move-Item $exe "$PSScriptRoot\cagentmon.old.$(Get-Date -Format yyyyMMddHHmmssfff).exe" }
Copy-Item $new $exe
