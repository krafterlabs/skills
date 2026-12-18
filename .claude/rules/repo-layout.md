---
description: Repository layout, naming and the generated-file boundary
paths:
  - "**/*"
---

# Repository layout

This repository is a monorepo that authors, tests and publishes Agent Skills and Claude Code plugins through the `krafterlabs` marketplace. Everything shipped lives under `plugins/<plugin-name>/`, and each plugin directory and each skill directory is named in lowercase kebab-case of at most 64 characters, with no leading, trailing or doubled hyphens. The `name` in a manifest or in `SKILL.md` frontmatter must equal its folder name exactly, because the validator and the marketplace both resolve plugins by that name.

Component folders (`skills/`, `commands/`, `hooks/`, `rules/`) belong at the plugin root. Placing them inside `.claude-plugin/` or `.cursor-plugin/` is the most common layout mistake, and the validator rejects it. The only scaffold in the repository is `templates/starter-plugin/`; a new plugin starts as a copy of it, and no demo plugin is shipped to users.

The canonical manifest for a plugin is `plugins/<name>/plugin.json`. Everything under `.claude-plugin/` and `.cursor-plugin/`, including both `marketplace.json` files and each plugin's generated `plugin.json`, is produced by `python3 tools/sync-manifests.py`. Never edit those files by hand: change the canonical manifest, run the sync tool, and commit the regenerated output. CI runs the sync tool in check mode and fails on any drift.

Never hardcode absolute paths in committed files. Inside Claude manifests and hooks, refer to bundled files with `${CLAUDE_PLUGIN_ROOT}`; inside a skill, use paths relative to the skill root. Do not commit secrets, local settings, or generated caches.
