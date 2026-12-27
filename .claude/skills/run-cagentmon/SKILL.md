---
name: run-cagentmon
description: Screenshot cagentmon's window from a debug build, in either transcripts layout and at any window size. Use to see a UI or layout change on screen before its review, or when asked to run or screenshot the app.
---

# Run cagentmon and see it

`screenshot.ps1`, at the repo root, builds the debug exe, runs a copy of it from `target\screenshot\` with a `cagentmon.json` of its own, saves the window's client area to a PNG, and closes it. The deployed `cagentmon.exe` and its settings stay untouched; a cagentmon already running stays open.

1. Pick the shots the change needs. The default window, 1500 × 900 points, is cagentmon's first-run size, smaller than a resized window usually is: check there first. A change near the transcripts panel needs both layouts, `-Layout bottom` and `-Layout right`.
2. For the transcripts panel to show, follow a transcript that is running: your own session's, `$HOME/.claude/projects/C--tools-cagentmon/$CLAUDE_CODE_SESSION_ID.jsonl` (one folder per project path).
3. Run each shot, from Git Bash at the repo root:

   ```sh
   pwsh -NoProfile -File screenshot.ps1 -Layout right -Follow "$HOME/.claude/projects/C--tools-cagentmon/$CLAUDE_CODE_SESSION_ID.jsonl" -Out ".scratch/tmp/${CLAUDE_CODE_SESSION_ID:0:8}/right.png"
   ```

   `-Width` and `-Height` set the window's size in points, `-Animations verb` or `-Animations activity` picks the sessions' illustrations (none by default), `-Wait` the seconds before the capture (6 by default: the first refresh, then the followed transcript). It prints the PNG's path and size in pixels, and warns when the screen was too small for the size asked; the window shows for those seconds.
4. Read each PNG with the Read tool. A shot is done when every widget the change adds or moves is in sight, whole and reachable: nothing clipped at a panel's edge, no text over another.
