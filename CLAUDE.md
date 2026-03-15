# CLAUDE.md

This file provides guidance to Claude Code when working with code in this repository.

## Build & Test

```bash
cargo build                    # Debug build
cargo install --path .         # Install to ~/.cargo/bin/kodama
./tests/e2e.sh                 # E2E tests (creates real tmux sessions with claude)
```

The e2e tests require `jq`, `claude`, and a running tmux server.

## Architecture

kodama is a TUI dashboard that monitors Claude Code sessions running in tmux. It polls every 2 seconds.

### Data flow

```
tmux list-panes (#{pane_pid})  ──→  PID → tmux session name
~/.claude/sessions/{PID}.json  ──→  PID → JSONL session ID + startedAt
~/.claude/projects/*/*.jsonl   ──→  session ID → tokens, model, timestamps
tmux capture-pane              ──→  tmux session → status (last line of pane)
```

### Session matching

Uses `~/.claude/sessions/{PID}.json` — the authoritative process-to-session link.

### Status detection

`pane_status()` reads the Claude Code TUI status bar:
- `esc to interrupt` → Glowing
- `Esc to cancel` → Calling
- anything else → Resting
- 0 tokens → Seed

### JSONL parsing

`parse_jsonl()` is incremental — tracks file size per session, seeks to offset on subsequent reads.

### Module roles

- **session.rs** — discovery, parsing, and status logic (core)
- **app.rs** — state container, refresh loop, key handling, JSON serialization
- **ui.rs** — ratatui rendering (list view, status dots, color coding)
- **view_ui.rs** — grove view rendering (pixel-art sprites, rooms, animations)
- **tmux.rs** — session creation, switching, name sanitization
- **model.rs** — model ID → display name/context window mapping
- **new_session.rs** — interactive two-field form for creating sessions
- **history.rs** — resume picker, session history

### Key caches

- `GIT_CACHE` (static Mutex) — git repo root + branch per CWD (30s TTL)
- `prev_sessions` — previous file sizes for incremental JSONL parsing
