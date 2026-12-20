---
version: alpha
name: Fleet Pulse
description: Calm, dense operations dashboard for city ops managers.
colors:
  primary: "#2F5BEA"
  bg-base: "#F7F7F5"
  bg-raised: "#FFFFFF"
  text-primary: "#1A1C1E"
  text-muted: "#5B6168"
  border-subtle: "#E2E4E7"
  accent-base: "#2F5BEA"
  accent-on: "#FFFFFF"
  focus-ring: "#2F5BEA"
  success: "#1B7F4B"
  warning: "#9A5B00"
  danger: "#B3261E"
typography:
  display:
    fontFamily: system-ui
    fontSize: 36px
    fontWeight: 600
    lineHeight: 1.2
  body-md:
    fontFamily: system-ui
    fontSize: 14px
    fontWeight: 400
    lineHeight: 1.5
  label-md:
    fontFamily: system-ui
    fontSize: 13px
    fontWeight: 500
    lineHeight: 1.2
rounded:
  sm: 4px
  md: 8px
  lg: 12px
  pill: 999px
spacing:
  xs: 4px
  sm: 8px
  md: 16px
  lg: 24px
  xl: 32px
motion:
  fast:
    duration: 140ms
    timingFunction: "cubic-bezier(0.2, 0, 0, 1)"
  base:
    duration: 220ms
    timingFunction: "cubic-bezier(0.2, 0, 0, 1)"
components:
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.accent-on}"
    typography: "{typography.label-md}"
    rounded: "{rounded.md}"
    padding: 12px
  tile:
    backgroundColor: "{colors.bg-raised}"
    textColor: "{colors.text-primary}"
    rounded: "{rounded.lg}"
    padding: 16px
  stat-kpi:
    backgroundColor: "{colors.bg-raised}"
    textColor: "{colors.text-primary}"
    typography: "{typography.label-md}"
    rounded: "{rounded.md}"
    padding: 8px
  chip-status:
    backgroundColor: "{colors.bg-raised}"
    textColor: "{colors.text-muted}"
    rounded: "{rounded.md}"
    padding: 4px
---
<!-- ui-spec-designer:sample -->

## Overview
Fleet Pulse answers one question in five seconds: is the city healthy right now? Calm surfaces, one accent, status shown by icon plus text plus colour. Dense enough for a manager who checks it twenty times a day, quiet enough to leave open on a second screen.

## Colors
One accent (`primary`) for actions and focus; neutrals carry the layout; success, warning and danger are reserved for status. Light values are above; dark values live in `tokens.json` under `color.dark`. Every text pair is declared in `contrastPairs` and checked by the validator.

## Typography
System UI stack for speed and zero network. Three sizes do most of the work: `display` for the hero number, `body-md` for content, `label-md` for tile titles and buttons. Numerals are tabular so changing values do not jitter.

## Layout
Bento grid on a 12-column canvas (4 on mobile), 16px gutters, tiles span whole columns. One hero tile (the health summary) at 2x; supporting KPI tiles, one chart tile and one "needs attention" list. Reason: the user glances and decides; unlike items need to sit side by side. See UX-SPEC.md for reflow rules.

## Elevation & Depth
Flat by default; `shadow.sm` on raised tiles in light mode only. In dark mode depth comes from lighter surfaces and a 1px subtle border, not shadows.

## Shapes
Rounded 8px controls, 12px tiles, pill chips for filters and status.

## Motion & Micro-interaction
Press and hover feedback at 80ms; panels and tile content at 140-220ms with the standard curve; values tween once on load. Everything is disabled or reduced to a fade when the user prefers reduced motion.

## Voice & Content Strategy
Plain and specific: "Cancellations up 12% vs last week", never "Metric changed". Units always shown. Empty states say why and what to do next.

## Components
Tile, KPI stat (label, value, delta with sign and arrow, sparkline), status chip, attention list row, time-range control, theme toggle. Variants and states are in UX-SPEC.md.

## Do's and Don'ts
- Do show the time range and last-updated time on every screen.
- Do pair colour with an icon and a word for status.
- Do keep one hero tile per view.
- Don't use more than one accent colour for actions.
- Don't animate numbers repeatedly or auto-reorder tiles under the cursor.
- Don't hard-code colours: use tokens.
