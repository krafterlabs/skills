# Surface: console

last-reviewed: 2026-12-20

An operations console is used all day to supervise work: an inbox of things that need you, runs in progress, and the actions to move them. Use `dashboard` for a glance page and `web-app` for a task app. Scaffold with `scaffold.py <slug> --surface console`, which starts from an app-shell sample (sidebar, header, summary strip, grouped list, docked inspector) instead of a top-bar bento page.

## Usage scene
Long sessions, many items, repeated triage. Ask in the interview: inbox-first or overview-first, supervising or only watching, which products it should feel like, and whether buttons really act.

## Pattern defaults
- Shell: sidebar (full 240-280px, rail 56-72px, drawer below 768px), header with title, search and theme, content, inspector that docks on selection. Rules: `layouts.md#sidebar--content-app-shell`.
- One list, not three: attention items, live items and steps are one grouped, filterable, sortable list. Rows carry their own action. A short summary strip sits above it.
- Command palette on `Cmd+K` / `Ctrl+K` with Recent first, shortcuts shown, `?` for the list: `layouts.md#command-palette-apps-and-consoles`.
- Pipelines and runs: one run map with a time axis: `layouts.md#run-map-pipelines-workflows-agent-runs`.
- Preferences persist: theme, density, filters, sort, group, view, sidebar state.

## Required elements
- Filter, sort and (when useful) group on every data view, sharing one state.
- Row actions: hard-to-undo ones (pause, close) ask first and say what has happened so far; others act at once with a toast and Undo.
- Status as icon, word and colour. Empty state says why and what to do next.
- Keyboard: up/down moves selection, Enter opens, `/` focuses search, `?` lists shortcuts.

## Feel defaults
calm, dense-precise; `compact` or `comfortable`; motion `instant`-`fast`; dark first with full light parity.

## Verify
Open at 700, 1100 and 1440 px in both themes: no horizontal page overflow, popovers not clipped, the inspector docks only when there is room, collapsing the sidebar never rescales content.

## Common failures to design against
Top-bar tabs for 5+ destinations; the same item repeated in three lists; a canvas scaled to fit that makes text unreadable; native selects and datalists as the only menus; grid items that widen the page because `min-width` is `auto`; a new CSS class colliding with an existing one.
