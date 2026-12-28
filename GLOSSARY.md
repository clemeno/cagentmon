# cagentmon

A live window of the Claude Code sessions running on this PC: what each one is doing, what it
runs, and its transcript, which can be followed and answered.

## Language

**Session**:
One running Claude Code, in a terminal or in VS Code, known by the file it keeps in
`~/.claude/sessions`.
_Avoid_: agent, instance

**Subagent**:
An agent a session started, which runs inside that session's process.
_Avoid_: child session, task

**Background task**:
A command or a subagent that a session started without waiting for its end, known until then by its
id: it runs, then it is done, failed or stopped.
_Avoid_: job, shell (only the process of a command)

**Transcript**:
The file a session or a subagent writes its conversation to, one line at a time.
_Avoid_: log

**Entry**:
One thing a followed transcript shows: a message, a tool call, its result, a diff or an
interruption. A line of the transcript gives none, one or several.

**Status**:
What a session is doing: idle, awaiting a shell it left in the background, busy, compacting, waiting on its
question, waiting on another dialog, or unknown. One at a time, decided from its file, its transcript and its spinner.
_Avoid_: state (what the spinner says Claude is at, "still thinking")

**Activity**:
What a session is at within its status, as its illustration shows it: reading, editing, running a
command, receiving a result, asking the user, waiting for a shell, idle. Decided from its status and its last tool
call.

**Terminal**:
The console a session runs in, seen from outside: read for its spinner, typed into for the user.
A session in VS Code has none.
_Avoid_: window (Windows Terminal's, which **Open** brings forward)

**Outbox**:
What the user sends a session from its followed transcript's prompt: queued until it is typed
into the terminal, then sent until the transcript has it.
_Avoid_: queue (only the part not typed yet)

**Compaction**:
A session summing up its context to free room: manual on `/compact`, automatic otherwise.
