# <img src=".claude-plugin/icon.png" alt="" width="28"> krafterlabs-core

The Krafterlabs band above the Claude Code prompt answers two questions about ACP: who needs you, and who is running?

```
◈  ! 1 needs you  ·  ● 4 running                        Details   Dashboard ↗   ✕
```

**Details** adds at most three lines, the ones that need you first:

```
◈  ! 1 needs you  ·  ● 4 running                      Details ▾   Dashboard ↗   ✕
   ! fix-ui       asks to use Bash   4m
   ● add-tests    working           12m
   ● docs         working            2m   +2 more
```

## Install

Needs the `acp` binary on your `PATH` (`~/.local/bin` is added for you).

```bash
claude plugin marketplace add krafterlabs/skills
claude plugin install krafterlabs-core@krafterlabs
```

Restart Claude Code. The [main README](../../docs/installation.md) explains every way to add the marketplace, including per project, and what to do when search finds nothing. From a local clone use `tools/install-local.sh krafterlabs-core`.

## What the band shows

| Area | Shows | Source |
|---|---|---|
| Left | The logo and the two counts, over ACP tickets and the other agent sessions ACP sees (your own chat is one) | `acp state --json` |
| Warning | At most one, after the counts: a quota within 10 points of its ceiling, else a paused queue, else a degraded ACP or a power warning | `acp quota status --json`, `acp state --json` |
| Right | **Details** (remembered), **Dashboard ↗** (`acp dashboard --ensure --open`; with an `acp` older than 0.15 it opens `http://localhost:6900` and shows a hint), **✕** hides the band | `acp dashboard`, `xdg-open` or `open` |

The band only reads. Launching, stopping and answering happen in the dashboard. On a narrow terminal it drops the quota warning first, then shortens the words.

## What the words mean

| Words | Meaning |
|---|---|
| `! N needs you` | Tickets asking for input, reported, blocked or uncertain, plus agent sessions asking for input. Failed and stale tickets do not count |
| `● N running` | Running tickets and agent sessions that are working or have no activity yet. Idle sessions do not count |
| `○ Nothing running` | Neither of the above |
| `asks to use Bash`, `asking for permission` | The agent is waiting on your permission |
| `asking?` | A guess from the terminal text, not a report from the agent |
| `report ready` | The ticket finished and waits for your review |
| `blocked`, `uncertain` | The ticket state in ACP |
| `N sessions  no activity yet` | Agent sessions that have reported nothing |
| `4m`, `2h`, `3d` | Time in that state (for a running ticket, else since it started); blank when `acp` sends none |
| `△ 5h 91%`, `△ week 92%` | Quota near or at its ceiling |
| `‖ Queue paused` | ACP is not starting queued tickets |
| `○ ACP not installed` | No `acp` binary was found |
| `○ ACP offline · last data 2m ago` | `acp` has not answered for over a minute |

With `acp` 0.44 or older the band cannot tell an idle session from a working one, so every open session counts as running, and "needs you" from an allowed tool stays until the turn ends. Upgrade `acp`, then run `acp setup -g` once.

On a narrow terminal the row drops the warning, then **Details**, then **Dashboard**.

## Commands

| Command | Effect |
|---|---|
| `/krafterlabs-core:band` | Turn the band on (same as `on`) |
| `/krafterlabs-core:band on` | Show the band |
| `/krafterlabs-core:band off` | Hide the band and make no `acp` calls (same as the ✕ button) |
| `/acp` | Open the ACP dashboard |

The choice is remembered across sessions and wins over the plugin config. The band is on by default; the `enabled` option in the plugin config changes that default.

## Behaviour

`acp` is polled every 5 seconds and the band redraws only when what it shows changes. A call that fails or takes over 1.5 seconds keeps the last values for up to a minute. A toast appears once when a ticket starts asking or becomes blocked, and when a quota reaches its ceiling. Quota warnings need an `acp` that reports `ceiling_pct`.

## Updates

- **acp:** once a day, at session start, the band runs `acp update`, which also refreshes what `acp setup -g` installed. acp checks the download against the release checksums and refuses while tickets are live. Turn it off with the plugin option `autoUpdateAcp`.
- **Plugins:** once a day, at session start, the band refreshes the `krafterlabs` marketplace and updates every krafterlabs plugin you installed, even if Claude Code's own auto-update is off. Restart Claude Code to apply. Turn it off with the plugin option `autoUpdatePlugins`.

## Update and remove

```bash
claude plugin update krafterlabs-core@krafterlabs
claude plugin uninstall krafterlabs-core@krafterlabs
```

## Development

The plugin sets `platforms: ["claude"]`, so no Cursor manifest is generated. Tests sit beside the code (`hooks/*.test.ts`, `*.test.tsx`) and run with `claude plugin test plugins/krafterlabs-core`. The band moved here from the ACP repo; see [ADR 0002](../../docs/adr/0002-acp-band-lives-here.md).
