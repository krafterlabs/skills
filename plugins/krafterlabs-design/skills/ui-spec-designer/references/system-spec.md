# System spec conventions (DESIGN-SYSTEM.md)
last-reviewed: 2026-12-20

Write DESIGN-SYSTEM.md as if a designer were building the Figma file and an agent had to rebuild it from the page alone. Values stay in `tokens.json`; this file carries structure and names.

## Principles
- **Light and dark are mandatory.** Every layout is designed, specified and previewed in both themes; there is no single-theme pack. Semantic variables have a Light and a Dark mode, every screen frame exists in both (`Screen/Mode/Breakpoint`), and each component's states are checked in both. The validator fails a pack whose Variables or Screens section omits either.
- **Two tiers of colour.** Primitives (`color.palette.*`, raw ramps) feed Semantic roles (`color.light.*`, `color.dark.*`). Components bind to Semantic only. Why: a rebrand or a dark mode touches one tier.
- **Collections are the unit of modes.** Primitives and Type, Space, Radius and Motion have one mode; Semantic has Light and Dark.
- **One name per thing, three spellings.** Token path `color.light.bg.base`, Figma variable `bg/base`, CSS `--color-bg-base`. State the pattern once in Naming conventions and follow it.
- **Every component has a Figma name and a code name.** `Button/Primary` is `button-primary`, the key used under `components` in DESIGN.md. The validator checks every DESIGN.md component appears as a backticked code name.

## Sections (all required, in this order)
1. **File structure**: pages (Cover, Foundations, Components, Patterns, Screens, Archive) and status labels.
2. **Variables**: collection, modes, contents, token path.
3. **Styles**: text, effect and grid styles named `Text/Body`, `Elevation/Sm`, `Grid/Desktop`.
4. **Layout grids**: frame width, columns, margin, gutter per breakpoint; spacing rhythm; auto layout rule.
5. **Naming conventions**: a table of pattern and example for tokens, variables, CSS, components, variants, booleans, layers, frames, icons; plus names to avoid.
6. **Components**: a table (Figma name, code name, status, variants) then one block each: purpose, anatomy, properties, auto layout, tokens used, states, content, accessibility, code API.
7. **Patterns and widgets**: compositions and glanceable surfaces with sizes and tap targets.
8. **Screens**: frame names `Screen/Mode/Breakpoint` and the states each must show.
9. **Handoff**: how specs and tokens stay in sync and what to update when something changes.

## Naming rules
- Components `Group/Name` in PascalCase words; code names kebab-case.
- Variant properties in Title Case with PascalCase values: `Size=Md`, `State=Hover`. Boolean properties start with `Has` or `Show`.
- State order: Default, Hover, Pressed, Focus, Disabled, Loading, Error.
- Layers name the role, not the look: `label`, `value`, `icon`. Never `Frame 12`, `blue-button` or `big-title`.
- Icons `icon/name`, one size per set.

## Per-surface additions
Dashboards add chart and tile components; mobile adds safe areas and touch targets; widgets add sizes and refresh behaviour; TUIs replace grids with character cells and key maps. Take specifics from the surface playbook.
