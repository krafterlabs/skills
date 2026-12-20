# Interview: grill, propose, fill gaps

last-reviewed: 2026-12-20

Goal: understand **what is being built and why** before touching design, then offer ideas, then ask only what is still missing. Read the project and the prompt first; never ask what you can read. Put a recommended default on every question ("(Recommended)") so "you decide" is a valid answer. Max two question batches in total (AskUserQuestion, up to 4 questions each).

## Phase A: grill the product (batch 1)

Ask these, adapted to the prompt. Not design questions.

1. **What is it, in one sentence, and who uses it?** Role, context, how often, how long per session. If the answer is a feature list, ask: "what is the one thing a user must be able to do?"
2. **What job does it do, and what changes for the user if it works?** The outcome, not the screens.
3. **How will you know it works?** One measurable signal (time to find X, fewer support tickets, task completion).
4. **What exists today?** Current product, workaround, competitor, or nothing. (Triggers refactor mode when there is code.)
5. **Constraints that are not negotiable:** platform, deadline, brand, accessibility level, offline, data sensitivity, who will build it.

6. **Reference products and views (apps and dashboards):** two products to feel like, which views matter most, what data exists and which actions must really act. A concept file does not answer this.

Grill rules: one follow-up per vague answer ("faster" than what? "modern" for whom?). Name contradictions ("you want dense and calm: which wins when they conflict?"). If an answer reveals a different real problem, say so and confirm before continuing.

Restate in 4 lines (who, job, success signal, constraints) plus every assumption. Move on unless the user objects.

## Phase B: propose directions (no question batch; you present)

**Hard gate:** present directions and wait for a pick before scaffolding, even when the user supplied a detailed concept file. Patching a first guess over several rounds is the failure this prevents.

Present 2-3 concepts. Each: **name**, one-line idea, ASCII wireframe (max ~12 lines), feel (from `motion-and-feel.md` presets), layout pattern (from `layouts.md`), who it suits, main risk. Mark one "(Recommended)" and say why. Include at least one that is less obvious than the default for the subject. In refactor mode include "keep the identity, systematise it".

Before presenting, run the `craft.md` checklist; if two concepts differ only in colour, replace one.

Then ask the user to pick, merge or redirect (this uses batch 2, together with the Phase C questions).

## Phase C: fill gaps (batch 2, only what the chosen direction needs)

- **Data reality:** real example values, lengths, empty and error cases (else invent realistic ones and mark as samples).
- **Platform and density:** devices, min size (TUI: terminal size and colour depth), compact/comfortable/roomy.
- **Feel:** up to two adjectives, plus one product to emulate and one to avoid.
- **Brand:** colours, fonts, logo, existing design system.
- **Accessibility and locale:** WCAG level, languages, RTL, large text.
- **Build target:** who builds it, stack if known, dependency appetite.

Per-surface add-ons (ask at most one): dashboard: refresh cadence and alert vs explore; mobile: one-handed use, offline; widget: sizes and glance budget; tui: keybinding style, mouse; artifact: sandbox limits and size cap; landing: single goal and proof available; web-app: primary workflow and roles.

After batch 2 do not ask again; record remaining unknowns in UX-SPEC.md "Open questions" with a default.
