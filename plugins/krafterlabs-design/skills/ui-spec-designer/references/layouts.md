# Layout patterns

last-reviewed: 2026-12-20

Only non-obvious rules are kept here; common patterns (top nav, card feed, single column, command palette) need no notes. Choose by the user's task, not by fashion. Each entry: use when, avoid when, rules. Record the choice and its reason in DESIGN.md (Layout section).

## Bento grid
- **Use when**: a glanceable overview of unlike things (KPIs, a chart, a list, a status), 4 to 9 tiles, mostly read not edited.
- **Avoid when**: dense comparison of many like items (use a table), long forms, workflows with ordered steps.
- **Rules**: 12-column grid on desktop, 4 on mobile; tile spans in whole columns; one hero tile at most (2x size); consistent gutter (space.4); same radius on all tiles; every tile has one purpose and a title; tiles reflow as whole units (hero first on mobile); do not let all tiles have the same weight or the eye has nowhere to land.

## Sidebar + content (app shell)
- **Use when**: 5 or more top-level destinations, long sessions.
- **Rules**: sidebar 220-280px, collapses to icons at 64px and to a drawer on mobile; active item shown by more than colour; content max-width for reading (65ch) or fluid for data.

## Master-detail (list + inspector)
- **Use when**: the user triages many records and needs to see one in depth (inbox, tickets, orders).
- **Rules**: list 320-420px, detail fluid; selection state is obvious; keyboard up/down moves selection; on mobile the detail is a pushed screen.

## Bottom tabs + stack (mobile)
- **Use when**: 3 to 5 top-level destinations on mobile. Primary action in thumb reach; never hide destinations in a hamburger if 5 or fewer.

## Split pane (TUI)
- **Use when**: terminal tools with a list and a detail/log view. Fixed header (1 row), fixed footer with key hints (1 row), panes by character cells; min 80x24; a focus ring equivalent (bold border or inverse title) shows the active pane.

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
