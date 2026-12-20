# Refactor mode (existing UI)

last-reviewed: 2026-12-20

Use when the project already has UI code, tokens or a DESIGN.md. Goal: **systematise what exists** and propose improvements, without throwing away the identity users already know.

## Procedure
1. Run `python3 scripts/audit_existing.py <project-dir> --json` once (`--detect` already told you the mode). Limits: it counts hex colours and px spacing only (no `rgb()`, `hsl()`, `oklch()`, Tailwind classes or CSS-variable resolution), so treat counts as a map, not an inventory; say so in the report. It reports distinct colours, fonts, type sizes, spacing (and values off the 4px scale), radii, shadows, motion, breakpoints, custom properties and stack hints, plus findings. Do not read source files in bulk; open at most 3 files to confirm a specific finding.
2. Summarise to the user in under 10 lines: what the system is today, where it is inconsistent (use the `findings`), what must not change (brand colour, type, signature layout).
3. Offer three options in Phase B: **A. Keep and systematise** (consolidate to tokens, no visible change), **B. Evolve** (fix hierarchy, density, states, accessibility; moderate visible change), **C. Redesign** (new direction). Recommend A or B unless the user says otherwise.
4. Build tokens from the *kept* values: round near-duplicates to the nearest used value (list the mapping in UX-SPEC.md "Build notes" as a migration table: old value, new token, files affected if known).
5. Write the pack as usual. `UX-SPEC.md` gains a **Migration** subsection under "Build notes": order of work, what is safe to automate (value replacement with tokens), what needs eyes (hierarchy, spacing rhythm).
6. In AGENT-BRIEF.md add "Do not change" items (brand, copy, behaviour) and require before/after screenshots at 360, 768 and 1280 px.

## Safety
- Refactoring the spec never edits the user's source files. Changing code is a separate, explicit step.
- If tokens already exist (tokens.json, CSS variables), keep their names where possible so diffs stay small; explain any rename.
- Accessibility fixes are allowed to change visible values (contrast); say so explicitly.
