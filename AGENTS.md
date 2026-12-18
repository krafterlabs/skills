# AGENTS.md — rules for every AI session in this repo

This monorepo authors, tests, reviews and publishes Agent Skills as plugins for
Claude Code, Cursor (Grok Build) and OpenAI. These rules are non-negotiable.

## Open standard
- All skills follow the Agent Skills specification (https://agentskills.io).

## Naming
- Plugin and skill directories use `kebab-case`: 1-64 chars, lowercase
  alphanumeric plus hyphens, no leading/trailing or consecutive hyphens.
- The `name` in `SKILL.md` frontmatter MUST equal its parent folder name.

## SKILL.md frontmatter
- YAML frontmatter with `name` and `description`.
- `description`: max 1,024 chars, NO `<` or `>`, and must state both what the
  skill does and explicit trigger conditions ("Use when ...").

## Progressive disclosure
- Keep `SKILL.md` under 500 lines.
- Deep docs go in `references/`, executable helpers in `scripts/`, static
  templates in `assets/`.
- Use relative paths from the skill root (or `${CLAUDE_PLUGIN_ROOT}` in Claude
  manifests). Never hardcode absolute paths.

## Plugin layout
- Component folders (`skills/`, `commands/`, `rules/`, `hooks/`) live at the
  plugin root `plugins/<plugin-name>/`, NEVER inside `.claude-plugin/` or
  `.cursor-plugin/`.

## Single source of truth
- Edit `plugins/<plugin-name>/plugin.json` (canonical; supports
  `extensions.com.openai`).
- NEVER hand-edit `.claude-plugin/marketplace.json`, `.cursor-plugin/marketplace.json`,
  or `plugins/*/.claude-plugin/plugin.json` / `plugins/*/.cursor-plugin/plugin.json`.
  Regenerate with `python3 tools/sync-manifests.py`.

## Mandatory evals
- Every skill has `evals.json` with >= 5 positive trigger cases, >= 3 negative
  (do-not-trigger) cases, and >= 2 output quality assertions.

## Verification gate
- Before finishing any task that adds or modifies a skill, run
  `python3 tools/validate.py` and fix all errors. Also run
  `python3 tools/sync-manifests.py --check`.

## evals.json schema
```json
{
  "skill": "<skill-name>",
  "trigger_cases":     [{"prompt": "...", "should_trigger": true}],
  "negative_cases":    [{"prompt": "...", "should_trigger": false}],
  "quality_assertions":[{"prompt": "...", "assertion": "..."}]
}
```
