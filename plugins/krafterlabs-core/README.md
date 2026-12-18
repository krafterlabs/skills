# krafterlabs-core

The Krafterlabs band: a one-row band above the Claude Code prompt for the ACP control plane.

Left: running agents, counted as top-level `claude` processes from `ps` (a `claude` whose parent is another `claude` is not counted). If `ps` fails it falls back to `acp state --json` (running_agents, else running tickets plus native subagents).
Middle: the two providers closest to their `quota_ceiling_pct` (`acp quota status --json`), marked with △ near and ▲ at the ceiling; dimmed with `~` when the data is over a minute old.
Commands: `band [on|off]` (on is the default; fold collapses it to a chip) and `refresh` (poll now).
Right: a `Dashboard ↗` button (opens the ACP dashboard at http://localhost:6900; start it separately, the band only opens the link) and an `ACP TUI` button (runs `acp tui` with the terminal handed over; also `/acp`). `/core fold` collapses it to a chip.

Enabled by default. Turn it off in the plugin config (`enabled`) or with `band on|off`, which is remembered across sessions and wins over the config. Off makes no `acp` calls.
Data is polled every 5 seconds and cached; a failed or slow (over 1.5s) call keeps the last values.

## Install

Needs the `acp` binary on your `PATH` (`~/.local/bin` is added for you). From this repo's marketplace:

```
claude plugin marketplace add krafterlabs/skills
claude plugin install krafterlabs-core@krafterlabs
```

From a local clone: `tools/install-local.sh krafterlabs-core`. Update with `claude plugin update krafterlabs-core@krafterlabs`. Claude Code only: the plugin sets `platforms: ["claude"]`, so no Cursor manifest is generated.

Moved here from the ACP repo (ACP no longer installs it). The tests beside the code (`hooks/*.test.ts`, `*.test.tsx`) run with `claude plugin test`.
