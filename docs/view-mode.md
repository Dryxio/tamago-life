# kodama grove — Spirit Grove Graphic Dashboard

## Vision

A graphical, always-on dashboard for monitoring Claude Code agents. Think forest spirits meets dev tools — each agent is a kodama living in a grove, and you're tending to them. The dashboard sits on a side monitor so you can glance over and instantly know: who's glowing, who's resting, and who's calling for attention.

```
kodama grove
```

Opens a TUI-based grove dashboard using ratatui. No browser, no web server — runs in the same terminal environment as the list view. Toggle between list and grove mode with `v`. Works alongside the existing TUI mode (`kodama` for list, `kodama grove` for grove view).

## Prior Art

**Pixel Agents** (VS Code extension by Pablo De Lucca) pioneered the concept of rendering AI coding agents as pixel-art characters in a virtual office. It uses Canvas 2D + React in a VS Code webview, reading Claude Code's JSONL files.

Key differences from kodama grove:
- Pixel Agents has unreliable status detection (JSONL heuristics that "frequently misfire")
- kodama has authoritative status via tmux pane text parsing
- Pixel Agents is VS Code-only; kodama grove is terminal-native
- kodama grove uses the forest spirit metaphor instead of office workers

## The Forest Spirit Metaphor

Each Claude Code agent is a kodama — a forest spirit you're tending. The metaphor maps naturally to agent states and creates an emotional connection that makes monitoring feel engaging rather than tedious.

| Agent State | Spirit Behavior | Visual |
|-------------|-----------------|--------|
| **Seed** | Amber seed pod with sprout | Seed wobbles, sprout emerges |
| **Glowing** | Active kodama with teal aura | White, shimmering, sparkles |
| **Resting** | Still kodama, head drooped | Grey, fireflies nearby |
| **Calling** | Rattling kodama, mouth open | White with coral pulse, alert |
| **High context** | Getting fatigued | Dimmer glow, slower movement |

The emotional hook: "are my little spirits okay?" makes you want to check on them.

## Groves

### Grouping Logic

Groves group agents by **working directory basename**. Not by git repo (too coarse for monorepos), not custom names (too much friction initially).

```
/Users/dev/repos/kodama    → grove "kodama"
/Users/dev/repos/api       → grove "api"
/Users/dev/repos/kodama    → grove "kodama" (same grove as first)
```

Multiple agents in the same CWD share a grove. Groves auto-create when a session appears and auto-destroy when the last session in that grove disappears.

### Grove Display

```
┌─ kodama (2 spirits) ───────────┐  ┌─ api (1 spirit) ────────────────┐
│                                 │  │                                  │
│   ✧        ◇                   │  │          ✧                       │
│  "refactor" "tests"            │  │        "auth-flow"               │
│                                 │  │                                  │
└─────────────────────────────────┘  └──────────────────────────────────┘
```

- Grove title = CWD basename + spirit count
- Grove border turns coral if any spirit inside is calling
- Groves arrange in a responsive grid that reflows with terminal width
- Empty groves fade out and disappear

### Future: Custom Grove Names

A config file (`~/.config/kodama/groves.toml` or similar) could map CWD patterns to custom grove names:

```toml
[groves]
"/Users/dev/repos/kodama" = "HQ"
"/Users/dev/repos/api-*" = "Backend"
```

Not in scope for Phase 1.

## Characters

### Identity

Each agent gets a deterministic character appearance based on a hash of its session ID. This means:
- The same session always looks the same across refreshes
- Different sessions are visually distinguishable
- No configuration needed

Character variation can come from: color palette, accessory, body shape, or spirit type.

### Info Display

**Always visible** (below character):
- Tmux session name (the spirit's "name")

**On hover** (floating card):
```
┌─────────────────────────┐
│ main ← feat/auth        │  ← git branch
│ Opus 4.6 · 45k / 1M     │  ← model + context
│ 2m ago                   │  ← last activity
│ ████████░░ 80%           │  ← context bar
└─────────────────────────┘
```

- Context bar color: teal (<75%) → amber (75-90%) → coral (>90%)

### Animations by State

**Seed**:
- Static seed pod that wobbles periodically
- After first activity: sprout animation, spirit emerges

**Glowing (Active)**:
- Spirit shimmers with teal aura
- Small sparkle/star particles
- Gentle floating motion

**Resting (Idle)**:
- Spirit head drooped, still
- Fireflies float nearby
- Muted/dimmed colors

**Calling (Needs Input)**:
- Spirit rattles and mouth opens
- Pulsing coral glow around spirit
- Alert bubble with "!" above head
- This is the most visually aggressive state — must be glanceable from across a room

**High Context Usage (Fatigued)**:
- Glow dims when context > 75%
- Movement slows down when context > 90%
- Combines with other states (e.g., glowing + fatigued)

## Architecture

### Overview

```
┌──────────────────────────────────────────────────┐
│                    Browser                        │
│                                                   │
│  Canvas 2D renderer                               │
│  ┌─────────┐ ┌─────────┐ ┌─────────┐            │
│  │ Grove 1  │ │ Grove 2  │ │ Grove 3  │            │
│  │ ✧  ✧    │ │   ◇     │ │ ✧ ✧  ◆  │            │
│  └─────────┘ └─────────┘ └─────────┘            │
│         ▲                                         │
│         │ SSE (Server-Sent Events, every 2s)      │
└─────────┼─────────────────────────────────────────┘
          │
┌─────────┼─────────────────────────────────────────┐
│ kodama  │  Rust backend                            │
│         │                                          │
│  ┌──────┴──────┐    ┌──────────────────┐          │
│  │ axum server  │    │ discover_sessions │          │
│  │ /            │    │ (existing logic)  │          │
│  │ /events (SSE)│◄───│                  │          │
│  └─────────────┘    └──────────────────┘          │
│                             │                      │
│              ┌──────────────┼──────────────┐       │
│              ▼              ▼              ▼       │
│         tmux panes    JSONL files    session JSON  │
└────────────────────────────────────────────────────┘
```

### Data Flow

1. `discover_sessions()` runs every 2 seconds (existing logic, unchanged)
2. Sessions are serialized to JSON (existing `--json` output format)
3. axum SSE endpoint pushes the JSON to all connected browsers
4. Browser JS groups sessions into groves by CWD basename
5. Canvas 2D renders groves, spirits, and animations

### Tech Stack

| Layer | Choice | Rationale |
|-------|--------|-----------|
| HTTP server | **axum** | Lightweight, async, already in tokio ecosystem |
| Data transport | **SSE** | Simpler than WebSocket; data flows one direction only |
| Frontend rendering | **Canvas 2D** | Proven for pixel art (Pixel Agents uses it), lightweight |
| Frontend framework | **Vanilla JS** | No build step; embed directly in binary |
| Asset embedding | **include_bytes!** / **include_str!** | Single binary distribution, no external files |
| Sprites | **PNG sprite sheets** | Standard pixel art format, embedded in binary |

### Rust Changes

```
src/
  main.rs          ← add `grove` subcommand, start server
  server.rs        ← NEW: axum routes, SSE endpoint, static file serving
  session.rs       ← unchanged
  app.rs           ← extract shared refresh logic for both modes
  ui.rs            ← unchanged (TUI mode)
  web/
    index.html     ← single-page Canvas 2D app (embedded)
    style.css      ← minimal layout styles (embedded)
    app.js         ← grove layout, spirit rendering, animations (embedded)
    sprites.png    ← sprite sheet with all spirit states (embedded)
```

### SSE Payload

The SSE endpoint sends the full session list as JSON every 2 seconds:

```json
{
  "sessions": [
    {
      "session_id": "abc123",
      "tmux_session": "refactor-auth",
      "project_name": "kodama",
      "branch": "feat/auth",
      "cwd": "/Users/dev/repos/kodama",
      "grove": "kodama",
      "status": "Glowing",
      "model_display": "Opus 4.6",
      "total_input_tokens": 45000,
      "total_output_tokens": 12000,
      "context_window": 1000000,
      "token_ratio": 0.057,
      "last_activity": "< 1m",
      "started_at": 1710000000
    }
  ]
}
```

## Interaction

### Already Implemented

- **Grove zoom**: `1-4` zooms into a grove, `Esc` zooms back out
- **Page navigation**: `h/l` (or arrow keys) to page through groves (4 per page)
- **Mode toggle**: `v` switches between list and grove mode
- **Refresh**: `r` forces a refresh

### Phase 3: Spirit Selection and Switching

When zoomed into a grove, you should be able to select individual spirits and interact with them — matching the list mode's capabilities.

**Spirit cursor** (zoomed-in grove only):
- `j/k` or arrow keys to move selection between spirits in the grove
- Visual highlight on the selected spirit (border glow or underline)
- Selected spirit shows extra detail: model, full context bar, last activity

**Switch to spirit**:
- `Enter` on a selected spirit runs `tmux switch-client -t {session}` and exits kodama (same as list mode)
- This switches the current tmux client — the user returns to kodama by switching back

**Kill spirit**:
- `x` on a selected spirit kills the tmux session (same as list mode, with confirmation)

**Create session**:
- `n` opens the new-session form (same as list mode)

## Implementation Phases

### Phase 1: Static Dashboard (done)
- `kodama grove` subcommand (TUI, not browser — pivoted from original axum/Canvas plan)
- Grove layout: 2x2 grid with pagination (`h/l`), zoom (`1-4`), `Esc` to zoom out
- Half-block pixel sprites per state (Seed=seed pod, Glowing=white shimmer, Resting=grey still, Calling=coral rattle)
- Session name, git branch, status label, context bar per spirit
- Grove grouping by full CWD path (shown with `~` prefix)
- Auto-refresh every 2 seconds, `v` toggles to list mode

### Phase 2: Animations and Polish (done)
- Tick-based animations: Glowing and Calling sprites animate (3 frames each), Resting and Seed are static
- Phase-offset per session ID so spirits in the same grove don't animate in sync
- Calling groves: border pulses coral/white, spirit label pulses
- Context bar with color coding (teal/amber/coral)
- Fatigue overlay concept (high context → visual change) — designed but not yet visible at low usage

### Phase 3: Interaction (next)
- Spirit cursor: `j/k` to select spirits within a zoomed grove
- `Enter` to switch to selected spirit's tmux session
- `x` to kill selected spirit
- `n` to create a new session from grove mode

## Design Principles

1. **Glanceable**: You should know the health of all spirits in <1 second from across a room
2. **Emotionally engaging**: The forest spirit metaphor makes monitoring feel like tending a grove, not chore work
3. **Zero config**: Works out of the box with sensible defaults (groves from CWD, spirits from session hash)
4. **Single binary**: Everything embeds in the kodama binary — no npm, no separate asset folders
5. **Additive**: This is a new mode alongside the existing TUI, not a replacement
