# Refreshing this skill's references

Triggered only when the user says "refresh" (or asks to update patterns/libraries). Never automatic, because automatic updates need background network access.

## Procedure (single pass, inline, no subagents)
1. Ask which area: layouts, a surface, libraries, motion, or "all stale" (entries with `last-reviewed` older than 12 months).
2. Search the web with **generic queries only** (e.g. "bento grid dashboard layout best practices", "Ratatui current version"). Never include the user's project, names, emails, paths or data in a query.
3. Prefer primary sources: official docs, specs, changelogs, platform guidelines (Material, HIG, WCAG, W3C DTCG, Google DESIGN.md spec). Check dates and versions.
4. Edit the reference file: change what is out of date, add new entries with a short rationale and a source URL, bump `last-reviewed` to today's date.
5. Add a line to the plugin README "Changelog": date, files touched, what and why.
6. Bump `metadata.version` in SKILL.md and `version` in the plugin's `plugin.json` (patch for content, minor for new surface or output change), then run `python3 tools/sync-manifests.py`.
7. Run `python3 scripts/validate.py --selftest` and report the result.

## Metadata convention
- Each reference file starts with `last-reviewed: YYYY-MM-DD`.
- Sources go in a `Sources:` list at the bottom of the entry that used them.
- Version numbers of libraries are not stored here; the builder checks them at build time.
