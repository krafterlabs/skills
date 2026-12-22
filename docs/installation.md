# Installation

You add the marketplace once per machine (or once per project, for a team). After that, every plugin in it can be installed by name. A plugin is always named `<plugin>@<marketplace>`; here the marketplace is `krafterlabs`, the name of this repository's catalogue, and the repository itself is `krafterlabs/skills`.

**On this page:** [From a terminal](#option-1-from-a-terminal) · [From inside Claude Code](#option-2-from-inside-claude-code) · [For a whole team](#option-3-for-a-whole-team) · [Automatic updates](#get-updates-automatically) · [Update and remove](#update-and-remove) · [Troubleshooting](#troubleshooting)

## Option 1: from a terminal

```bash
claude plugin marketplace add krafterlabs/skills
claude plugin marketplace list                        # confirm "krafterlabs" is listed
claude plugin install krafterlabs-core@krafterlabs
```

`krafterlabs/skills` is the GitHub `owner/repo`. A full URL (`https://github.com/krafterlabs/skills.git`) or a local clone path works too.

## Option 2: from inside Claude Code

Type `/plugin`, open **Marketplaces**, choose **Add marketplace**, and enter `krafterlabs/skills`. Then open the **Discover** tab, search for `krafterlabs-core`, and install it. The Plugins screen only searches marketplaces you have added, so an empty result for `krafterlabs` means this step has not been done yet.

## Option 3: for a whole team

Declare the marketplace in the project so that everyone who opens it gets the same plugins:

```bash
claude plugin marketplace add krafterlabs/skills --scope project
claude plugin install krafterlabs-core@krafterlabs --scope project
```

This writes to the project's `.claude/settings.json`, which you commit. `--scope user` (the default) keeps it to you, and `--scope local` keeps it to you in this project only.

## Get updates automatically

Auto-update is a setting on your own Claude Code, per marketplace; a publisher cannot switch it on for you. If you install `krafterlabs-core`, it also updates your krafterlabs plugins once a day by itself (its option `autoUpdatePlugins` turns that off). Otherwise, open `/plugin`, go to **Marketplaces**, select `krafterlabs` and enable **auto-update**. Claude Code then refreshes the catalogue and upgrades installed plugins when a new version is released, and asks you to run `/reload-plugins` to apply it. Without it, use the commands below.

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

## Update and remove

```bash
claude plugin marketplace update krafterlabs          # pull the latest catalogue
claude plugin update krafterlabs-core@krafterlabs     # upgrade the plugin
claude plugin uninstall krafterlabs-core@krafterlabs
claude plugin marketplace remove krafterlabs
```

## Troubleshooting

**"No results" or "plugin not found"**

- **The marketplace is not added.** Search only covers added marketplaces. Run `claude plugin marketplace list`; if `krafterlabs` is missing, add it as above.
- **The catalogue is stale.** Run `claude plugin marketplace update krafterlabs`, then restart Claude Code.
- **You added it under an old name.** Before the rename the marketplace was called `skills`. Run `claude plugin marketplace remove skills`, then add it again.
- **Wrong spelling.** The marketplace and plugin names contain an `s`: `krafterlabs`, not `krafterlab`.
- **Looking in the wrong place.** This is a Claude Code marketplace. It does not appear on claude.ai or in Anthropic's official plugin directory, which takes submissions separately.

**Plugin-specific**

- **The band shows "ACP offline".** The plugin installed fine; the `acp` binary is not on your `PATH`.
