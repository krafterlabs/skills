# krafterlabs-design

The `ui-spec-designer` skill for Claude Code: a local-first UI/UX designer that turns "design me X" into a **spec pack any agent can build from**, plus an offline preview.

It first asks about *what you are building* (who, the job, how you will know it works), proposes 2-3 design directions, then writes:

| File | What it is |
|---|---|
| `DESIGN.md` | [Google DESIGN.md](https://github.com/google-labs-code/design.md) format: YAML tokens plus rationale |
| `DESIGN-SYSTEM.md` | the system as a Figma file would carry it: variable collections and modes, styles, grids, naming conventions, components with variants and auto layout, patterns, widgets, screens |
| `tokens.json` | [W3C DTCG](https://www.designtokens.org/) tokens in the draft format (hex colours, string dimensions), light and dark, with declared contrast pairs |
| `UX-SPEC.md` | usage scene, jobs, flows, layout and reflow, states, motion, accessibility, build options |
| `PROMPT.md` | the entry point: read order, target-stack fill-in, locked vs free, definition of done |
| `AGENT-BRIEF.md` | the rules and locked decisions for the next agent |
| `preview.html` | one self-contained file; opens by double-click; no network |

Surfaces: dashboard, console (app shell), web app, mobile screen, home-screen widget, terminal UI, single-file artifact, landing page. It also **refactors existing UI**: it scans your code, reports what the visual system really is, and proposes a systematised version without touching your source files.

## Install

```
claude plugin marketplace add krafterlabs/skills
claude plugin install krafterlabs-design@krafterlabs
```

Run it with `/krafterlabs-design:ui-spec-designer <what to design>`, or just ask Claude to design or spec a UI. Needs Python 3.10+ for the bundled scripts; nothing else.

## Privacy and offline guarantee

- The skill makes no network calls and starts no subagents. Its scripts use only the Python standard library.
- `validate.py` fails a pack whose `preview.html` has any external URL, `<link>` or `<script src>`, `@import`, `fetch`/XHR/WebSocket or remote image.
- The one exception is the user-triggered `refresh` of the reference notes, which uses generic web searches only, never project data.
- The skill does not control Claude Code's own telemetry. Set `DISABLE_TELEMETRY`, `DISABLE_ERROR_REPORTING` and `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` in your Claude settings if you want that off too.

## Determinism

Scripts under `skills/ui-spec-designer/scripts/` do the mechanical work so the model does not have to, and print compact output; exit code 1 means fix before shipping.

| Script | Job |
|---|---|
| `scaffold.py <slug>` | creates `design/<slug>/` from the sample pack in `assets/`; never overwrites |
| `palette.py <accent-hex> --write <pack>` | generates the whole `color` group (primitives, light and dark roles) from one accent; every pair meets the validator's contrast floors |
| `scaffold.py ... --surface <s>` | records the surface in `tokens.json`; `home-widget`, `artifact` and `tui` may omit token groups that make no sense for them (`scripts/surfaces.json`) |
| `sync_design.py <pack>` | generates the `colors` and `rounded` blocks of DESIGN.md from `tokens.json`; `--check` for CI |
| `contrast.py <fg> <bg>` | WCAG ratio of two hex colours, exit 1 below `--min` (default 4.5) |
| `sync_preview.py <pack>` | generates the preview's CSS variables from `tokens.json`, byte-for-byte reproducible |
| `validate.py <pack>` | checks DTCG shape, alias resolution, light/dark parity, WCAG contrast, DESIGN.md order and references, DESIGN.md and tokens parity, offline preview, sample markers gone |
| `palette.py --theme theme.json --write <pack>` | base palette or named theme (primary, neutral, fonts); fonts become offline system stacks |
| `ship.py <pack> [--stack NAME]` | only on request: validates, then writes one reproducible zip with a manifest; leaves out a preview that inlines a large script |
| `measure/overflow.py <pack>` | optional: loads the preview at 700, 1100 and 1440 px in both themes in a local headless Chromium and reports horizontal overflow; skips when no browser |
| `audit_existing.py <dir>` | read-only summary of an existing codebase's colours, type, spacing, radii, shadows, motion |
| `audit_existing.py <dir> --detect` | one line, `mode: new` or `mode: refactor`, so the model does not guess |
| `validate.py --selftest` | proves the validator rejects 17 kinds of broken pack and accepts 2 edge cases that must stay valid |

## Cost

`model: sonnet` is set in the skill frontmatter: the work is scoped and structured. If your Claude Code version ignores that key, pick Sonnet yourself; medium effort is enough. The router loads one surface playbook per run, scripts do the mechanical work, and the interview is capped at two batches.

## Layout

```
plugin.json                          canonical manifest (edit this)
skills/ui-spec-designer/
  SKILL.md  evals.json
  assets/        a complete valid SAMPLE pack (marked as sample; the validator rejects leftovers)
  references/    interview, craft, refactor, layouts, motion-and-feel, libraries, refresh, surfaces/*
  scripts/       scaffold, surfaces.json, palette, sync_design, sync_preview, contrast, validate, audit_existing, ship
  measure/       grade.py, briefs.json, overflow.py
```

Repo-level tests for this plugin live in `tests/test_ui_spec_designer.py`.

## Validator rules worth knowing

- Contrast pairs are checked in light and dark. The minimum cannot be set below 4.5 for `text.*` or 3 for anything else, the pairs `text.primary`, `text.muted` (on `bg.base`), `accent.on` (on `accent.base`) and `focus.ring` (on `bg.base`) are required, and pairs cannot use alpha colours.
- DESIGN.md must agree with `tokens.json`: colours by name (`primary` maps to `accent.base`), `rounded` by name, and every `spacing` and `fontSize` value must exist in the tokens.
- The Motion section and `motion` front matter are optional in DESIGN.md, as in Google's alpha spec, but motion tokens (`motion.duration.*`, `motion.easing.*`) are always required in `tokens.json`.
- The extension key in `tokens.json` is `com.krafterlabs.ui-spec-designer`. Every sample file carries the marker `ui-spec-designer:sample`, which must be gone from a real pack.

## Updating the references

Manual only. Ask the skill to `refresh`: it edits references with dated entries, adds a line to the changelog below and bumps `metadata.version` and the plugin `version`. Review the diff like any other change.

## To do

- [ ] Re-run the skill on a supplied concept file and confirm the gate (questions, then directions, then scaffold) holds; needs a person to answer the interview.
- [ ] Click through the console sample's mobile drawer and `?` shortcuts list in a browser (overflow, palette, inspector, confirm and Undo are already verified).
- [ ] Make validate.py's layout warnings errors once real packs have been through them.
- [ ] Measure what the skill teaches beyond the model's own knowledge: run each eval with and without the skill, and prune lines that change nothing (keep exact keys, values and commands; drop general advice). Done once for `references/` by judgement; not yet measured.

- [ ] Run the skill end to end on a real brief per surface (dashboard, mobile, TUI, artifact) and keep one reviewed example pack per surface as a regression fixture.
- [ ] Export tokens in the stable DTCG 2025.10 object format (colour `colorSpace`/`components`, dimension `{value, unit}`) alongside the draft format.
- [ ] Add a golden-file test that regenerates `preview.html` for each fixture and compares bytes.
- [ ] Per-surface preview shells: phone and widget frames, a character-grid terminal.
- [ ] Optional DTCG export helpers (CSS file, Tailwind theme, Android XML, Swift) built from `tokens.json`.
- [ ] Optionally run Google's `@google/design.md` linter in CI against the sample pack (needs npm; keep it outside the skill, which must stay offline).
- [ ] Measure token cost per run and tighten the router if a run exceeds the budget.

## Changelog

- **0.1.0** (2026-12-20): initial release, hardened after an independent review (audit pruning and regexes, `--detect`, contrast floors and required pairs, full token parity, safe `scaffold.py --out`, reverse-DNS extension key). Router `SKILL.md`, interview bank, 7 surface playbooks, layouts, motion and feel, libraries, refresh procedure, refactor mode, sample pack, offline validator and scripts. DESIGN.md follows the Google Labs alpha format and tokens follow W3C DTCG, both checked 2026-12-20.

- **0.1.0 measurement** (2026-12-20): one Sonnet medium-effort run per brief and arm (dashboard, mobile, TUI), graded by `skills/ui-spec-designer/measure/grade.py`. Neutral checks passed: 36/36 with the skill, 29/36 without (misses: no light and dark preview in 2 packs, no reduced motion, naming and token aliasing in the TUI pack). Tokens: 312k with, 226k without (+38%). One run per cell, no browser rendering check: a signal, not proof.
- **0.1.0 scaffold** (2026-12-20): `scaffold.py --flat --out <folder>` fills an empty folder directly; the three measured with-skill agents had hand-copied `assets/` to avoid the `<slug>` subfolder.
- **0.1.0 scripts** (2026-12-20): `sync_design.py` and `contrast.py` added so DESIGN.md colours and contrast maths are generated or computed, not rewritten by the model; SKILL.md gained a scripts table and worked examples.
- **0.1.0 generality** (2026-12-20): `--surface` with per-surface optional token groups, `palette.py`, and a validator rule that DESIGN-SYSTEM.md Variables and Screens cover both Light and Dark (themes are never optional).
- **0.1.0 surface runs** (2026-12-20): web-app, home-widget, artifact and landing each run once with the skill (Sonnet, medium): all six-file packs passed `validate.py`; neutral checks 13/13, 12/13, 12/13, 13/13 (widget and artifact lack a keyword for one of empty, loading, error states, which may be legitimate for those surfaces). Agent feedback led to clearer script scope notes in SKILL.md. Previews not rendered in a browser.
- **0.1.0 re-measure** (2026-12-20): dashboard, mobile and TUI re-run with the current skill (scripts, trimmed references, `--flat`): neutral checks 13/13 each; tokens 293k (was 312k, -6%; still about +30% over the 226k no-skill baseline); tool calls 38 (was 50, -24%). One run per cell; previews not rendered in a browser, except the TUI agent's node check of the 80x24 render.

- **0.1.1 to 0.2.0** (2026-12-20, issue 14): the hard gate before scaffolding (questions and a chosen direction, even with a concept file) and a verify step at 700, 1100 and 1440 px; layouts rules for bento, sidebar, command palette, run map and persisted preferences; one recommended library set and conventions; a `console` surface with an app-shell sample; advisory layout checks and a stale-prose warning in `validate.py`, plus `measure/overflow.py` for a local headless overflow check; `palette.py --theme` for base palettes and named themes with offline font stacks; `PROMPT.md` in every pack and an on-request `ship.py` archive. Packs now have seven files. The overflow tool was tested with a fake browser only; no real browser was available when it was written.

- **0.2.3** (2026-12-20): verified the console sample and `measure/overflow.py` in a real headless Chromium: no horizontal overflow at 700, 1100 and 1440 px in both themes, palette, inspector, confirm, Undo, filter and persisted sidebar all work. The run found one bug, now fixed: the Undo toast was visible from page load because `display: flex` overrode the `hidden` attribute.

## Sources

DESIGN.md format: google-labs-code/design.md (alpha). Tokens: W3C Design Tokens Community Group format. Craft principles are restated from Anthropic's `frontend-design` skill.
