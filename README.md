<div align="center">

# Krafterlabs plugins

**A Claude Code plugin marketplace for the Krafterlabs toolchain, and the monorepo that builds it.**

[![ci](https://github.com/krafterlabs/skills/actions/workflows/ci.yml/badge.svg)](https://github.com/krafterlabs/skills/actions/workflows/ci.yml)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](https://github.com/krafterlabs/skills/blob/master/plugins/krafterlabs-core/plugin.json)
[![agent skills](https://img.shields.io/badge/Agent%20Skills-open%20standard-8A2BE2.svg)](https://agentskills.io)

[Quick start](#quick-start) · [Plugins](#plugins) · [Add the marketplace](#add-the-marketplace) · [Contribute](#add-a-skill-or-a-plugin) · [Releases](#ci-and-releases)

</div>

---

## Quick start

Two commands, in any terminal where Claude Code is installed:

```bash
claude plugin marketplace add krafterlabs/skills     # 1. add the marketplace
claude plugin install krafterlabs-core@krafterlabs   # 2. install a plugin from it
```

Restart Claude Code and the Krafterlabs band appears above your prompt. A plugin is always named `<plugin>@<marketplace>`; here the marketplace is `krafterlabs`, the name of this repository's catalogue, and the repository itself is `krafterlabs/skills`.

## Plugins

| Plugin | What you get | Install |
|---|---|---|
| **`krafterlabs-core`** | The Krafterlabs band above the prompt: running ACP agents, the two providers nearest their quota ceiling, a Dashboard link and an ACP TUI button | `claude plugin install krafterlabs-core@krafterlabs` |

### krafterlabs-core

> Needs the [`acp`](https://github.com/krafterlabs) binary on your `PATH`. On by default; polls every five seconds.

| Command | Effect |
|---|---|
| `/krafterlabs-core:band` | Turn the band on (same as `on`) |
| `/krafterlabs-core:band on` | Show the band |
| `/krafterlabs-core:band off` | Hide the band and stop polling; the choice is remembered |

The **Dashboard ↗** button opens `http://localhost:6900`, where the ACP dashboard is expected to be running. The **ACP TUI** button, and `/acp`, open the ACP terminal UI. More detail is in the plugin's [README](plugins/krafterlabs-core/README.md).

## Add the marketplace

You add the marketplace once per machine (or once per project, for a team). After that, every plugin in it can be installed by name.

### Option 1: from a terminal

```bash
claude plugin marketplace add krafterlabs/skills
claude plugin marketplace list                        # confirm "krafterlabs" is listed
claude plugin install krafterlabs-core@krafterlabs
```

`krafterlabs/skills` is the GitHub `owner/repo`. A full URL (`https://github.com/krafterlabs/skills.git`) or a local clone path works too.

### Option 2: from inside Claude Code

Type `/plugin`, open **Marketplaces**, choose **Add marketplace**, and enter `krafterlabs/skills`. Then open the **Discover** tab, search for `krafterlabs-core`, and install it. The Plugins screen only searches marketplaces you have added, so an empty result for `krafterlabs` means this step has not been done yet.

### Option 3: for a whole team

Declare the marketplace in the project so that everyone who opens it gets the same plugins:

```bash
claude plugin marketplace add krafterlabs/skills --scope project
claude plugin install krafterlabs-core@krafterlabs --scope project
```

This writes to the project's `.claude/settings.json`, which you commit. `--scope user` (the default) keeps it to you, and `--scope local` keeps it to you in this project only.

### Get updates automatically

Auto-update is a setting on your own Claude Code, per marketplace; a publisher cannot switch it on for you. Open `/plugin`, go to **Marketplaces**, select `krafterlabs` and enable **auto-update**. Claude Code then refreshes the catalogue and upgrades installed plugins when a new version is released, and asks you to run `/reload-plugins` to apply it. Without it, use the commands below.

To have it on from the start, declare the marketplace in a settings file with `autoUpdate` set. Put this in `~/.claude/settings.json` for yourself, or commit it as the project's `.claude/settings.json` so every teammate gets it (each teammate still has to trust the folder):

```json
{
  "extraKnownMarketplaces": {
    "krafterlabs": {
      "source": { "source": "github", "repo": "krafterlabs/skills" },
      "autoUpdate": true
    }
  }
}
```

Third-party marketplaces are off by default and the marketplace file itself cannot change that, so this entry is the supported way to turn it on.

### Update and remove

```bash
claude plugin marketplace update krafterlabs          # pull the latest catalogue
claude plugin update krafterlabs-core@krafterlabs     # upgrade the plugin
claude plugin uninstall krafterlabs-core@krafterlabs
claude plugin marketplace remove krafterlabs
```

<details>
<summary><b>Troubleshooting: "no results" or "plugin not found"</b></summary>

- **The marketplace is not added.** Search only covers added marketplaces. Run `claude plugin marketplace list`; if `krafterlabs` is missing, add it as above.
- **The catalogue is stale.** Run `claude plugin marketplace update krafterlabs`, then restart Claude Code.
- **You added it under an old name.** Before the rename the marketplace was called `skills`. Run `claude plugin marketplace remove skills`, then add it again.
- **Wrong spelling.** The marketplace and plugin names contain an `s`: `krafterlabs`, not `krafterlab`.
- **Looking in the wrong place.** This is a Claude Code marketplace. It does not appear on claude.ai or in Anthropic's official plugin directory, which takes submissions separately.
- **The band shows "ACP offline".** Plugin installed fine; the `acp` binary is not on your `PATH`.

</details>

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

Releases are automatic. To ship a change to a plugin, bump `version` in its `plugin.json`, run `python3 tools/sync-manifests.py` and merge. On every push to `master`, `release.yml` repeats the validator, the manifest check and the Python tests, then tags `<plugin>-v<version>` and publishes a GitHub release for any version that has no tag yet. Nobody pushes tags by hand. CI fails a pull request that changes a plugin's shipped files (not docs or tests) without raising its version, because Claude Code detects updates by that version.

Listing in Anthropic's official directory is a manual submission and is not part of CI.

## Contributing

Changes land by pull request. Rules for humans and AI assistants are in [AGENTS.md](AGENTS.md); [CLAUDE.md](CLAUDE.md) adds the Claude Code specifics. How AI work is routed between Claude, Gemini and grok is in [ADR 0001](docs/adr/0001-acp-provider-routing.md), and why the band lives here is in [ADR 0002](docs/adr/0002-acp-band-lives-here.md).
