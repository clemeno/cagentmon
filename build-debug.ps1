# Builds the debug exe, target\debug\cagentmon.exe, from any folder.
cargo build --manifest-path "$PSScriptRoot\Cargo.toml"
exit $LASTEXITCODE
