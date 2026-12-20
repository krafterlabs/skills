# Contributing

Changes land by pull request. Rules for humans and AI assistants are in [AGENTS.md](../AGENTS.md); [CLAUDE.md](../CLAUDE.md) adds the Claude Code specifics.

**On this page:** [Add a skill or a plugin](#add-a-skill-or-a-plugin) · [What every skill and plugin must have](#what-every-skill-and-plugin-must-have) · [Develop and test](#develop-and-test) · [Repository layout](#repository-layout) · [Design decisions](#design-decisions)

## Add a skill or a plugin

1. Create `plugins/<name>/` (kebab-case, 1 to 64 characters). Copy the layout of an existing plugin such as `plugins/krafterlabs-design`.
2. Edit `plugins/<name>/plugin.json` and write `skills/<skill>/SKILL.md`.
3. Add `evals.json` beside it with at least 5 trigger cases, 3 negative cases and 2 quality assertions.
4. Run `tools/check.sh`, then open a pull request.

To ship a change to an existing plugin, bump its `version` in `plugin.json`, run `python3 tools/sync-manifests.py` and merge. See [CI and releases](ci-and-releases.md).

## What every skill and plugin must have

A `SKILL.md` needs frontmatter with `name` (equal to its folder), `description` (40 to 1,024 characters, stating what it does and "Use when ..." triggers, no angle brackets), `license`, and `metadata.version` as semver. Its body needs a title and the sections **When to use**, **Steps** and **Output**, and must stay under 500 lines.

A `plugin.json` needs `name`, `version`, `description` (at most 300 characters), `author.name`, `license`, `homepage`, `repository`, `category` and a non-empty `keywords` list, which become the marketplace tags. Every `commands/*.md` file needs a `description`. The full rules are in [AGENTS.md](../AGENTS.md) and `.claude/rules/`, and `tools/validate.py` enforces them.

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

## Repository layout

```
plugins/<plugin>/plugin.json      canonical manifest: edit this one
plugins/<plugin>/skills/<skill>/  SKILL.md, evals.json, references/, scripts/, assets/
plugins/<plugin>/commands/        markdown slash commands, shown as /<plugin>:<command>
plugins/<plugin>/hooks/           TypeScript hooks modules and their tests
tools/                            validate.py, sync-manifests.py, check.sh, install-local.sh
tests/                            Python unittest suite for the tools and the repository
.claude/rules/  .cursor/rules/    the same authoring rules, once per assistant
.github/                          CI (including the release job) and Dependabot
docs/                             these guides and the architecture decision records
```

The `.claude-plugin/` and `.cursor-plugin/` manifests and both `marketplace.json` files are generated. Never edit them by hand; change `plugin.json` and run `python3 tools/sync-manifests.py`.

## Design decisions

- [ADR 0001](adr/0001-acp-provider-routing.md): how AI work is routed between Claude, Gemini and grok.
- [ADR 0002](adr/0002-acp-band-lives-here.md): why the band lives in this repository.
