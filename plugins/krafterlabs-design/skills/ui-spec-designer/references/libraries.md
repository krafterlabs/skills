# Build options (libraries and approaches)

last-reviewed: 2026-12-20. Versions are intentionally omitted: the builder must check the current stable version and licence at build time. Always list a **light option** (no dependency) beside the usual one, and record the choice in UX-SPEC.md "Build notes" as an option, not a mandate.

## Recommended default set (consoles and apps)
When the user has no stack, offer this one consistent set, each with its light option, so the spec does not mix libraries. Pick by the project's framework and size, not by habit: Next.js only for a hosted app, `cmdk` and shadcn/ui only in React, Cytoscape.js when the run map must work in any framework or open from `file://`, React Flow only in a React-only app, TanStack Table when you need sort, filter and virtualisation. Check the current version and licence at build time and never make a library a requirement of the spec. Keep the viewport and the card renderer separate so the library can be swapped, and keep layout a pure function with tests.

| Need | Recommended | Light option |
|---|---|---|
| App framework | Vite + React + TypeScript (Next.js for a hosted app) | server-rendered HTML + vanilla JS |
| Components | shadcn/ui on Radix primitives (Sidebar, Dialog, AlertDialog, DropdownMenu, Tabs, Tooltip) | native elements and ARIA patterns |
| Command palette | `cmdk` (shadcn Command) on `Cmd+K` / `Ctrl+K` | a small dialog with a combobox and listbox |
| Tables | TanStack Table | native `table` with `aria-sort` |
| Run map (graph + time) | Cytoscape.js (framework-agnostic, MIT) behind a small module, HTML cards, layout as a pure tested function, built with Vite library mode to one script that works from `file://`; React Flow (`@xyflow/react`) with ELK or dagre if React-only (React Flow does not lay nodes out) | absolutely positioned cards with hand-written pan and zoom, up to about 50 nodes |
| Tokens | W3C DTCG `tokens.json` through Style Dictionary; modes live on the semantic layer | a script that emits CSS variables |
| Icons | Lucide, or an inline SVG sprite | inline SVG |
| Checks | axe-core, Playwright screenshots at 700 / 1100 / 1440 px in both themes, a keyboard pass | the same, by hand |

## Conventions (put in UX-SPEC.md Build notes)
- Tokens are the only source of colour, space, radius and type. Components bind to the semantic layer, never primitives. Every token used must exist: an undefined one silently invalidates the whole declaration.
- State is always icon, word and colour; providers by glyph and name.
- One filter, sort and group state for every data view.
- Hard-to-undo actions (pause, close) ask first and say what has happened so far; other actions act at once and offer Undo.
- Every palette item shows its shortcut; `?` lists them; only `Cmd+K` works while typing.
- Layout comes from container queries and `clamp()`. Graphs keep their natural size and scroll; fit once, on request.
- Name CSS classes with a component prefix and grep for a name before adding one. Check at 700, 1100 and 1440 px in both themes and run the page, not only the validator.

## Web UI
| Need | Usual option | Light option | Pick when |
|---|---|---|---|
| Components (accessible primitives) | Radix UI / React Aria (headless) | native HTML elements + `<dialog>`, `<details>`, `popover` | headless when you need menus, comboboxes, dialogs with complex focus handling |
| Styled component kit | shadcn/ui (copy-in, Tailwind) | plain CSS from tokens | team already on React + Tailwind |
| Styling | Tailwind CSS (map theme to tokens) | CSS custom properties generated from tokens.json | tokens are the contract either way |
| Framework | React, Vue, Svelte, Solid | server-rendered HTML + a little vanilla JS | choose by team; spec stays framework-agnostic |
| Icons | Lucide, Phosphor, Material Symbols | inline SVG sprite | licence and bundle size; consistent stroke width |
| Charts | Recharts / Visx (React), Observable Plot, ECharts | hand-rolled inline SVG | ECharts for heavy interactivity; inline SVG for artifacts and static dashboards |
| Tables | TanStack Table (headless) | `<table>` + sort script | large data, virtualisation, column control |
| Motion | Motion (formerly Framer Motion), CSS View Transitions | CSS transitions/keyframes | CSS first; library only for gesture and layout animation |
| Forms and validation | React Hook Form + Zod, native constraint validation | native | complex schemas vs simple forms |
| Fonts | system stack, or a self-hosted variable font | system stack | never a CDN font when offline is required |

## Mobile
| Need | Options |
|---|---|
| Android native | Jetpack Compose + Material 3 (theme from tokens), Compose Multiplatform if sharing |
| iOS native | SwiftUI (asset catalog + semantic colours from tokens) |
| Cross-platform | Flutter (ThemeData from tokens), React Native (+ a tokens file), Kotlin Multiplatform for logic only |
| Widgets | Android: Jetpack Glance / App Widgets; iOS: WidgetKit (SwiftUI) |
| Haptics, gestures | platform APIs; keep to confirmation/error events |

## Terminal UI
| Language | Library | Note |
|---|---|---|
| Rust | Ratatui (+ crossterm) | immediate-mode, fast, good for dense dashboards |
| Go | Bubble Tea + Lip Gloss + Bubbles | Elm-style update loop; styling via Lip Gloss |
| Python | Textual (and Rich for output) | CSS-like styling, widgets, runs in terminal and browser |
| Node | Ink | React for CLIs |
| Light option | ANSI escape codes and a small render loop | for tiny tools; handle resize and restore terminal on exit |

## Tokens tooling
- Source of truth: `tokens.json` (W3C DTCG). Build step options: Style Dictionary (to CSS, Swift, Android XML, Tailwind), or a 30-line script generating CSS custom properties.
- Named themes (for example a theme-factory theme): transcribe it to a `theme.json` with `primary` (becomes `accent`), optional `neutral` (sets the grey hue) and `fonts` (`body`, `mono`), then run `palette.py --theme theme.json --write <pack>`. Primary maps to `accent.base` and `focus.ring`, neutral to `bg`, `text` and `border`, status colours stay derived and contrast-safe. Fonts never load from a CDN: they become offline system stacks, and only web-safe names stay first. A heading font has no token; add `font.family.heading` yourself if the design needs it.
- DESIGN.md linting: Google's `@google/design.md` CLI (optional; needs npm and network to install, so it is not required by this skill; `scripts/validate.py` covers the core checks offline).

## Testing and checking (note in the spec)
- Accessibility: axe-core in tests, plus manual keyboard and screen-reader pass.
- Visual regression: Playwright screenshots against the preview.
- Contrast: computed in `scripts/validate.py`; re-check after any palette change.
