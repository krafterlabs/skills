# skills

Monorepo for authoring, testing, reviewing and publishing
[Agent Skills](https://agentskills.io) as plugins for Claude Code, Cursor
(Grok Build) and OpenAI.

## Layout

```
plugins/<plugin>/plugin.json          canonical manifest (edit this; optional `platforms` limits which hosts get a manifest)
plugins/<plugin>/skills/<skill>/      SKILL.md, evals.json, references/, scripts/, assets/
templates/starter-plugin/             copy this to start a new plugin
tools/                                validate.py, sync-manifests.py, install-local.sh
docs/adr/                             architecture decision records
```

`.claude-plugin/` and `.cursor-plugin/` manifests are generated. Never edit
them by hand.

## Plugins

| Plugin | What it is | Host |
|---|---|---|
| `starter-plugin` | Template with an evaluated example skill | Claude Code, Cursor |
| `krafterlabs-core` | A band above the Claude Code prompt that shows ACP agents and quota (moved from the ACP repo) | Claude Code |

Install one: `claude plugin marketplace add krafterlabs/skills`, then `claude plugin install <plugin>@krafterlabs` (for example `krafterlabs-core@krafterlabs`, then `/krafterlabs-core:band [on|off]`).

## Add a skill

1. Copy `templates/starter-plugin` to `plugins/<name>` (kebab-case).
2. Edit `plugins/<name>/plugin.json` and write `skills/<skill>/SKILL.md`.
3. Add `evals.json` with at least 5 trigger cases, 3 negative cases and 2
   quality assertions.
4. Run the checks below, then open a pull request.

## Checks

```
python3 tools/validate.py
python3 tools/sync-manifests.py --check   # drop --check to regenerate manifests
```

CI runs both on every pull request. `tools/install-local.sh <plugin>` installs a
plugin locally for Claude Code and Cursor.

## Contributing

`master` is protected: changes land by pull request with one approval and a
passing `ci-ok` check. Rules for humans and AI agents are in
[AGENTS.md](AGENTS.md). How AI work is routed between Claude, Gemini and grok is
in [ADR 0001](docs/adr/0001-acp-provider-routing.md).

## Publishing

This repo is the Krafterlabs marketplace (`.claude-plugin/marketplace.json`, name `krafterlabs`). Merging to `master` makes changes available to anyone who ran `claude plugin marketplace add krafterlabs/skills`; they pick them up with `claude plugin update`. To cut a release, bump `version` in each changed `plugins/<plugin>/plugin.json`, run `python3 tools/sync-manifests.py`, merge, then push a per-plugin tag (`git tag krafterlabs-core-v0.2.0 && git push origin krafterlabs-core-v0.2.0`); `release.yml` validates and creates the GitHub release. Listing in Anthropic's official directory is a manual submission form and cannot be done from CI.
