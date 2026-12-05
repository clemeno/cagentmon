# Builds the release exe and deploys it beside this script as cagentmon.exe, from any folder.
$ErrorActionPreference = 'Stop'
cargo build --release --manifest-path "$PSScriptRoot\Cargo.toml"
if ($LASTEXITCODE) { exit $LASTEXITCODE }
$exe = "$PSScriptRoot\cagentmon.exe"
# Windows locks a running exe but lets it be renamed: a running cagentmon carries on as cagentmon.old.exe
if (Test-Path $exe) { Move-Item -Force $exe "$PSScriptRoot\cagentmon.old.exe" }
Copy-Item "$PSScriptRoot\target\release\cagentmon.exe" $exe
