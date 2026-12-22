# <img src=".claude-plugin/icon.png" alt="" width="28"> krafterlabs-core

The Krafterlabs band: one row above the Claude Code prompt that shows what the ACP control plane is doing, without leaving the conversation.

```
◈  ● 1 task running · 2 sessions   ◆ claude 71%△ ▮▮▮▮▮▮░░   ✦ gemini 40% ▮▮▮░░░░░        [ ACP Dashboard ↗ ] ▾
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
| Left | The Krafterlabs logo, ACP tasks that are running, and other agent sessions ACP sees on this machine (your own chat counts as one) | `acp state --json` |
| Middle | The two providers nearest their `quota_ceiling_pct`, each with its mark (`◆` claude, `▲` grok, `✦` gemini, `■` codex, `▼` agy), a usage meter when the band is at least 90 columns wide, `△` near and `▲` at the ceiling; dimmed with `~` when the data is over a minute old | `acp quota status --json` |
| Right | **ACP Dashboard ↗** runs `acp dashboard --ensure --open`: it starts the dashboard if it is not running and opens it. With an `acp` older than 0.15 it opens `http://localhost:6900` and shows a hint | `acp dashboard`, `xdg-open` or `open` |

## Commands

| Command | Effect |
|---|---|
| `/krafterlabs-core:band` | Turn the band on (same as `on`) |
| `/krafterlabs-core:band on` | Show the band |
| `/krafterlabs-core:band off` | Hide the band and make no `acp` calls |
| `/krafterlabs-core:band fold` | Collapse the band to a one-button chip (same as the ▾ button) |
| `/acp` | Open the ACP dashboard |

The choice is remembered across sessions and wins over the plugin config. The band is on by default; the `enabled` option in the plugin config changes that default.

## Behaviour

Data is polled every 5 seconds and cached. A call that fails or takes over 1.5 seconds keeps the last values, so the band never blocks or flickers. When a provider reaches its ceiling a toast appears once.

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
