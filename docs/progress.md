# Progress

Last updated 2026-12-20. Versions are the plugin versions in `plugin.json`.

## Shipped

- **CI and releases:** the release job failed because its checkout had no git tags. It now lives in `ci.yml` behind `ci-ok`, checks out the full history, runs once per merge and no longer cancels on `master` (PR 13). Stuck releases `krafterlabs-core` 0.3.0 and `krafterlabs-design` 0.1.0 were published by it.
- **`krafterlabs-design` 0.1.1 to 0.2.3, issue 14** (the first pack passed validation but missed the product shell):
  - hard gate: product questions and a chosen direction before scaffolding, plus a verify step at 700, 1100 and 1440 px in both themes (PR 23)
  - rules in `layouts.md`: bento, sidebar, command palette, run map, persisted preferences (PR 24)
  - one recommended library set and conventions in `libraries.md` (PR 26)
  - `console` surface, playbook and app-shell sample (PR 27)
  - advisory layout checks in `validate.py` and `measure/overflow.py` (PR 28)
  - stale-prose warning (PR 29)
  - `palette.py --theme` for base palettes and named themes, with offline font stacks (PR 30)
  - `PROMPT.md` in every pack (seven files now) and `ship.py` for an on-request archive (PR 31)
  - evals, a console measurement brief, changelog (PR 32) and remaining gaps (PR 33)
  - fix: the sample's Undo toast was visible on load (PR 34)

## Verified

- `tools/check.sh` and CI on Python 3.10 and 3.13 for every change.
- Both sample previews in a real headless Chromium: no horizontal overflow at 700, 1100 and 1440 px in light and dark; `measure/overflow.py` detects a deliberately wide page. The console sample's palette, inspector, pause confirm, Undo, filter, empty state and persisted sidebar work.

## Open

- Re-run the skill on the original concept (a supervising console) and confirm it interviews and proposes directions before scaffolding. Needs a person to answer.
- Click through the mobile drawer (below 768 px) and the `?` shortcuts list in a browser.
- The other open items are the To do list in the [krafterlabs-design README](../plugins/krafterlabs-design/README.md#to-do).
