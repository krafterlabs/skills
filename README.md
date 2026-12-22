<div align="center">

<img src="plugins/krafterlabs-core/.claude-plugin/icon.png" alt="Krafterlabs logo" width="96">

# Krafterlabs plugins

**A Claude Code plugin marketplace for the Krafterlabs toolchain.**

[![ci](https://github.com/krafterlabs/skills/actions/workflows/ci.yml/badge.svg)](https://github.com/krafterlabs/skills/actions/workflows/ci.yml)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](plugins/krafterlabs-core/plugin.json)
[![python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB.svg)](docs/contributing.md)
[![agent skills](https://img.shields.io/badge/Agent%20Skills-open%20standard-8A2BE2.svg)](https://agentskills.io)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](docs/contributing.md)

[Install](#install) · [Plugins](#plugins) · [Contribute](#contribute) · [Docs](#docs)

</div>

---

## Install

Two commands, in any terminal where Claude Code is installed:

```bash
claude plugin marketplace add krafterlabs/skills     # add the marketplace once
claude plugin install krafterlabs-core@krafterlabs   # install any plugin from it
```

Restart Claude Code. A plugin is always named `<plugin>@krafterlabs`. Adding it inside Claude Code, per project for a team, auto-update and troubleshooting are in [docs/installation.md](docs/installation.md).

## Plugins

| Plugin | What you get | Install |
|---|---|---|
| `krafterlabs-core` | The Krafterlabs band above the prompt: running ACP agents, providers nearest their quota, a Dashboard button. Needs the `acp` binary. [README](plugins/krafterlabs-core/README.md) | `claude plugin install krafterlabs-core@krafterlabs` |
| `krafterlabs-design` | `ui-spec-designer`: a local-first UI/UX designer that asks what you are building, proposes directions, then writes a spec pack (DESIGN.md, a Figma-style DESIGN-SYSTEM.md, DTCG tokens, UX spec, agent brief, offline preview). [README](plugins/krafterlabs-design/README.md) | `claude plugin install krafterlabs-design@krafterlabs` |
| `acp` | `acp-orchestrator` and `acp-worker`: delegate ACP work or do a ticket. [README](plugins/acp/README.md) | `claude plugin install acp@krafterlabs` |

## Contribute

1. Create `plugins/<name>/` by copying the layout of an existing plugin.
2. Edit its `plugin.json` and write `skills/<skill>/SKILL.md` with an `evals.json` beside it.
3. Run `tools/check.sh` (the same checks CI runs).
4. Open a pull request. Generated manifests are never edited by hand; run `python3 tools/sync-manifests.py`.

Full rules: [docs/contributing.md](docs/contributing.md) and [AGENTS.md](AGENTS.md).

## Docs

| Guide | Read it to |
|---|---|
| [Installation](docs/installation.md) | add the marketplace, enable auto-update, update, remove, troubleshoot |
| [Contributing](docs/contributing.md) | add a skill or plugin, what the validator requires, run the checks |
| [CI and releases](docs/ci-and-releases.md) | the required check and how versions become releases |
| [Architecture decisions](docs/adr/) | why the repository is shaped this way |
