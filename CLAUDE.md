# CLAUDE.md

@AGENTS.md

## Claude Code specifics
- In Claude manifests and hooks reference bundled files with `${CLAUDE_PLUGIN_ROOT}`.
- Skills live at `plugins/<plugin>/skills/<skill>/SKILL.md`; never under `.claude-plugin/`.
- Run `python3 tools/validate.py` before declaring any skill work done.
