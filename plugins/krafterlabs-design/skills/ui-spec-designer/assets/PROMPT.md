# Build prompt: Fleet Pulse
<!-- ui-spec-designer:sample -->

You are building a UI from a finished design pack. The pack is the folder this file is in. Read the files in this order; each line says what the file is for.

## Read order
1. `DESIGN.md`: intent, tokens in YAML front matter, component rules, do's and don'ts.
2. `DESIGN-SYSTEM.md`: variable collections, styles, grids, naming, components with variants, patterns, screens.
3. `tokens.json`: the exact values (W3C DTCG) in light and dark. The single source of truth.
4. `UX-SPEC.md`: who uses it, flows, states, layout and reflow, motion, accessibility, build notes.
5. `preview.html`: the intended look and feel, when present. A reference, not code to copy.
6. `AGENT-BRIEF.md`: the rules, locked decisions and definition of done. Read it last and follow it.

## Target stack (fill in before pasting)
- framework: React with Vite
- language: TypeScript
- styling: CSS variables generated from `tokens.json`
- component library: native elements with ARIA patterns
- state: local component state

How each choice maps onto the pack:
- Tokens become CSS variables or the framework's theme object, one to one, with light and dark as modes. Never hard-code a value.
- Components in `DESIGN-SYSTEM.md` map to the framework's primitives, keeping their names, variants and states.
- Any graph or table library comes from the options in the skill's `references/libraries.md`; pick the light option when in doubt and record the choice.

## Locked and free
- Locked: tokens, component names and variants, states, layout order, accessibility rules, anything `AGENT-BRIEF.md` marks locked.
- Free: file structure, state management, routing, build tooling, and library choice within UX-SPEC.md "Build notes".

## Definition of done and report
- Done means everything in `AGENT-BRIEF.md` "Definition of done" holds in the chosen stack.
- Report back: where the build differs from the spec and why, and every data field the UI needs that has no source yet.

Next: open `AGENT-BRIEF.md` for the rules.
