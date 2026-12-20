# Layout patterns

last-reviewed: 2026-12-20

Only non-obvious rules are kept here; common patterns (top nav, card feed, single column) need no notes. Choose by the user's task, not by fashion. Each entry: use when, avoid when, rules. Record the choice and its reason in DESIGN.md (Layout section).

## Bento grid
- **Use when**: a glanceable overview of unlike things (KPIs, a chart, a list, a status), 4 to 9 tiles, mostly read not edited.
- **Avoid when**: dense comparison of many like items (use a table), long forms, workflows with ordered steps.
- **Rules**: 12-column grid on desktop, 4 on mobile; tile spans in whole columns; one hero tile at most (2x size); consistent gutter (space.4); same radius on all tiles; every tile has one purpose and a title; tiles reflow as whole units (hero first on mobile); do not let all tiles have the same weight or the eye has nowhere to land. Decide hierarchy first; use 3 to 4 tile sizes (1x1, 2x1, 1x2, one 2x2); gap between half and one corner radius; fixed row heights; never `grid-auto-flow: dense`; DOM order equals reading order. Source: Setproduct, bento grid guide.

## Sidebar + content (app shell)
- **Use when**: 5 or more top-level destinations, long sessions.
- **Rules**: sidebar 220-280px, collapses to icons at 64px and to a drawer on mobile; active item shown by more than colour; expanded 240-280px, rail 56-72px, animate between explicit widths and persist the collapsed state; collapse toggle beside the logo with its shortcut in the tooltip; items 32-36px, active item an edge bar of 2-3px plus a fill; section labels small and low contrast; footer one row; below 768px a drawer with focus trap and Escape. Order items by workflow; projects act as filters (Vercel's dashboard redesign). Source: Setproduct, sidebar navigation. Content max-width for reading (65ch) or fluid for data.

## Master-detail (list + inspector)
- **Use when**: the user triages many records and needs to see one in depth (inbox, tickets, orders).
- **Rules**: list 320-420px, detail fluid; selection state is obvious; keyboard up/down moves selection; on mobile the detail is a pushed screen.

## Bottom tabs + stack (mobile)
- **Use when**: 3 to 5 top-level destinations on mobile. Primary action in thumb reach; never hide destinations in a hamburger if 5 or fewer.

## Split pane (TUI)
- **Use when**: terminal tools with a list and a detail/log view. Fixed header (1 row), fixed footer with key hints (1 row), panes by character cells; min 80x24; a focus ring equivalent (bold border or inverse title) shows the active pane.

## Command palette (apps and consoles)
- **Use when**: more than about 15 actions or destinations, or any console used all day. Expected, not optional, in an operations app.
- **Rules**: opens on `Cmd+K` / `Ctrl+K` (and `/` outside text fields); never an empty box: show Recent first, then results grouped by type (steps, views, actions); fuzzy matching; every item shows its shortcut; a visible hint and a `?` list of all shortcuts; only `Cmd+K` fires while typing in a field; hard-to-undo actions (pause, close) ask first and say what has happened so far, other actions act at once and offer Undo. Sources: Setproduct and Designify command palette guides, SaaS UI keyboard shortcuts.

## Run map (pipelines, workflows, agent runs)
- **Use when**: steps depend on each other and have durations (CI, agent runs, workflows).
- **Rules**: one view, not a graph tab plus a timeline tab: time on one axis, one card per step at its start time, dependency arrows, each card shows state (icon, word, colour), provider, role, time and cost. Do not group by phase or provider unless the user asks; invented lanes hide when a step ran and what it waited on. Zoom at the cursor, drag pan, minimap, hover traces upstream and downstream, click for detail. Use a tested library for viewport, hit-testing and edges; do not hand-roll pan and zoom. Keep the natural size and scroll; fit once on open and on request, never on a sidebar or inspector toggle. Include a small legend for states and a "now" line. Sources: GitHub Actions and Temporal workflow views.

## Preferences persist
- Theme, density, filters, sort, group and view persist across visits (localStorage in the preview, the same in the real app) and are listed in UX-SPEC.md. One filter, sort and group state drives every data view.

## Spacing and rhythm (all layouts)
- Use a 4px base unit; scale 4, 8, 12, 16, 24, 32, 48, 64.
- Group by proximity first: related items at space.2-3, sections at space.6-8.
- Align to one baseline grid; avoid more than 3 distinct text sizes per tile.

## Density presets
| Preset | Row height | Body size | Use |
|---|---|---|---|
| compact | 32px | 13px | data tables, TUIs, pro tools |
| comfortable | 40px | 14px | default apps and dashboards |
| roomy | 48-56px | 16px | mobile, consumer, landing |
