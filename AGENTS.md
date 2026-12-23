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
- YAML frontmatter with `name`, `description`, `license` and a `metadata:` map
  holding a semver `version` (`metadata:` / `  version: "0.1.0"`). Bump
  `metadata.version` whenever the skill changes.
- `description`: 40-1,024 chars, NO `<` or `>`, and must state both what the
  skill does and explicit trigger conditions ("Use when ...").

## SKILL.md body
- A top-level `# Title`, then these `##` sections: `When to use`, `Steps`,
  `Output`. Add more sections as needed.
- Hard cap of 500 lines (see Progressive disclosure).

## Plugin metadata (`plugins/<name>/plugin.json`)
- Required: `name` (= folder), `version` (semver), `description` (max 300
  chars), `author.name`, `license`, `homepage`, `repository`, `category` and a
  non-empty `keywords` list. Keywords become marketplace tags; author,
  license, homepage, repository, keywords and category are copied into the
  marketplace entry by `tools/sync-manifests.py`.
- A plugin `commands/*.md` file needs YAML frontmatter with a `description`.
  Commands show as `/<plugin>:<command>`.
- Bump `version` when a plugin changes and merge it. The `release` job in `ci.yml` then tags
  `<plugin>-vX.Y.Z` and publishes the GitHub release automatically; never push
  release tags by hand. CI fails a PR that changes a plugin's shipped files
  without raising its version.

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

## CI and releases
- Releases are a job in `ci.yml` (after `ci-ok`, on pushes to `master`); there is no `release.yml`. It needs `fetch-depth: 0` because `tools/release.py pending` reads git tags.
- Edits under `.github/workflows/` need a token with the `workflow` scope to push.

## Verification
- A passing validator is not proof that a UI works. For any change to a preview or sample page, open it in a browser at 700, 1100 and 1440 px in both themes (`measure/overflow.py` does the overflow part); say so when you could not.
- Scripts in a skill's `scripts/` start no processes and use no network (a test enforces it); optional tooling that needs a browser lives in `measure/`.
- A design pack has seven files, `PROMPT.md` first; `validate.py` requires it.

## Mandatory evals
- Every skill has `evals.json` with >= 5 positive trigger cases, >= 3 negative
  (do-not-trigger) cases, and >= 2 output quality assertions.

## Tests and rules
- The Python suite in `tests/` (stdlib `unittest`) covers the tools and the repo. Run `python3 -m unittest discover -s tests -t . -v`; adding a rule, plugin or workflow needs a test.
- Authoring rules exist twice, in `.claude/rules/*.md` and `.cursor/rules/*.mdc`, with identical prose bodies (a test enforces this). Edit both together.
- `plugins/` ships only real plugins; there is no template or starter kit, copy an existing plugin.

## Verification gate
- Before finishing any task that adds or modifies a skill, run
  `python3 tools/validate.py` and fix all errors. Also run
  `python3 tools/sync-manifests.py --check` and the test suite (`tools/check.sh` does all three).

## evals.json schema
```json
{
  "skill": "<skill-name>",
  "trigger_cases":     [{"prompt": "...", "should_trigger": true}],
  "negative_cases":    [{"prompt": "...", "should_trigger": false}],
  "quality_assertions":[{"prompt": "...", "assertion": "..."}]
}
```

## Shared rules

Shared across the organisation. Where one disagrees with a rule specific to this repository, the repository rule wins. In particular: the authoring rules above.

- `.claude/rules/diagrams.md`: draw.io, in `docs/diagrams/`
- `.claude/rules/documentation.md`: where docs and decisions live
- `.claude/rules/engineering.md`: design, dependencies, tests
- `.claude/rules/git.md`: branches, commits, merging
- `.claude/rules/pull-requests.md`: what a PR description says
- `.claude/rules/security.md`: no secrets, least privilege
- `.claude/rules/work-tracking.md`: every change has a ticket
- `.claude/rules/writing.md`: crisp writing
