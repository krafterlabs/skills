# Build options (libraries and approaches)

last-reviewed: 2026-12-20. Versions are intentionally omitted: the builder must check the current stable version and licence at build time. Always list a **light option** (no dependency) beside the usual one, and record the choice in UX-SPEC.md "Build notes" as an option, not a mandate.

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
- DESIGN.md linting: Google's `@google/design.md` CLI (optional; needs npm and network to install, so it is not required by this skill; `scripts/validate.py` covers the core checks offline).

## Testing and checking (note in the spec)
- Accessibility: axe-core in tests, plus manual keyboard and screen-reader pass.
- Visual regression: Playwright screenshots against the preview.
- Contrast: computed in `scripts/validate.py`; re-check after any palette change.
