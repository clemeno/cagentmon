# Screenshots a debug cagentmon's window to a PNG, from any folder: builds the debug exe, runs a copy
# of it from target\screenshot\ with a cagentmon.json of its own (the window's size and place, the
# transcripts layout, at most one followed transcript), waits for its first refreshes, saves its
# client area, closes it.
param(
    # where the PNG goes
    [string]$Out = "$PSScriptRoot\target\screenshot\cagentmon.png",
    # the window's inner size in points: cagentmon's own first-run default is 1500 x 900
    [int]$Width = 1500,
    [int]$Height = 900,
    [ValidateSet('bottom', 'right')][string]$Layout = 'bottom',
    # a running session's or subagent's .jsonl: without one, no transcripts panel shows
    [string]$Follow,
    # the illustrations the sessions show: none, their spinner verb's, their activity's, or both in one
    [ValidateSet('off', 'verb', 'activity', 'full')][string]$Animations = 'off',
    # seconds before the capture: the first snapshot comes after about 2, a reopened transcript after it
    [int]$Wait = 6
)
$ErrorActionPreference = 'Stop'
# .NET's Save reads a relative path from the process's folder, not PowerShell's
$Out = [IO.Path]::GetFullPath($Out, $PWD.Path)
# from the repo: rustup reads rust-toolchain.toml from the current folder, not from --manifest-path
Push-Location $PSScriptRoot
try { cargo build } finally { Pop-Location }
if ($LASTEXITCODE) { exit $LASTEXITCODE }
$dir = "$PSScriptRoot\target\screenshot"
New-Item -ItemType Directory -Force $dir | Out-Null
# a copy, so its cagentmon.json is not that of target\debug\cagentmon.exe
Copy-Item "$PSScriptRoot\target\debug\cagentmon.exe" $dir -Force
$config = @{ width = $Width; height = $Height; x = 100; y = 100; transcripts_layout = $Layout; follow = @(); animations = $Animations }
if ($Follow) { $config.follow = @(@{ title = (Split-Path -LeafBase $Follow); path = (Resolve-Path $Follow).Path }) }
$config | ConvertTo-Json -Depth 3 | Set-Content "$dir\cagentmon.json" -Encoding utf8NoBOM

Add-Type -AssemblyName System.Drawing
Add-Type -Namespace Shot -Name Win -MemberDefinition @'
[DllImport("user32.dll")] public static extern bool SetProcessDpiAwarenessContext(IntPtr value);
[StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; }
[DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr hWnd, out RECT rect);
[DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr hWnd, IntPtr hdc, uint flags);
[DllImport("user32.dll")] public static extern uint GetDpiForWindow(IntPtr hWnd);
'@
# per-monitor aware: the client rect in pixels, not scaled down to 96 DPI; false when already set
$null = [Shot.Win]::SetProcessDpiAwarenessContext([IntPtr]-4)

# in this console: a debug build is a console program, which would open a console window of its own
$p = Start-Process "$dir\cagentmon.exe" -PassThru -NoNewWindow
try {
    Start-Sleep -Seconds $Wait
    $p.Refresh()
    if ($p.HasExited) { throw "cagentmon exited with code $($p.ExitCode): see $env:TEMP\cagentmon.log" }
    $hwnd = $p.MainWindowHandle
    if ($hwnd -eq [IntPtr]::Zero) { throw "cagentmon's window did not open within $Wait s" }
    $r = New-Object Shot.Win+RECT
    $null = [Shot.Win]::GetClientRect($hwnd, [ref]$r)
    $bmp = New-Object System.Drawing.Bitmap ($r.Right - $r.Left), ($r.Bottom - $r.Top)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $hdc = $g.GetHdc()
    # PW_CLIENTONLY | PW_RENDERFULLCONTENT: the OpenGL content too, even behind other windows
    $ok = [Shot.Win]::PrintWindow($hwnd, $hdc, 3)
    $g.ReleaseHdc($hdc)
    $g.Dispose()
    if (-not $ok) { throw 'PrintWindow failed' }
    New-Item -ItemType Directory -Force (Split-Path $Out) | Out-Null
    $bmp.Save($Out, [System.Drawing.Imaging.ImageFormat]::Png)
    $bmp.Dispose()
    "$Out ($($r.Right) x $($r.Bottom) pixels)"
    # Windows shrinks a window larger than its screen: 1500 x 900 points is 2250 x 1350 pixels at 150%
    $scale = [Shot.Win]::GetDpiForWindow($hwnd) / 96
    if ($r.Right -lt [math]::Floor($Width * $scale) -or $r.Bottom -lt [math]::Floor($Height * $scale)) {
        Write-Warning "smaller than $Width x $Height points at $($scale * 100)%: the screen clamped the window"
    }
} finally {
    if (-not $p.HasExited) {
        $null = $p.CloseMainWindow()
        if (-not $p.WaitForExit(5000)) { $p.Kill() }
    }
}
