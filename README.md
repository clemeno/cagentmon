# cagentmon

A desktop window that shows the agents running on this PC as a live graph,
with what each one uses and how full its context window is, beside a side
panel of the Claude plan's quotas and the whole PC's CPU, RAM, commit charge,
disks and GPUs.

## Origin

Written on 2026-12-01 to see at a glance which Claude sessions, background
commands and language servers hold the PC's memory, the question of
`~/.claude/rules/heavy-runs.md`. Rust, with `eframe` (egui) for the window,
`sysinfo` for the processes, disks and GPUs, `serde_json` for Claude Code's
files, and `windows` for the commit charge. Named `agentmon` until its first
commit. The sources are on GitHub, `https://github.com/clemeno/cagentmon.git`,
under the same git identity as cmote.

## Requirements

- Windows 10 or 11, 64-bit: the memory and GPU figures come from Windows APIs,
  so it builds and runs on Windows only.
- An OpenGL 2.0 graphics driver, which any current GPU driver provides. Some
  remote desktop sessions and virtual machines lack one: the window then does
  not open, and the reason goes to `%TEMP%\cagentmon.log`.
- Claude Code, whose files in `%USERPROFILE%\.claude` give the sessions,
  subagents and context fill. Without it, the graph shows only the Docker VM.
- The claude-hud status line plugin, for the plan's quotas only (see How it
  works).

## Install

From a clone, with PowerShell 7 (`pwsh`), Rust (see Build and test) and
Claude Code installed, from any shell (Git Bash would read a bare
`./install.ps1` as a shell script):

```sh
pwsh -File install.ps1
```

It builds and deploys `cagentmon.exe`, installs claude-hud when it is
missing, adds the question hook (see The graph) to
`~/.claude/settings.json` (keeping the previous file as `settings.json.bak`),
adds a Start menu shortcut, and warns when Submit answers does not know the
installed Claude Code's question dialog (see The graph, A new Claude Code
version). Rerun it after a `git pull` or a Claude Code
update: it leaves whatever is already in place as it is. After a first
install of claude-hud, run `/hud` in a session, as the script says.

## Usage

```sh
C:/tools/cagentmon/cagentmon.exe
```

Elsewhere, download `cagentmon-<version>-x86_64-pc-windows-msvc.exe` from the
[releases](https://github.com/clemeno/cagentmon/releases), and check it
against the release's `SHA256SUMS`: the exe is not code-signed, so SmartScreen
warns about it.

It refreshes every 2 seconds, with user rights. It reads only local files: no
credentials, no network. It costs about 0.5% of the machine's CPU (3% of one
core) and 100 MB of private memory. Each illustration
moving on screen keeps its frames, up to 100 MB of them: two sessions with
**Animations** on **Activity** brought it to 210 MB, with little more CPU.

Beside its exe, `cagentmon.json` keeps the window's width and height (in
points at 100% zoom) and its place on the desktop (in pixels), neither
while it is minimized or maximized; the followed transcripts panel's layout,
its height at the bottom and its width at the right, and the **Tasks**
panel's height (also at 100% zoom); the followed transcripts; whether
**Auto-fit** and **Auto-compact** are on; and the **Animations** picked.
cagentmon reads it at start, and writes it a second after one of them
changes and when it closes, so a copied folder takes them along. At start,
the window opens where Windows puts it for a moment, then moves to its
place, unless the monitor it was on is gone; the transcripts whose session
or subagent still runs reopen, and the others leave the file. A field it
lacks or cannot read takes its default: a 1500 × 900 window where Windows
puts it, a transcripts panel at the bottom, 320 points high (480 wide at the
right), a **Tasks** panel 420 points high, no transcript followed, every
toggle and the animations off. When the folder is read-only, the reason the
file was not written goes to `%TEMP%\cagentmon.log`.

## The graph

Each tree starts at a Claude session (`claude.exe`) or at the Docker / WSL
virtual machine (`vmmemWSL`), and holds every process it started, at any
depth: the shells of its commands (background ones included), MCP servers,
language servers (`node` tsserver, `rust-analyzer`). A Claude session started
inside another one stays in that one's tree.

Each box sits on the first row of its children, which come oldest first
(processes and subagents alike, a subagent by its transcript's creation), so a
new box goes below its siblings. Space is held to keep the graph still: each
tree keeps 2 blank rows at its bottom, and a subtree keeps its height for a
minute after it last needed it. A new command takes a row already there and
moves nothing else. When an older sibling ends, the younger ones move up a
row, within their tree. When a tree runs out of rows, it grows by the new box
and 2 fresh blank rows, and the trees below move down once. A tree emptied
deep inside can take a few minutes to shrink back: each level holds its
height for its own minute.

| Box | Border | Lines |
|---|---|---|
| Claude session | green and breathing when busy or awaiting a shell (its turn is over, a command it left in the background still runs), steady green while it waits on you (a permission, a question), gray when idle, orange and breathing while compacting on `/compact`, gold and breathing while compacting by itself | project (the last two folders of its working directory) and context fill; status and for how long, session name; the whole tree's process count, CPU and private memory |
| Subagent | purple, breathing | agent type and context fill; its task description; when its transcript last grew |
| Subagent interrupted | dim purple | as a subagent, with "interrupted" and when instead of the last write; it leaves the graph 2 minutes after |
| Docker VM | blue | its own figures |
| claude.exe with no session file | gray | "no session file" and its own figures |
| Other process | gray | name and what it runs (the first line of `bash -c` or `cmd /c`, or the script of `node`); its own CPU, private memory, I/O and GPU when busy; its subtree's totals when it has children |

**Context fill** (`ctx 20%`, top right, then a donut filled by the same
ratio) is the tokens sent with the last assistant turn (input, cache writes
and cache reads) over the model's context window: white below 25%, yellow
from 25%, gold from 35%, orange from 50%, red from 70%, by the rounded figure
shown. After a `/compact`, it is the tokens the
compaction left, until the next turn. The window size comes from, in order:
the last status line of that session; `[1m]` at the end of the requested model
(1M tokens); the last status line of any session on the same model. Until one
is known, the box shows the tokens alone (`ctx 199k`). Hover for the exact
figures and the model.

**Compacting** shows as a border that fades in and out every 3 seconds:
orange on `/compact`, with "compacting for" in place of "busy for"; gold when
Claude Code compacts by itself, in the middle of a turn or in a session idle
for long (its `idleCompaction` setting), with "compacting, busy for" and the
time since the turn began. Claude Code records no compaction in progress, so
cagentmon reads it off the session's terminal, where the spinner says
"Compacting conversation…", right under the `/compact` typed if there is one.

When no spinner says it, as in VS Code, where there is no terminal to read, it
infers a `/compact`: the session has been busy for 3 seconds, since after the
last line of its transcript, and that line ends where no turn runs: the line
that closed the last turn, an interruption, or a slash command's output. A
prompt writes its line at once; `/compact` writes its lines only once done. A
background agent keeps a session busy after its turn closed, but busy since
before that line, so it does not count.

A busy session's box shows what its spinner says as one more line of text:
its verb, then what Claude is at, "Caramelizing… still thinking"; or a todo in
progress, or a status such as "Waiting for API response".

With **Animations** on **Verb**, the animated illustration of the verb takes that
line's place, across the box's width inside the border; "Waiting for API
response", "Compacting conversation" and `/compact` have theirs too. A badge
over its top right corner says what Claude is at: thinking, still
thinking, thinking more, thinking some more, deep in thought, thought for,
picking the thought back up, running tool for, ran tool for. It takes 5 rows
then, which its children share, and one row again once no spinner shows. What
has no illustration, as a todo or a verb of a newer Claude Code, stays text.
Once the turn is over with a shell still running, as in "Worked for 8m 58s · 1
shell still running", the box shows the scene of that verb ("Working"), its
character waiting before a terminal.

With **Animations** on **Activity**, every session's box shows what it is at,
from its status and the end of its transcript, so in VS Code too:

| Scene | When |
|---|---|
| reading | `Read` |
| searching | `Grep`, `Glob`, `ToolSearch`, `LSP` |
| editing | `Edit`, `Write`, `NotebookEdit` |
| running | `Bash`, `PowerShell` |
| browsing | `WebFetch`, `WebSearch` |
| delegating | `Agent` |
| using | any other tool: an MCP server's, a skill, a to-do list |
| receiving | a tool's result came |
| asking | it waits on you: a permission, a question |
| waiting | no turn runs, a command left in the background does |
| idle | no turn runs |

A tool shows until its result comes, and for 3 seconds at least, as most reads
end between two refreshes; the result then shows until 6 seconds after it came.
Of several tools at once, the last one still running shows. In between, while
only the model works, the box shows the verb's illustration with its badge, or
that of "Thinking" when there is none; and while compacting, that of the
compaction.

With **Animations** on **Full**, the two become one: the scene stays that of the
session's verb, or of the last one its spinner showed, and its character does
the activity there. The baker reads the book in the kitchen, then dozes off
beside the oven once the turn is over. In the 41 scenes with no character that
draws its own arms, as an animal's, two arms come up from below to do it. While
it awaits a shell, the scene is that of the verb its last turn is summed up
with, as on **Verb**. Until cagentmon has seen a verb of the session, as always
in VS Code, it shows what **Activity** does.

The line above that, the last one of every other box, is when it started, on
the PC's clock, then how long ago: `started 2026-12-02 09:14 (12 min)`.
A subagent starts when its transcript was created.

The bar along the bottom of each box is its CPU use (its subtree's, for a box
with children), full width being the whole machine, inside the border. Hover a
box for its full command line, or a session's id, entry point and working
directory.

Drag or wheel to move, Ctrl+wheel to zoom (10% to 200%; the text stays sharp
past 100%),
**Fit** to see the whole graph again. At each
refresh, boxes glide to their new place in 0.3 s, new ones fade in, and ended
ones fade out where they were.

Beside **Fit**, two toggles and a list, off at the first start, then as last
left (see Usage):

- **Auto-compact** packs the boxes tight at each refresh: no spare rows, no
  space kept for boxes that ended, one blank row between trees. The graph
  takes the least room, at the cost of moving more.
- **Auto-fit** fits the whole graph in view after each refresh that makes its
  drawn area larger or smaller, and once when turned on. With both on, a
  refresh is compacted first, then fitted to the compacted area.
- **Animations** picks what each session's box shows from the next refresh:
  **Verb**, the animated illustration of a busy session's spinner verb in
  place of the verb; **Activity**, that of what any session is at, idle
  included; **Full**, that activity done by the character of the session's
  last verb; or **Off**, text alone.

**Transcripts**, after them, places the followed transcripts panel:
**Bottom**, under the graph and Trees, or **Right**, between Trees and the
side panel, at full height. Bottom at the first start, then as last left;
each layout keeps its own size (see Usage).

**Trees**, a panel between the graph and the side panel (or the transcripts
panel, at the right), lists each tree's
root, one per line with its border color: a session's project and name, the
Docker VM, or a `claude.exe` with no session file. It opens as wide as the
side panel; drag its left edge to resize it. A name too long for it ends in "…". Click one to fit the graph on
its tree; that turns Auto-fit and Auto-compact off, so no refresh refits or
repacks the view. Right-click one for the menu of its box. New roots come
last, and while a menu is open no root leaves the list: an ended one keeps
its place, its border turned black.

**Tasks**, a panel under Trees, tells what each session does in the background, so nobody has to
ask it for its status. Drag its top edge to resize it; the next start keeps its height. For each
session that ran a command or a subagent there, in the graph's order:

- the tool calls it waits for now, by their description;
- its running tasks: their title, how long they have run, how long ago they last wrote something
  and their last line;
- "N finished, the last 3 min ago", closed at first: how many ended, and the last 20 of them, done,
  failed or stopped.

Hover a task for its whole title, its times and its last 8 lines. A subagent writes no output there:
follow its transcript instead.

A task shows a bar with the time left when its output has a `[12/173]`, the way many scripts, ninja
and docker count their steps: the last one counts. The time left supposes that each step takes as
long as those done did on average, in this count only: a task can count each of its parts from 1.
The bar goes away once all are done, or when its time is over and the task writes lines without a
count; the task's last line stays. The count must reach the task's own output, not only a log file.

**Click a session's or a subagent's box** to give its cell's prompt in the
transcripts panel the keyboard focus, the cell opened first when its
transcript is not followed yet (only a session started in a terminal takes
what is typed there; see the prompt below). While a cell's prompt has the focus, the
graph outlines the whole tree its session or subagent is in.

**Right-click a box** for its menu:

| Item | Claude session | Subagent | Other process |
|---|---|---|---|
| Open | brings its window forward: VS Code's window of its folder when VS Code runs it, else its terminal's window | Open transcript: its `.jsonl` in the default program | Open file location: Explorer on its program, selected |
| Follow transcript | follows its transcript in the transcripts panel | same | grayed out: no transcript |
| Send /compact | types `/compact` and Enter into its terminal, at a second click on "Confirm: send /compact to <name>"; only for an interactive session started in a terminal, while it is idle, which its session file must still say just before the typing | grayed out: it shares its session's context | grayed out |
| Copy title | the box's first line | same | same |
| Copy name | the session name (`main-a5`) | the agent type | the program (`node.exe`) |
| Copy pid | its PID | grayed out: it runs inside its session's `claude.exe` | its PID |
| Close | ends it and every process it started (`taskkill /T /F`), at a second click on "Confirm: close N processes" | grayed out | same as a session; grayed out for the Docker VM, which `wsl --shutdown` ends |

While the menu is open, its box stays where it is, Auto-fit included. When
what it stands for ends meanwhile, the box turns to a black border and
"ended" at the next refresh. Copy pid and Close gray out, and a session's Open
becomes **Resume**: `claude --resume <id>` in a new Windows Terminal tab, in
its folder. An action that fails says why at the bottom of the menu, and a
grayed-out one says why on hover.

Send /compact types into the session's console as if from its keyboard, the
only way in: Claude Code runs a slash command only from its own prompt. A
VS Code extension session talks to its `claude.exe` through pipes, with no
console, so it cannot take it. Text typed at that prompt and not sent yet
stays in front of `/compact`, or of a transcript's prompt: clear it first.
While a dialog is open there (`/model`, the `/resume` list), its session file
says it is waiting, so nothing is typed.

**Right-click the graph's empty space** for **New Claude session**: a new
cell in the transcripts panel asks for a folder, typed (a path copied with
Explorer's Copy as path keeps its quotes and still works) or picked with
**Browse…** in Windows' folder dialog. **Start Claude here** opens a new
Windows Terminal window running PowerShell (`pwsh`) in that folder, which
runs `claude --session-id <a new id>` and stays open after it exits, and the
cell then follows the session by that id: "starting" until it
shows in a sample (up to 30 seconds, then "ended"), its prompt taking the
first message once it is idle, its transcript shown once Claude Code writes
it, at that first message. Until then, `cagentmon.json` does not keep the
cell. This session, like one resumed, gets cagentmon's environment without
its `CLAUDE*` variables: cagentmon started from a Claude session has them,
and a `claude` that sees them takes itself for that session's child and
saves no transcript.

**Followed transcripts** open in a panel, under the graph and Trees or at
the right (see **Transcripts** above), which appears with the first one and
goes with the last; drag its top edge, or its left edge at the right, to
resize it. It splits in equal cells of a balanced grid (1, 2 side by side,
then 2 by 2, 3 by 2, 3 by 3…; stacked instead, 2 by 3, in a panel taller
than wide), filled row by row from the top-left. Each cell shows the
assistant's messages in full, the user's in full or, in Markdown mode, their
first 3 rows (see below), each tool call
(`[Bash] Run the tests`) and the first line of its result, from the last
megabyte of the transcript when it started being followed, then each new
turn within a second. Its × stops following it; a session or subagent that
ends stays followed until then. Its **Auto-scroll** toggle, on at first,
keeps the view on the transcript's end: a scroll that leaves the end turns
it off, one that comes back to the end turns it on again, and turning it on
goes to the end. The cell's
**Markdown** toggle, at the top right and on at first, shows the messages as
a chat: the user's in blue bubbles at the right (a sent one not in the
transcript yet fainter, and shrunk with no ▾), the assistant's in gray
bubbles at the left, formatted (headings, lists, code blocks), each bubble
up to 85% of the cell's width, the tool calls and results between them as
lines. A message of the user's shows its first 3 rows; a longer one has a ▾
at its left that shows it whole, then a ▴ that shrinks it again. The last
of the user's messages whose top is scrolled above the view, whether later
ones are in the view or not, shows as a shrunk copy pinned at the top of
the transcript's view, on a strip that
takes the clicks of what it hides; not in a view less than twice as tall as
that strip. Markdown mode also shows what Claude Code writes in tags like a
tool call and its result:

- the end of a background task (`<task-notification>`): `[task]` and its
  summary, blue when it completed, red when it failed, orange when it was
  stopped or killed, then the first line of an agent's result;
- a `!` command: `! git status`, then its output, with what it wrote to
  stderr in red;
- a slash command: `/compact` and its arguments, then its output;
- a system reminder Claude Code adds to a message (the tools used before a
  compaction's summary): `[reminder]` and its text, dimmed, on its own line,
  its inner tags read as labels;
- under the result of an edit (or of a write over a file), the change it
  made, as Claude Code records it: each hunk's `@@` line, then its lines,
  added ones in green, removed ones in red, around them dimmed. What looks
  like a secret is hidden as `[REDACTED]` as the line is read, before it is
  kept or shown: a URL's password; a GitHub, GitLab, Slack, AWS, Google, npm,
  PyPI, OpenAI or Anthropic key, or a JWT; a run of 32 letters and digits
  mixing cases and digits; the value given to a name such as password,
  secret, token, api_key, authorization, encryptionKey, `DB_PASS` or
  `ENCRYPTION_KEY`, wherever it stands on the line (`--password=…`,
  `--password …`, `Password=…;` in a connection string,
  `<password>…</password>`, `'X-Api-Key: …'`) or on the next line (a
  Kubernetes `name:` and `value:`), and the string literals after such a
  name, also inside the string that holds it (SQL in a query, JSON in a
  shell argument), or after MySQL's `IDENTIFIED BY`, PHP's `mysqli_connect(`,
  `new mysqli(` and `new PDO(` and JDBC's `getConnection(`; MySQL's and
  MariaDB's `-p…` and curl's `-u user:…`; the lines of a private key. A
  heuristic: it hides some harmless text (the attributes after an HTML
  password field), and can miss a secret of another shape (in escaped JSON,
  for one).

The outputs show without the terminal's color codes. Off, they show as
Claude Code wrote them: the raw Markdown, the tags; the changes of edits do
not show, since raw would mean unredacted. Formatted, a message's
images do not load: showing it reads no file and fetches no URL.

A click on a web link, written as Markdown or as a bare `https://…`, opens
it in a new tab of the default browser. Only `http` and `https` addresses
open: a click on any other link (a file's path) says so in red. A link in a
quote is as gray as the quote, and underlined. An icon after each link
copies its address; one after each passage between backticks copies its
text, and one at the end of each quote copies the quote, without its `>`
but with its other Markdown. A code block has its own at its top right. The
icon turns into a ✔ once clicked. Raw, only the links have one, and the
copy of your last message pinned at the top has none.

What egui's fonts lack comes from Windows' fonts, read once
at start (15 MB of memory): an emoji from Segoe UI Emoji, in color, skin
tones and joined emoji (🧑‍💻) included, a flag as its two letters, which is
all that font has for one; then a symbol from Segoe UI Symbol. The cell's title
starts with the
state of what it follows: a session's status (busy, idle, awaiting a shell,
compacting), running or interrupted for a subagent, then interrupted, finished or ended
once it has left the graph.
An interruption shows as an orange "— interrupted —": Claude Code writes
`[Request interrupted by user]` into the transcript when a turn is cut short,
by Esc or by the parent agent stopping a subagent, so it is not something you
typed. A message typed during a turn shows where Claude Code takes it: at the
turn's next step (Claude Code 2.1.334 writes it there as an attachment, not a
user line), or as the next turn.

Each cell ends on a prompt, which takes text for an interactive session
started in a terminal. Shift+Enter starts a new line in it; it grows to
about 8 rows, then scrolls. Enter, the main one or the numpad's, or **Send**
queues its text: whenever the session's file says idle or busy, every
queued message goes into its terminal
as one message, each on a new line, then Enter. That is at once, while a turn or a
compaction runs too: Claude Code holds a message typed then until it can take
it. While a dialog waits on you in its terminal (a permission, a question),
where the Enter would answer it, they wait, on a "queued" line above the
prompt. cagentmon reads the session's file again before each paste and
before the Enter; when a dialog opens between the text and its Enter, the
text stays in the terminal's prompt and the next try types only what came
since, then the Enter. The line's × drops what is not typed into the terminal
yet; once only that Enter is left, a second × drops it too, and the text stays
in the terminal's prompt, to send or clear there. A minimized cagentmon keeps
drawing until its queues have gone. Once its Enter is typed, a message stays
under the transcript's last entry, dimmed, until the transcript has it, word
for word, or, once 10 seconds have passed since it was sent, until its session
is idle or gone: a message the transcript holds otherwise (a slash command
with arguments, text edited in the terminal's prompt) goes then. cagentmon
types the queued messages as a terminal pastes
text (bracketed), so a line break stays one and nothing is sent before the
Enter; control characters other than line breaks become spaces, and a final
`\` gets a space after it, which Claude Code would otherwise read with the
Enter as a line break. An empty field says why its session takes no prompt,
as does Send on hover; a failed try says why under the title and is tried
again 2 seconds later.

**Ctrl+V of an image** in the prompt (a screenshot: the clipboard holds an
image and no text) adds it to the next message, as the VS Code extension
attaches one. cagentmon saves it as a PNG file in
`%LOCALAPPDATA%\cagentmon\pasted` and, outside a dialog, pastes the file's
path into its prompt: Claude Code (2.1.334) attaches an image whose path is a
whole paste, as `[Image #N]`. The queued messages follow 3 seconds later,
while Claude Code reads the file: an Enter sooner would send the message
without it. An image pasted outside a dialog goes into the terminal's prompt
at once, so a message sent from the terminal takes it too. A thumbnail beside
Send shows each image, grayed until its path is pasted,
larger on hover, until its message goes, from the cell or the terminal; it
shows what cagentmon pasted, not a check that Claude Code took it. A message
may be images alone. The file is deleted with its thumbnail.

**Claude's questions** (AskUserQuestion) waiting for their answer show at the
bottom of the cell, as the VS Code extension lays them out: each question's
header and text, its options with their descriptions, as radio buttons for
one answer or checkboxes for several, and a free answer ("Type something"),
which typing picks. A VS Code session writes the question into its
transcript at once, and is answered in its window. A terminal session writes
it there only once its dialog has closed, so cagentmon reads it from the
copy its hook saves (below).

**Submit answers** types the keys of Claude Code's question dialog into the
session's terminal, one every 350 ms; the transcript then shows the answer.
It answers a session started in a terminal, while its session file says it
waits on the question (`waitingFor` "input needed", not a permission
prompt) and the hook saved that question as the wait began (other dialogs,
an MCP server's form, say "input needed" too), and only on a Claude Code
whose dialog cagentmon knows key by key (below): on another version, or for
a question whose options have previews (another dialog), the cell shows the
question and says to answer it in the terminal. The keys start from the dialog as it opened: once you have moved
in it in the terminal, answer there. Before each key it reads the session
file again, and stops once the dialog has closed. From an untouched dialog,
it never types Esc, nor reaches Cancel or "Chat about this", which would
drop the answers. A failure before the first key leaves Submit on, to try
again.

The hook goes in `~/.claude/settings.json`, beside any other `PreToolUse`
hooks. It saves the question as
`%LOCALAPPDATA%\cagentmon\asked\<session id>.json` and returns no decision,
so the dialog opens as before; a failure shows in the session and the
question goes on. cagentmon deletes a copy once a followed transcript shows
its answer; the copies of questions answered while their transcript was not
followed stay there. The entry, its path unquoted (a path without spaces) so
that the line parses in Git Bash and in PowerShell, which Claude Code runs when
it finds no Git Bash:

```json
"hooks": {
  "PreToolUse": [
    {
      "matcher": "AskUserQuestion",
      "hooks": [
        { "type": "command", "command": "C:/tools/cagentmon/cagentmon.exe --asked", "timeout": 5 }
      ]
    }
  ]
}
```

**A new Claude Code version** is checked on its own. The first time a
question waits in a session of a version, cagentmon reads that version's
program, `~/.local/share/claude/versions/<version>` (about a second), and
finds in it the seven pieces of code the keys go through: one question, the
dialog, the review, the select input, the multi-select's state and
component, and the guard that drops a key typed too soon. Their minified
names, memo slots and colors left out, it compares each with those of the
dialogs in `KNOWN` (`src/dialog.rs`), each kept as
`src/dialog/<version>.txt`. When all seven read as in one of them, in the
same minor version, Submit answers works on it; otherwise the cell says which
ones changed, and so does `install.ps1` after a Claude Code update
(`cagentmon.exe --check-dialog <version>`). cagentmon's keys must then be
checked against the change, from Git Bash (PowerShell neither waits for the
windowed exe nor takes its output):

```sh
cagentmon.exe --dialog 2.1.338 > new.txt
git diff --no-index src/dialog/2.1.337.txt new.txt
```

A change only to how things look or to mouse handling keeps the keys;
anything in key handling needs a reading. Then the try in a terminal: the
test below starts the installed Claude Code in a console of its own, has
its model ask four questions (single and multiple choice, free answers, the
review), types their answers as Submit answers does, and reads them back
from the transcript. It spends a few turns of Sonnet, and takes about half
a minute:

```sh
cargo build && cargo test live -- --ignored --nocapture
```

Once `keys` (`src/ask.rs`) follows the new dialog and the test passes, save
`new.txt` as `src/dialog/<version>.txt`, add it to `KNOWN`, and run
`install.ps1` again.

CPU is a share of the whole machine (6 cores), as in Task Manager. Memory is
the private bytes: the commit charge a process holds, as
`~/.claude/tools/claude-sessions.ps1` counts it. A process's `io` counts all
its I/O as Windows reports it per process: disk, but also network and pipes.

## The side panel

| Section | Shows |
|---|---|
| Claude plan | each quota window of the last status line that carried them: session (5 h), weekly (7 d), and any other the status line carries; used and time to reset; "out of date" once a window has reset since |
| CPU | used and idle, two minutes of history |
| RAM | used / total, free; outlined above 25 GB used |
| Commit charge | used / limit (RAM plus the pagefile's current size), free; outlined below 6 GB free |
| Disk, one per volume | space used / total, free; read and write per second |
| GPU, one per adapter | use, two minutes of history; dedicated VRAM used / total |
| Graph legend, last | what the box borders, the context fill colors and the bottom CPU bar mean; click its title to fold it |

Each bar and history curve takes the context fill's colors by its share used:
white below 25%, yellow from 25%, gold from 35%, orange from 50%, red from
70%, by the rounded figure shown; a curve, each step by the higher of its
two ends. A white outline marks RAM and the commit charge past their limits
above.

The quotas are account-wide, so the status line of any session gives them.
They are as fresh as the last status line drawn, which the panel states. As
far as the files show, only terminal (CLI) sessions draw one, not VS Code
sessions: while only VS Code sessions run, the figures age, and a model used
only in VS Code never gets its window size from a status line. Claude Code
passes the status line only the 5-hour and weekly windows; a per-model weekly
window (Fable) shows up here the day it passes one too.

The red limits of RAM and commit charge are those of
`~/.claude/rules/heavy-runs.md`. A red line under the title says when sampling
is late or has stopped.

## How it works

- `src/sample.rs` samples on its own thread every 2 seconds: all processes
  (`sysinfo`), memory, disks and GPUs. The first sample only sets the
  baselines of the per-second rates.
- `src/claude.rs` reads what Claude Code leaves in `~/.claude`:
  - the session files `sessions/<pid>.json` whose PID and start time match a
    running `claude.exe`;
  - each session's transcript, `projects/<project>/<session>.jsonl`, whose last
    assistant turn gives its context, and whose last line of the conversation
    says whether a turn runs (only the last 1 MB is read, and only once the
    file has grown);
  - the running subagents, `projects/<project>/<session>/subagents/agent-*`: a
    subagent runs inside its session's `claude.exe`, so it has no process of
    its own. It counts as running while its `.meta.json` is not marked
    `"finished": true` and its `.jsonl` transcript grew within the last 2 hours,
    or the last 2 minutes when its last line is an interruption: a subagent
    stopped mid-turn is never marked finished;
  - claude-hud's copy of the last status line's input,
    `plugins/claude-hud/heartbeat.json`, for the quotas and the context window
    size of its model.
- `src/lines.rs` reads the lines of a transcript into what they say, for the
  sessions' context and for the followed transcripts: no other file knows
  their format.
- `src/tasks.rs` reads each session's transcript from its start, then what is added to it, for the
  tasks it started and those that ended (by a notification, or stopped by Claude), and the last 4 KB
  of each task's output file, in `%TEMP%\claude`. A task without an end that started before its
  session's process was stopped with the previous one.
- `src/tree.rs` builds the trees (a child older than its parent holds a reused
  PID and is left out), sums each subtree, and gives each box its row. Each
  subtree's height is remembered from one sample to the next, by PID and
  start time, or by a subagent's transcript name, which holds the space
  described in The graph.
- `src/graph.rs` draws the boxes in an `egui::Scene`, with their right-click
  menu, `src/panel.rs` the side panel.
- `src/act.rs` does what the menu and the prompts ask outside the window:
  bring a window forward, start Windows Terminal, VS Code or Explorer, run
  `taskkill`.
- `src/terminal.rs` reads a session's console and types into it: before each
  paste or key, it checks that the session still takes it.
- `src/transcript.rs` follows the transcripts in their panel,
  reading each one as it grows, with each one's prompt; `src/outbox.rs` holds
  what the prompt sends, from its queue until the transcript has it, and
  `src/paste.rs` saves the images pasted into it as PNG files.
- A panic or a window that cannot open (no OpenGL) is written to
  `%TEMP%\cagentmon.log`: the release build has no console.

## Build and test

Prerequisites:

- [rustup](https://rustup.rs), on its default Windows host,
  `x86_64-pc-windows-msvc`. `rust-toolchain.toml` pins the Rust of every
  cargo run in this folder, the hook, CI and the Release workflow included
  (1.100.1, the minimum of eframe, egui and sysinfo being 1.95): rustup
  installs it, with clippy, rustfmt, rust-analyzer and rust-src, the first
  time cargo runs here. To move to a new Rust release, raise `channel` there
  and fix what its clippy flags, in one commit.
- The Microsoft C++ linker and Windows SDK that this toolchain needs: Visual
  Studio Build Tools with the "Desktop development with C++" workload. rustup's
  installer offers to install them.

```sh
cd C:/tools/cagentmon
cargo test
pwsh -File build-debug.ps1   # target/debug/cagentmon.exe
pwsh -File build-prod.ps1    # target/release/cagentmon.exe, deployed as ./cagentmon.exe
```

Once per clone, turn on the pre-commit hook, which runs the CI checks
(`cargo fmt --check`, clippy with warnings as errors, the tests) before each
commit, and have `git blame` skip the formatting commits:

```sh
git config core.hooksPath .githooks
git config blame.ignoreRevsFile .git-blame-ignore-revs
```

To see a UI change, `screenshot.ps1` builds the debug exe, runs a copy of it
from `target/screenshot/` with settings of its own (the deployed exe's stay
as they are), and saves its window to `target/screenshot/cagentmon.png`. The
copy reopens a followed transcript only if its session or subagent runs when
it starts:

```sh
pwsh -File screenshot.ps1 -Layout right -Width 1500 -Height 900 -Follow <a running transcript's .jsonl>
```

`build-prod.ps1` deploys even while cagentmon runs: Windows locks a running
exe but lets it be renamed, so the running one becomes
`cagentmon.old.<time>.exe`, which the next deploy deletes once it no longer
runs. An exe already up to date stays as it is.
Both scripts work from any folder.

## Release

As cmote's: a bare `MAJOR.MINOR.PATCH` tag builds and drafts the release.

1. Set `version` in `Cargo.toml`, then run `cargo build` so that `Cargo.lock`
   records it too: the workflow builds with `--locked`. Add the version's
   heading, with the date, and its changes to `CHANGELOG.md`. Commit all three.
2. Tag that commit: `git tag -a 0.2.0 -m "0.2.0 | <title>"`.
3. Push the commit and the tag. The Release workflow
   (`.github/workflows/release.yml`) checks that the tag matches `Cargo.toml`,
   runs the tests, builds the exe, and attaches it with its `SHA256SUMS` to a
   draft release.
4. Review the draft on GitHub, then publish it.

## Files

| Path | What it is |
|---|---|
| `cagentmon.exe` | the built tool, copied from `target/release/` by `build-prod.ps1` |
| `cagentmon.old.<time>.exe` | an exe that `build-prod.ps1` replaced while it ran; not in git |
| `install.ps1` | installs cagentmon and its Claude Code integration, safe to rerun (see Install) |
| `build-debug.ps1`, `build-prod.ps1` | build the debug exe, or build the release exe and deploy it (see Build and test) |
| `cagentmon.json` | the window's size and place, the transcripts panel's layout and size, the tasks panel's height, the followed transcripts and the toggles, written by the tool (see Usage); not in git |
| `src/` | Rust source |
| `src/dialog/` | the question dialogs that Submit answers knows, one per Claude Code version they were read from (see The graph, A new Claude Code version) |
| `CHANGELOG.md` | what changed in each release |
| `.github/workflows/release.yml` | builds and drafts a release on a version tag |
| `.github/workflows/ci.yml` | runs the pre-commit hook's checks on each push to `main` and each pull request |
| `.githooks/pre-commit` | `cargo fmt --check`, clippy and the tests before each commit (see Build and test) |
| `rustfmt.toml` | the code's format: 120 columns |
| `rust-toolchain.toml` | the Rust version and components the hook, CI and the release build use (see Build and test) |
| `screenshot.ps1` | saves a debug cagentmon's window to a PNG, at a given size and transcripts layout (see Build and test) |
| `.claude/skills/run-cagentmon/` | the Claude Code skill that takes those screenshots to check a UI change || `.git-blame-ignore-revs` | the formatting commits that `git blame` skips (see Build and test) |
| `LICENSE` | the MIT license |
| `target/` | cargo build output, safe to delete (`cargo clean`) |

## Known limits (upgrade when needed)

- Subagents have no CPU or memory of their own: theirs is part of their
  session's `claude.exe`.
- A subagent blocked for more than 2 hours on one command drops out of the
  graph until its transcript grows again: older Claude versions never mark a
  subagent finished, so silence is the only end signal for them.
- The quotas need claude-hud: without it, nothing on disk holds the status
  line's input. The Fable weekly quota is only in Claude Code's `/usage` data,
  which needs the OAuth token and a call to Anthropic's API; cagentmon does
  neither (decision of 2026-12-01).
- A subagent that is sent another message after it finished stays "done" in Tasks, and tasks of the
  `Monitor` tool do not show there: no transcript had one to learn from.
- GPU use sums all engines of an adapter (and of a process), as sysinfo reads
  it: it reads higher than Task Manager, which shows the busiest engine, and
  can pass 100%.
- Only `claude.exe` and the Docker VM start trees. Another agent program would
  need its process name added to `ROOTS` in `src/tree.rs`.
- Without administrator rights, the Docker VM's memory may read low, and its
  start time reads "started at an unknown time".
- With no terminal to read, compacting is inferred, as Claude Code writes
  nothing while it runs: an automatic compaction in the middle of a turn shows
  as busy, and so does a `/compact` typed after a finished turn in a VS Code
  session with no Stop hook, where such a turn ends on no line of its own. A long `!` shell
  command typed at a session's prompt, or a slow prompt hook, may show as
  compacting.

## License

MIT: see [LICENSE](LICENSE).
