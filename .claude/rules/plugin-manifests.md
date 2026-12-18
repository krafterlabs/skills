---
description: Plugin manifest, marketplace metadata and versioning rules
paths:
  - "plugins/*/plugin.json"
  - "templates/**/plugin.json"
  - "plugins/*/commands/**"
  - "tools/sync-manifests.py"
---

# Plugin manifests and metadata

The file `plugins/<name>/plugin.json` is the single source of truth for a plugin. It must define `name`, `version`, `description`, `author.name`, `license`, `homepage`, `repository`, `category` and a non-empty `keywords` list. The version is semver, and the description stays under 300 characters because it is shown in marketplace listings. Keywords become the marketplace tags, so choose them for discovery rather than decoration.

The sync tool copies author, license, homepage, repository, keywords and category into the marketplace entry, and it leaves `category` out of the per-plugin manifest because Claude Code only reads it from the marketplace. An optional `platforms` list restricts which hosts receive a manifest, and the `skills` path is added only when the plugin actually has a `skills/` folder, so a plugin that ships only hooks is valid.

Markdown files in `commands/` define slash commands that Claude Code exposes as `/<plugin>:<command>`, and each one needs frontmatter with a `description`. This namespaced form is the only way to get a prefixed command: a command registered from a hooks module with `$.command.register` is never prefixed, and its name may contain only letters, digits, underscores and hyphens. When a command must run plugin logic, ship the markdown file and answer it from a `command.run` hook that matches the prefixed name. Document every command in the plugin's own README.

A plugin version changes whenever its behaviour does. Name a plugin so that it does not collide with an engine-reserved word: a plugin called `core` fails to load its hooks, which is why the shared plugin is `krafterlabs-core`.
