# kodama

Forest spirits for your Claude Code sessions.

In Japanese folklore, kodama are the spirits that inhabit old-growth trees. When the forest is healthy, the kodama thrive. When something needs attention, they rattle.

kodama turns your tmux-managed Claude Code agents into a grove of forest spirits. Glance at the grove and know instantly: which spirits are glowing with activity, which are resting, and which are calling for your attention.

## Grove View

Launch the visual dashboard where each agent lives as a spirit in a grove.

```
kodama grove
```

Spirits are rendered as pixel art using half-block characters. Glowing and Calling spirits animate; Resting and Seed spirits stay still.

| State | Spirit | Appearance |
|-------|--------|------------|
| **Glowing** | Active kodama with teal aura | White, shimmering |
| **Calling** | Rattling kodama, mouth open | White with coral pulse |
| **Resting** | Still kodama, head drooped | Grey, fireflies nearby |
| **Seed** | Amber seed pod with sprout | Warm amber |

- **Groves** group spirits by working directory (2x2 grid, paginated)
- **Zoom** into a grove with `1`-`4`, page with `j`/`k`
- **Context bar** per spirit with teal/amber/coral coloring

## List View

```
┌─ kodama — spirit grove ──────────────────────────────────────────────────────────────────────────────┐
│  #  Spirit           Git(Project::Branch)   Directory          Status    Model       Context  Last    │
│  1  api-refactor     myapp::feat/auth       ~/repos/myapp      ● Calling Opus 4.6    45k/1M   2m ago │
│  2  debug-pipeline   infra::main            ~/repos/infra      ● Glowing Sonnet 4.6  12k/200k < 1m   │
│  3  write-tests      myapp::feat/auth       ~/repos/myapp      ● Glowing Haiku 4.5   8k/200k  < 1m   │
│  4  code-review      webapp::pr-452         ~/repos/webapp     ● Resting Sonnet 4.6  90k/200k 5m ago │
│  5  new-session      dotfiles::main         ~/repos/dotfiles   ● Seed    —           —        —      │
└──────────────────────────────────────────────────────────────────────────────────────────────────────┘
j/k navigate  Enter switch  v grove  r refresh  q quit
```

- **Calling** rows are highlighted — these spirits need your approval
- **Glowing** spirits are actively streaming or running tools
- **Resting** spirits are done and waiting for your next prompt
- **Seed** spirits haven't had any interaction yet

## How it works

kodama is built around **tmux**. Each Claude Code instance runs in its own tmux session.

**Status detection** inspects the Claude Code TUI status bar at the bottom of each tmux pane:

| Status bar text | Spirit state |
|---|---|
| `esc to interrupt` | **Glowing** — streaming response or running a tool |
| `Esc to cancel` | **Calling** — permission prompt, waiting for you |
| anything else | **Resting** — waiting for your next prompt |
| *(0 tokens)* | **Seed** — no interaction yet |

**Session matching** uses `~/.claude/sessions/{PID}.json` files that Claude Code writes, linking each process to its session ID.

## Install

```bash
cargo install --path .
```

Requires tmux and [Claude Code](https://claude.ai/claude-code).

## Usage

```bash
kodama                                  # List dashboard
kodama grove                            # Grove visual dashboard
kodama view                             # Grove visual dashboard (alias)
kodama --json                           # JSON output (for scripting)
kodama launch                           # Create a new claude session
kodama new                              # Interactive new session form
kodama resume                           # Interactive resume picker
kodama next                             # Jump to the next spirit calling for input
kodama --resume <session-id>            # Resume a session in a new tmux session
kodama --resume <session-id> --name foo # Resume with a custom tmux session name
```

### Keybindings — List View

| Key | Action |
|---|---|
| `j` / `k` | Navigate spirits |
| `Enter` | Switch to selected tmux session |
| `x` | Kill selected spirit |
| `v` | Switch to grove view |
| `r` | Force refresh |
| `q` / `Esc` | Quit |

### Keybindings — Grove View

| Key | Action |
|---|---|
| `1`-`4` | Zoom into grove |
| `j` / `k` | Previous / next page |
| `h` / `l` | Select spirit (when zoomed) |
| `Enter` | Switch to selected spirit (when zoomed) |
| `x` | Kill selected spirit (when zoomed) |
| `n` | New session in grove (when zoomed) |
| `Esc` | Zoom out (or quit) |
| `v` | Switch to list view |
| `r` | Force refresh |
| `q` | Quit |

## tmux config

```bash
# Add to your ~/.tmux.conf
bind g display-popup -E -w 80% -h 60% "kodama"        # prefix + g → dashboard
bind n display-popup -E -w 80% -h 60% "kodama new"    # prefix + n → new session
bind r display-popup -E -w 80% -h 60% "kodama resume" # prefix + r → resume picker
bind i run-shell "kodama next"                         # prefix + i → jump to next calling spirit
bind X confirm-before -p "Kill session #S? (y/n)" kill-session
```

## Features

- **Live status** — polls every 2s, incremental JSONL parsing
- **Grove view** — pixel-art spirits with animations, groves, and context bars
- **Git-aware** — shows repo name and branch per spirit
- **Context tracking** — token usage shown as used/available (e.g. 45k/1M)
- **Model display** — shows which Claude model and effort level
- **Resume picker** — scan past sessions, awaken any with `Enter`
- **Multi-session** — handles multiple sessions in the same repo without conflicts
- **JSON mode** — `kodama --json` for scripting and automation

## License

MIT
