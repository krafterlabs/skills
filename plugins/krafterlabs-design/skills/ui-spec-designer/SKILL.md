---
name: ui-spec-designer
description: Interviews the user about what they are building, proposes 2-3 design directions, then writes an agent-readable UI/UX spec pack (DESIGN.md, a Figma-style DESIGN-SYSTEM.md, tokens.json in W3C DTCG, UX-SPEC.md, AGENT-BRIEF.md and an offline preview.html) for dashboards, web apps, mobile screens, home-screen widgets, terminal UIs, single-file artifacts and landing pages. Also refactors an existing UI by auditing its code and extracting its tokens. Runs fully local with no network and no subagents. Use when the user wants to design, spec, mock up, redesign or refactor a UI or UX, a layout such as bento or master-detail, a design system or design tokens, even if they never say spec.
license: MIT
model: sonnet
user-invocable: true
argument-hint: "[what to design or refactor] | refresh"
metadata:
  version: "0.2.1"
  author: krafterlabs
---

# UI spec designer

Turns a short prompt into a spec pack another agent can build from without asking questions, plus a preview that opens offline. Nothing leaves the machine: no web calls, no subagents, no installs. The only network use is the user-triggered `refresh` (see [refresh](references/refresh.md)).

A pack beats a picture because builders drift from pictures. Tokens give exact values, DESIGN.md gives the intent, DESIGN-SYSTEM.md names and structures it like a Figma file, UX-SPEC.md says how it is used and should feel, AGENT-BRIEF.md says what to read and what is locked.

## When to use
- The user asks to design, spec, mock up, plan, redesign or refactor a UI/UX: dashboard, web app, mobile screen, home-screen widget, terminal UI, single-file artifact or landing page.
- The user wants a design system, design tokens (colour, type, spacing, radius, elevation, motion, light and dark) or a layout choice such as bento, sidebar, master-detail.
- The user has an existing UI and wants it audited, systematised or cleaned up into tokens.
- The user asks to refresh this skill's reference notes (`refresh`).
- Do not use it to write production components or fix a CSS bug; it produces the spec, and another agent builds from it.

## Steps
Resolve `scripts/` and `assets/` against the directory that contains this SKILL.md (the host shows it when the skill loads) and run scripts with that path; keep the pack path `design/<slug>` relative to the user's project.

Stay cheap: load this file and one surface playbook only; scripts do the deterministic work.

1. **Mode.** Run `python3 scripts/audit_existing.py <dir> --detect` on the user's project; it prints `mode: new` or `mode: refactor`. In refactor mode run it once more with `--json`, use that summary, and read [refactor](references/refactor.md). If the result surprises you, ask in the first batch.
2. **Grill the product, not the design.** Follow Phase A of [interview](references/interview.md): what is being built, for whom, the job, the success signal, constraints, what exists. Push back once on each vague answer. Skip what the project or the prompt already answers, but a supplied concept file or brief never skips this step or the next: it answers what exists, not what the user wants. Ask at least job, audience, reference products, density, which views matter, and what data and actions exist.
3. **Propose directions.** Give 2-3 concepts, one recommended, each with a one-line idea, a small ASCII wireframe, the feel, a layout pattern from [layouts](references/layouts.md) and the main risk. Check them against [craft](references/craft.md) so they are choices for this subject, not defaults. The user picks, merges or redirects. Hard gate: do not scaffold until one direction is chosen, however rich the input. In refactor mode, one option is "keep the identity, systematise it".
4. **Fill gaps only.** Phase C of [interview](references/interview.md), only for facts the chosen direction still needs.
5. **Scaffold.** Run `python3 scripts/scaffold.py <slug> --surface <surface>` to create `design/<slug>/` from `assets/`, or `scaffold.py --flat --out <folder>` to fill an empty folder directly. It never overwrites. Replace every sample value in all seven files. Read the one matching playbook in `references/surfaces/` (dashboard, console, web-app, mobile-screen, home-widget, tui, artifact, landing). Pick libraries from [libraries](references/libraries.md) as options, each with a light alternative.
6. **Sync and validate.** After editing `tokens.json`, run `sync_design.py` (DESIGN.md colours and radii) and `sync_preview.py` (preview CSS variables) on the pack, then `validate.py`. Fix every FAIL; explain any WARN you keep. After a redesign, rewrite the prose too: the validator warns when the preview names a view that DESIGN.md, DESIGN-SYSTEM.md and UX-SPEC.md never mention.
7. **Verify before showing.** Open `preview.html` at 700, 1100 and 1440 px in both themes (a browser pane, or a headless browser if one exists; otherwise say you could not). Fix horizontal overflow, fixed widths, clipped menus and console errors first. The validator only warns about fixed widths; `python3 measure/overflow.py <pack>` measures overflow with a local Chromium when one exists (it skips and says so otherwise).
8. **Show.** Name the folder and say `preview.html` opens offline by double-click. If a browser pane exists, open it and check the console is clean.
9. **Iterate.** Repeat step 6 after every edit; `tokens.json` is edited first.
10. **Ship, only on request.** When the user says "make it shippable", fill the `PROMPT.md` target stack, run `python3 scripts/ship.py <pack> --stack <name>`, and report the archive path, its size and whether `preview.html` was included. It validates first and stops on any failure; it never uploads.

## Scripts: run them, never rewrite their work
Paths are relative to this skill's directory; `<pack>` is `design/<slug>`.

| Need | Command | Replaces hand-writing |
|---|---|---|
| New pack | `scripts/scaffold.py <slug>` or `--flat --out <folder>` | copying seven files |
| Mode of a project | `scripts/audit_existing.py <dir> --detect` (then `--json`) | scanning code |
| Colour tokens from one accent, or a base palette or named theme (`--theme theme.json`: primary, neutral, fonts) | `scripts/palette.py <accent-hex> --write <pack>` | hand-picking hex values and contrast tuning |
| DESIGN.md colours and radii | `scripts/sync_design.py <pack>` | duplicating hex values (typography, spacing, motion and components stay yours to write) |
| Preview CSS variables | `scripts/sync_preview.py <pack>` | the `:root` block |
| Is a colour pair legible | `scripts/contrast.py <fg> <bg> [--min 3]` | contrast arithmetic |
| Everything correct | `scripts/validate.py <pack>` | manual review |
| One shareable archive (only when asked to "make it shippable") | `scripts/ship.py <pack> [--stack NAME] [--out FILE]` | zipping by hand |

Two cross-file rules the validator enforces: every `components` key in DESIGN.md must appear as a backticked code name in DESIGN-SYSTEM.md, and spacing and font sizes used in DESIGN.md must exist as `space.*` and `font.size.*` tokens (add the token first). Scripts never write prose: the sample text and "Fleet Pulse" content in the body files must be replaced by you; the validator fails until the sample markers are gone. Edit the preview body, not the generated block between the `tokens:start` and `tokens:end` markers.

## Examples
Prompt: "design a dashboard for ride ops, dark and light". After the interview and a chosen direction:
```
python3 scripts/scaffold.py ride-ops --surface dashboard   # design/ride-ops/ with seven sample files
python3 scripts/palette.py "#2F5BEA" --write design/ride-ops   # colour group, light and dark, contrast-safe
# replace the remaining sample values
python3 scripts/sync_design.py design/ride-ops
python3 scripts/sync_preview.py design/ride-ops
python3 scripts/validate.py design/ride-ops   # PASS: 0 failure(s)
```
Prompt: "clean up the styling in this repo". `audit_existing.py . --detect` prints `mode: refactor (found tokens and CSS)`, so run `--json`, report what the visual system really is, then propose a systematised pack. Your source files stay untouched.
What "done" looks like for one component is in `assets/DESIGN-SYSTEM.md` (Button/Primary); for a whole pack, the sample in `assets/`.

## Output
A folder `design/<slug>/` with seven files, validated:

| File | Purpose |
|---|---|
| `PROMPT.md` | The entry point: read order, target stack fill-in, locked vs free, definition of done and report; sends the AI to AGENT-BRIEF.md |
| `DESIGN.md` | Google DESIGN.md format: YAML tokens plus rationale sections |
| `DESIGN-SYSTEM.md` | Figma-style structure: variable collections and modes, styles, grids, naming, components with variants, patterns, widgets, screens, handoff |
| `tokens.json` | W3C DTCG (draft format, hex colours) tokens: colour light and dark, type, space, radius, shadow, motion, contrast pairs |
| `UX-SPEC.md` | Usage scene, jobs, flows, layout, states, motion, accessibility, content, build notes |
| `AGENT-BRIEF.md` | Paste-able hand-off: read order, rules, locked decisions, definition of done |
| `preview.html` | One offline file with theme toggle and the core screens |

Then a short report: where the pack is, the chosen direction and why, validator result, assumptions made, open questions.

## Rules
- The validator enforces the quality floor (offline preview, light and dark with passing contrast, reduced motion, tokens matching DESIGN.md), so do not restate it in the pack; fix what it reports.
- Every layout is designed and previewed in both light and dark; there is no single-theme option.
- Use realistic content from the user's domain. Spend boldness in one place ([craft](references/craft.md)).
- Refactor mode never edits the user's source files; changing code is a separate, explicit step.

## References
Load on demand: [interview](references/interview.md), [craft](references/craft.md), [system spec](references/system-spec.md), [refactor](references/refactor.md), [layouts](references/layouts.md), [motion and feel](references/motion-and-feel.md), [libraries](references/libraries.md), [refresh](references/refresh.md), and one playbook per surface in `references/surfaces/`. Entries carry `last-reviewed`; suggest `refresh` when older than about 12 months.
