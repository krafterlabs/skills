# Surface: dashboard

last-reviewed: 2026-12-20

## Usage scene
Someone checks status, spots what changed, decides whether to act. Sessions are short and repeated (glance) or long and exploratory (analysis). Decide which: glance dashboards optimise 5-second reads; analysis dashboards optimise filtering and drill-down.

## Pattern defaults
- Glance: bento grid, 4-6 KPI tiles with delta + sparkline, one hero chart, one "needs attention" list. Layout: `layouts.md#bento-grid`.
- Analysis: filters rail + results; table with sortable columns; chart and table share the same filters.
- Hierarchy: answer first (is it OK?), then why (what changed), then what to do (actions). Put the status sentence or a single health indicator at the top.

## Required elements
- Time range control with the active range visible everywhere; last-updated timestamp and refresh state.
- Each metric: label, value (tabular numerals), unit, delta with direction **and** sign (not colour alone), comparison basis ("vs last week").
- States: loading skeleton, empty (explain why + next step), partial data, stale data, error per tile (a tile failure must not blank the page).
- Thresholds/alerts: colour + icon + text; define what counts as warning vs critical in UX-SPEC.md.

## Charts
- One message per chart; title says the message ("Cancellations up 12% this week").
- Line for trend, bar for compare, no pie beyond 3 slices, avoid dual axes; direct labels over legends; max 5 series in colour; colour-blind-safe palette with redundant encoding (dash/shape).
- Charts must have a table or text alternative.

## Feel defaults
calm + dense-precise; `compact` or `comfortable`; motion `instant`-`base`; numbers tween once on load.

## Accessibility notes
Landmarks per tile; keyboard focus order follows reading order; chart summaries in text; do not rely on colour for status.

## Common failures to design against
Too many equal-weight tiles; rainbow charts; unlabeled units; deltas without baseline; infinite auto-refresh that moves things under the cursor.
