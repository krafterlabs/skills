# ADR 0002: the ACP band lives in this repo

## Status
Accepted (2026-12-19)

## Context
The ACP repo shipped the `acp-band` Claude Code plugin inside its binary and installed it with `acp setup -g` (ACP ADR 0054). That tied a Claude-only UI plugin to the Go release cycle, put TypeScript in a Go-only repo and made ACP write into `~/.claude/skills`.

## Decision
`acp-band` is a plugin in `plugins/acp-band`, installed through this repo's marketplace. This repo is the one home for skills and Claude or other AI plugins. ACP no longer embeds or installs the band; the band only calls the `acp` CLI (`acp state --json`, `acp quota status --json`, `acp dashboard`), so it needs no code from ACP.

`plugin.json` gained an optional `platforms` list. The sync tool skips hosts not listed and adds `skills` to a manifest only when the plugin has a `skills/` folder, so a plugin with hooks only is valid.

## Consequences
A user who had the band from `acp setup` has a copy at `~/.claude/skills/acp-band`; the next `acp setup -g` removes it as a stale file (a copy the user edited is kept and reported as a conflict), and the user installs the plugin from here. The band must keep working with the `--json` output of the `acp` versions it supports.

## History
- 2026-12-22: ACP removed its terminal dashboard (`acp tui`). The band dropped its TUI button; `/acp` opens the web dashboard.
