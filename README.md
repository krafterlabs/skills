# skills

Monorepo for authoring, testing, reviewing and publishing
[Agent Skills](https://agentskills.io) as plugins for Claude Code, Cursor
(Grok Build) and OpenAI.

## Layout

```
plugins/<plugin>/plugin.json          canonical manifest (edit this)
plugins/<plugin>/skills/<skill>/      SKILL.md, evals.json, references/, scripts/, assets/
templates/starter-plugin/             copy this to start a new plugin
tools/                                validate.py, sync-manifests.py, install-local.sh
docs/adr/                             architecture decision records
```

`.claude-plugin/` and `.cursor-plugin/` manifests are generated. Never edit
them by hand.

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
