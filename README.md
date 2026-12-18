# Krafterlabs skills

The Krafterlabs plugin marketplace for [Claude Code](https://claude.com/claude-code), plus the monorepo that authors, tests and publishes the plugins in it. Skills follow the open [Agent Skills](https://agentskills.io) standard.

## Install

Add the marketplace once, then install any plugin from it:

```
claude plugin marketplace add krafterlabs/skills
claude plugin install krafterlabs-core@krafterlabs
```

Update with `claude plugin update krafterlabs-core@krafterlabs`. A plugin is always named `<plugin>@krafterlabs`, where the part after the `@` is the marketplace.

## Plugins

| Plugin | What it does | Host |
|---|---|---|
| `krafterlabs-core` | The Krafterlabs band above the Claude Code prompt: running ACP agents, the two providers nearest their quota ceiling, a Dashboard link and an ACP TUI button | Claude Code |

### krafterlabs-core

The band needs the [`acp`](https://github.com/krafterlabs) binary on your `PATH`. It is on by default and polls every five seconds.

| Command | Effect |
|---|---|
| `/krafterlabs-core:band` | Turn the band on (same as `on`) |
| `/krafterlabs-core:band on` | Show the band |
| `/krafterlabs-core:band off` | Hide the band and stop polling; the choice is remembered |

The **Dashboard ↗** button opens `http://localhost:6900`, where the ACP dashboard is expected to be running. The **ACP TUI** button, and `/acp`, open the ACP terminal UI. The plugin's own [README](plugins/krafterlabs-core/README.md) has the details.

## Repository layout

```
plugins/<plugin>/plugin.json      canonical manifest: edit this one
plugins/<plugin>/skills/<skill>/  SKILL.md, evals.json, references/, scripts/, assets/
plugins/<plugin>/commands/        markdown slash commands, shown as /<plugin>:<command>
plugins/<plugin>/hooks/           TypeScript hooks modules and their tests
templates/starter-plugin/         the one scaffold: copy it to start a plugin
tools/                            validate.py, sync-manifests.py, check.sh, install-local.sh
tests/                            Python unittest suite for the tools and the repository
.claude/rules/  .cursor/rules/    the same authoring rules, once per assistant
.github/                          CI, release workflow and Dependabot
docs/adr/                         architecture decision records
```

The `.claude-plugin/` and `.cursor-plugin/` manifests and both `marketplace.json` files are generated. Never edit them by hand; change `plugin.json` and run `python3 tools/sync-manifests.py`.

## Add a skill or a plugin

1. Copy `templates/starter-plugin` to `plugins/<name>` (kebab-case, 1 to 64 characters).
2. Edit `plugins/<name>/plugin.json` and write `skills/<skill>/SKILL.md`.
3. Add `evals.json` beside it with at least 5 trigger cases, 3 negative cases and 2 quality assertions.
4. Run `tools/check.sh`, then open a pull request.

### What every skill and plugin must have

A `SKILL.md` needs frontmatter with `name` (equal to its folder), `description` (40 to 1,024 characters, stating what it does and "Use when ..." triggers, no angle brackets), `license`, and `metadata.version` as semver. Its body needs a title and the sections **When to use**, **Steps** and **Output**, and must stay under 500 lines.

A `plugin.json` needs `name`, `version`, `description` (at most 300 characters), `author.name`, `license`, `homepage`, `repository`, `category` and a non-empty `keywords` list, which become the marketplace tags. Every `commands/*.md` file needs a `description`. The full rules are in [AGENTS.md](AGENTS.md) and `.claude/rules/`, and `tools/validate.py` enforces them.

## Develop and test

```
tools/check.sh                                        # everything CI runs
python3 tools/validate.py                             # skill and plugin rules
python3 tools/sync-manifests.py --check               # generated manifests are current
python3 -m unittest discover -s tests -t . -v         # Python test suite
claude plugin validate .                              # marketplace and hooks, as the engine reads them
claude plugin test plugins/krafterlabs-core           # hooks tests
```

The Python tools use only the standard library. `tools/install-local.sh <plugin>` installs a plugin from your working copy into Claude Code and Cursor.

## CI and releases

Pull requests run `ci.yml`: Python checks on 3.10 and 3.13, and the plugin job (Claude Code CLI pinned and cached) whenever plugins, tools or workflows changed. The `ci-ok` job summarises them and is the single required check on `master`, which also needs one approval; the `approve` job supplies it for same-repo pull requests once `ci-ok` passes. Concurrent pushes cancel earlier runs, and Dependabot keeps the actions up to date.

Merging to `master` publishes a change to everyone who added the marketplace. To cut a release, bump `version` in the plugin's `plugin.json`, run `python3 tools/sync-manifests.py`, merge, then push a per-plugin tag:

```
git tag krafterlabs-core-v0.2.0 && git push origin krafterlabs-core-v0.2.0
```

`release.yml` re-runs the checks, confirms the tag matches that plugin's version, and creates the GitHub release. Listing in Anthropic's official directory is a manual submission and is not part of CI.

## Contributing

Changes land by pull request. Rules for humans and AI assistants are in [AGENTS.md](AGENTS.md); [CLAUDE.md](CLAUDE.md) adds the Claude Code specifics. How AI work is routed between Claude, Gemini and grok is in [ADR 0001](docs/adr/0001-acp-provider-routing.md), and why the band lives here is in [ADR 0002](docs/adr/0002-acp-band-lives-here.md).
