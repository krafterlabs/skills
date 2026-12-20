# Agent brief: Fleet Pulse
<!-- ui-spec-designer:sample -->

You are building a UI from a finished design spec. Do not redesign it. Read in this order, then build.

## Read first
1. `DESIGN.md`: intent, tokens in YAML front matter, component rules, do's and don'ts.
2. `DESIGN-SYSTEM.md`: how the system is structured like a Figma file: variable collections, styles, grids, naming, components with variants and auto-layout, patterns, widgets, screens.
3. `tokens.json`: the exact values (W3C DTCG). This is the single source of truth for colour, type, space, radius, shadow and motion, in light and dark.
4. `UX-SPEC.md`: who uses it, flows, states, layout and reflow, motion, accessibility, build options.
5. `preview.html`: open it locally to see the intended result. It is the reference for look and feel, not code to copy.

## Rules
- Use tokens, never raw values. If a value you need does not exist, propose a token; do not invent a colour.
- Implement every state in UX-SPEC.md (loading, empty, partial, stale, error, threshold) before polishing visuals.
- Support light and dark and `prefers-reduced-motion`.
- Keep it offline-capable: no remote fonts, scripts or analytics unless the product requires them and the user agrees.
- Choose libraries from UX-SPEC.md "Build notes" or a lighter equivalent; record any deviation and why.

## Locked decisions (do not change without asking)
- Bento layout with one hero tile; the mobile order in UX-SPEC.md.
- One accent colour for actions; status uses colour + icon + text.
- Tabular numerals for all changing numbers.

## Definition of done
- Matches `preview.html` at 360, 768 and 1280 px in both themes.
- Contrast pairs in `tokens.json` still pass after your build (re-compute if you touch colours).
- Keyboard-only run through the Glance, Investigate and Change range flows works with a visible focus ring.
- Report what differs from the spec and why.
