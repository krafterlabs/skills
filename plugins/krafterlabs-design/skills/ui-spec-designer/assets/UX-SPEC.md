# UX spec: Fleet Pulse
<!-- ui-spec-designer:sample -->

Surface: dashboard (glance). Platforms: web, responsive 360 to 1440. Feel: calm, dense-precise. Density: comfortable.

## Usage scene
A city ops manager keeps this open on a second screen and glances at it between calls. Sessions are short and repeated. Peak need: "something is wrong, where?" within five seconds. Environment: office, daylight screens, occasional phone check on the move.

## Top jobs
1. Know if the city is healthy (one sentence + one indicator).
2. See what changed since yesterday (deltas with baseline).
3. Reach the thing that needs attention in one click.

## Flows
1. **Glance**: open, read health summary, leave. No interaction required.
2. **Investigate**: click an attention row, detail panel opens (140ms slide), back returns to the same scroll position.
3. **Change range**: time-range control (Today, 7d, 30d); all tiles update together; the active range is shown in the header.

## Screens and layout
- Desktop (>=1024): 12 columns. Row 1: health hero (cols 1-6, 2 rows tall), 3 KPI tiles (cols 7-12). Row 2: trend chart (cols 7-12), attention list (cols 1-6).
- Tablet (640-1023): 8 columns; hero full width, KPIs in a 2x2, chart, list.
- Mobile (<640): 4 columns; order is hero, attention list, KPIs (2x2), chart. Reason: on a phone the action list matters more than the trend.
- Gutter `space.4`; tile padding `space.4`; radius `radius.lg`. Layout choice: bento grid.

## States
| State | Behaviour |
|---|---|
| Loading | Skeleton blocks the size of the final content; no spinners |
| Empty | Tile explains why it is empty and what to do next |
| Partial | Failed tile shows an inline error with Retry; others stay live |
| Stale | "Updated 14 min ago" turns warning colour with an icon after 10 min |
| Error | Plain-language cause + retry; never a blank page |
| Threshold | warning at +10% vs baseline, critical at +25%; shown as colour + icon + text |

## Interaction and motion
Hover and press feedback 80ms. Panel open 220ms `standard`, close 140ms `exit`. Values tween over `base` once on load. Keyboard: `g` then `h` home, `/` focuses search, `r` refreshes. Reduced motion: no slides, fades at `instant`. No auto-refresh that moves content under the cursor; refresh updates in place and stamps the time.

## Preferences that persist
Theme, time range and the last selected range are remembered per browser (localStorage in the preview, the same in the real app). Interactive consoles also persist density, filters, sort, group, view and sidebar state.

## Accessibility
Contrast declared in `tokens.json` (text 4.5:1, UI 3:1) in both themes. Status never by colour alone. Visible 2px focus ring using `color.*.focus.ring`. Tiles are landmarks with headings; charts have a text summary and a table view. Touch targets 44px on touch layouts. Layout holds at 200% text size.

## Content and voice
Sentences that state the finding ("Cancellations up 12% vs last week"). Units always. No jargon in empty or error states. Numbers use tabular figures and locale formatting.

## Build notes
Options, not mandates. Check current versions and licences at build time.
- Framework: any; the spec is framework-agnostic. Light option: server-rendered HTML + a little vanilla JS.
- Tokens to CSS: Style Dictionary, or a small script emitting CSS custom properties named `--color-bg-base`, `--space-4`, etc.
- Charts: inline SVG for the sparkline and trend (light option); ECharts or Observable Plot if interactivity grows.
- Icons: Lucide or inline SVG sprite.
- Fonts: system stack, no web fonts.
- Checks: axe-core, keyboard pass, Playwright screenshot of `preview.html` at 360, 768, 1280 in light and dark.

## Open questions
- Confirm the warning and critical thresholds with the data owner.
- Decide whether the health hero may be customised per user.
