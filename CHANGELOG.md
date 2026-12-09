# Changelog

What changed between releases. Versions are bare `MAJOR.MINOR.PATCH`, matching the tags and
`Cargo.toml`. Pushing a tag builds the exe and opens a draft release, so each heading's date is
written in the release commit itself, the one the tag points at.

## 0.8.0 — 2026-12-09

### Added

- A **Transcripts** select beside Auto-compact puts the followed transcripts panel at the bottom
  or at the right, between Trees and the side panel; `cagentmon.json` keeps the layout, and a
  size for each. A panel taller than wide stacks its transcripts: 2 one above the other.
- `screenshot.ps1` saves a debug cagentmon's window to a PNG, at a given size and transcripts
  layout, without touching the deployed exe's settings; the `run-cagentmon` Claude Code skill
  takes those screenshots to check a UI change.
- A pre-commit hook (`.githooks/`, enabled once per clone) and a CI workflow on each push run
  `cargo fmt --check`, clippy with warnings as errors, and the tests.

### Changed

- The numpad's Enter sends the prompt, like the main Enter; only Shift+Enter starts a new line.
- Built with Rust 1.100.1, pinned in `rust-toolchain.toml` for every build, the release's
  included; the code is formatted with rustfmt at 120 columns (`rustfmt.toml`).

## 0.7.0 — 2026-12-05

### Added

- `install.ps1` builds and deploys cagentmon, installs claude-hud, adds the question hook and a
  Start menu shortcut; rerun it after a `git pull` or a Claude Code update.
- `build-debug.ps1` and `build-prod.ps1`; the latter deploys even while cagentmon runs.

### Changed

- Submit answers checks a new Claude Code version on its own, from its program, rather than from
  a list of versions: one whose question dialog reads as a known one, in the same minor version,
  takes typed answers; any other says which parts of its dialog changed. `cagentmon.exe
  --dialog <version>` prints them, to compare with `src/dialog/`; it replaces
  `tools/dialog-diff.py`. The dialogs of 2.1.332 and 2.1.337 are known: 2.1.334 and 2.1.336
  are no longer installed here to read, so they take answers only if they read as one of them.
- Submit answers types a question's answers on Claude Code 2.1.337 too, tried live with
  `cargo test live -- --ignored`, which has Claude Code ask four questions in a console and
  answers them.

## 0.6.1 — 2026-12-04

### Changed

- Submit answers types a question's answers on Claude Code 2.1.336 too.

### Fixed

- The `--asked` hook's line in the README parses in PowerShell too, which Claude Code runs when
  it finds no Git Bash: its path is no longer quoted. Unquote it in your own
  `~/.claude/settings.json` entry.

## 0.6.0 — 2026-12-04

### Added

- In Markdown mode, a shrunk message of the user's has a ▾ at its left that shows it whole, then
  a ▴ that shrinks it again. The last of the user's messages whose top is scrolled above the
  view, whether later ones are in the view or not, shows as a shrunk copy pinned at the top of
  the transcript's view.
- The prompt takes several lines: Shift+Enter or the numpad's Enter starts a new line, Enter
  still sends. It grows to about 8 rows, then scrolls.

### Changed

- In Markdown mode, a message of the user's shows its first 3 rows, no longer the whole message.

## 0.5.0 — 2026-12-03

### Added

- A right-click on the graph's empty space opens a menu with **New Claude session**: a new cell
  of the transcripts panel takes a folder, typed or picked in Windows' folder dialog, starts
  `claude` there in a new Windows Terminal window running PowerShell, then follows that session,
  its prompt included.
- A click on a session's or a subagent's box gives its cell's prompt the keyboard focus,
  following its transcript first when no cell does; while a cell's prompt has the focus, the
  graph outlines the whole tree of its session or subagent.

### Fixed

- Resume, and a session started from cagentmon, save their transcript when cagentmon itself was
  started from a Claude session: they no longer inherit its `CLAUDE*` variables, which made them
  that session's children, with transcript saving off.

## 0.4.0 — 2026-12-03

### Added

- A prompt at the bottom of each followed transcript of an interactive session started in a
  terminal: Enter or Send queues its text, and every queued message goes into the session's
  terminal as one message, one per line, whenever it is idle or busy (Claude Code holds a
  message typed during a turn or a compaction until it can take it), never while a dialog waits
  on you. From its Enter, a message stays under the transcript, dimmed, until the transcript
  has it.
- Claude's questions (AskUserQuestion) show at the bottom of a followed transcript, with their
  options (one answer or several) and a free answer. Submit answers types them into a terminal
  session's question dialog, on Claude Code 2.1.332 and 2.1.334, whose dialog keys cagentmon
  follows. A terminal session's question comes from `cagentmon.exe --asked`, a `PreToolUse` hook
  to add to `~/.claude/settings.json` (see the README).
- Ctrl+V of an image (a screenshot) in a transcript's prompt adds it to the next message, with
  a thumbnail beside Send. It is saved as a PNG file, whose path cagentmon pastes into the
  session's prompt at once, or once its dialog closes, before the queued messages; Claude Code
  2.1.334 attaches it.
- A **Markdown** toggle at the top right of each followed transcript, on by default: the
  assistant's messages formatted, and what Claude Code writes in tags (the end of a background
  task, a `!` command, a slash command, and their outputs) like a tool call and its result, and
  a system reminder in a message on its own dimmed line; off, all as Claude Code wrote them.
- In Markdown mode, a chat's bubbles: the user's messages in blue at the right, the
  assistant's in gray at the left, the tool calls between them.
- In Markdown mode, the change an edit made, under its result: added lines in green, removed
  ones in red, with what looks like a secret (a key, a password, a token) hidden as
  `[REDACTED]`.
- An **Auto-scroll** toggle beside **Markdown**, on by default: the view follows the
  transcript's end; a scroll that leaves the end turns it off, one that comes back to it turns
  it on again.
- `cagentmon.json`, beside the exe, keeps the window's size and place, the followed transcripts
  panel's height, the followed transcripts and the Auto-fit and Auto-compact toggles from one
  run to the next. At start, the transcripts whose session or subagent still runs reopen; the
  others are dropped.

### Changed

- The side panel's bars and history curves take the context fill's colors, white to red by
  the share used; a quota turns red from 70%, not 90%, and RAM or the commit charge past its
  heavy-run limit gets a white outline, not a red fill.
- **Auto-fit** and **Auto-compact** are toggle buttons, as the transcripts' toggles, not
  checkboxes.
- A followed transcript shows each message whole: it was cut at 2,000 characters.
- A busy session's border breathes, as a compacting one's does, and so does a subagent's; a
  session waiting on you (a permission, a question) stays steady.

### Fixed

- An emoji shows in color from Windows' Segoe UI Emoji, and a symbol egui's fonts lack from
  Segoe UI Symbol, not as an empty box; a code block's copy button is drawn on whole pixels.
- A message typed during a turn shows in the followed transcript when Claude Code takes it at
  the turn's next step: Claude Code 2.1.334 writes it as an attachment, which cagentmon skipped.
- The boxes' text stays sharp when the graph is zoomed in past 100%: it was drawn at 100%,
  then stretched.

## 0.3.0 — 2026-12-02

### Added

- Each box ends on when it started, on the PC's clock, then how long ago:
  `started 2026-12-02 09:14 (12 min)`.
- A donut after the context fill, filled by the same ratio.
- A right-click menu on each box: Open (a session's window, a subagent's transcript, a
  program's folder), Copy title, Copy name, Copy pid, and Close (the process and all it
  started, after a confirming click). Its box stays in place while it is open; once what it
  stands for ends, the box turns black and "ended", and a session's Open becomes Resume.
- Follow transcript, in the same menu for sessions and subagents: their live transcripts in a
  panel under the graph, in a balanced grid of equal cells from the top-left, each closed by
  its ×. Each cell's title starts with the state of what it follows: busy or idle, running or
  interrupted, finished or ended.
- Send /compact, in the same menu, for an idle session started in a terminal: types `/compact`
  and Enter into its console after a confirming click.
- A compacting session's border turns orange and breathes, and its status reads "compacting",
  in its box and its followed transcript: busy for 3 seconds, since after its transcript's last
  line, which ends where no turn runs, whoever typed `/compact`.
- Trees, a panel between the graph and the side panel, lists the trees' roots: a click fits the
  graph on that tree and turns Auto-fit and Auto-compact off; a right-click opens the same menu
  as its box.
- Interrupted subagents: one whose transcript ends on Claude Code's `[Request interrupted by
  user]` gets a dim border and "interrupted" with its time, and leaves the graph 2 minutes
  later instead of after 2 hours of silence (stopping a subagent never marks it finished).
  The transcript panel shows the line as an orange "— interrupted —", not as a user message.

### Changed

- The context fill's colors come in five steps: white below 25%, yellow from 25%, gold from
  35%, orange from 50%, red from 70%, by the rounded figure shown (before: the text color below
  50%, orange from 50%, red from 80%).
- The window keeps its dark theme when Windows is in light mode.

### Fixed

- The CPU bar sits inside the box's border, clear of its rounded corners.
- Ctrl+C copies the selected text to the clipboard, and so do the menu's Copy items: the build
  had left out eframe's clipboard support.

## 0.2.0 — 2026-12-01

### Added

- **Auto-compact** and **Auto-fit** toggles beside **Fit**, off at each start. Auto-compact packs
  the boxes tight at each refresh; Auto-fit fits the graph in view after a refresh that made it
  larger or smaller, the compaction coming first when both are on.

## 0.1.0 — 2026-12-01

The first release.

### The graph

- One tree per Claude session (`claude.exe`) and for the Docker / WSL virtual machine, with every
  process it started, at any depth: shells of its commands, MCP servers, language servers. A
  session started inside another one stays in that one's tree.
- A box per running subagent under its session, with its type, task and last write.
- A process box shows its own CPU and private memory, its I/O and GPU when busy, and its
  subtree's totals when it has children. A session box shows its whole tree's process count, CPU
  and memory.
- The context fill of each session and subagent (`ctx 20%`), orange from 50% and red from 80%.
- A steady layout: children come oldest first, each tree keeps 2 blank rows for its next boxes,
  and a subtree keeps its height for a minute after it last needed it. At each refresh, boxes
  glide to their new place in 0.3 s, new ones fade in and ended ones fade out.
- Drag to move, wheel to zoom, **Fit** to see it all.

### The side panel

- The Claude plan's quotas (5-hour session and weekly) from the last status line drawn by
  claude-hud, with the time to reset, marked out of date once a window has reset since.
- CPU, RAM and commit charge, used and free, with two minutes of history. RAM turns red above
  25 GB used and the commit charge below 6 GB free.
- Each disk's space used and free, with its reads and writes per second.
- Each GPU's use, with two minutes of history, and its dedicated memory used out of the total.
- A legend of the graph's colors.

### Limits

- Windows 10 or 11 only. It reads local files only: no credentials, no network.
- Refreshes every 2 seconds, for about 0.5% of the machine's CPU and 100 MB of memory.
- See the README's Known limits.
