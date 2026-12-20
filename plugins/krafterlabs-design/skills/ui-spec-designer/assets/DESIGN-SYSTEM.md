# Design system spec: Fleet Pulse
<!-- ui-spec-designer:sample -->

How the system is built as a Figma file would carry it, so an agent can recreate or consume it. Values live in `tokens.json`; intent lives in `DESIGN.md`; this file names things and says how they are structured.

## File structure
| Figma page | Contents | Status labels |
|---|---|---|
| Cover | Name, version, owner, changelog link | none |
| Foundations | Colour, type, spacing, radius, elevation, motion, grids, icons | Ready |
| Components | One frame per component with all variants | Draft, Ready, Deprecated |
| Patterns | Compositions: KPI row, attention list, filter bar | Draft, Ready |
| Screens | Dashboard at Desktop, Tablet, Mobile in Light and Dark | Draft, Ready |
| Archive | Retired work, never referenced | none |

## Variables
Collections are the unit of modes. The names below are the Figma names; the token path is in `tokens.json`.

| Collection | Modes | Contains | Token path |
|---|---|---|---|
| Primitives | Value | raw palette: `neutral/0` to `neutral/950`, `blue/300`, `blue/600`, `green/700` and so on | `color.palette.*` |
| Semantic | Light, Dark | roles that alias Primitives: `bg/base`, `bg/raised`, `text/primary`, `text/muted`, `border/subtle`, `accent/base`, `accent/on`, `focus/ring`, `success`, `warning`, `danger` | `color.light.*`, `color.dark.*` |
| Type | Value | `font/family/sans`, `font/size/xs` to `font/size/display`, `font/weight/*`, `font/lineHeight/*` | `font.*` |
| Space | Value | `space/1` (4px) to `space/8` (32px) | `space.*` |
| Radius | Value | `radius/sm`, `radius/md`, `radius/lg`, `radius/pill` | `radius.*` |
| Motion | Value | `duration/instant` to `duration/slow`, `easing/standard`, `easing/enter`, `easing/exit` | `motion.*` |

Rules: components bind to Semantic, never to Primitives. Primitives are not published for use in screens. A new role is added to both modes in the same change.

## Styles
| Kind | Names |
|---|---|
| Text | `Text/Display`, `Text/Heading`, `Text/Body`, `Text/Label`, `Text/Caption` (each built from Type variables) |
| Effect | `Elevation/Sm` (light only), `Elevation/Md` (light only); dark mode uses surface colour and border instead |
| Grid | `Grid/Desktop`, `Grid/Tablet`, `Grid/Mobile` |

## Layout grids
| Name | Frame width | Columns | Margin | Gutter | Notes |
|---|---|---|---|---|---|
| Desktop | 1280 (from 1024) | 12 | 24 | 16 | content max 1200 |
| Tablet | 768 (640 to 1023) | 8 | 24 | 16 | hero full width |
| Mobile | 390 (up to 639) | 4 | 16 | 12 | order: hero, attention list, KPIs, chart |

Spacing between related items `space/2` to `space/3`, between sections `space/6` to `space/8`. All frames use auto layout; no absolutely positioned content except overlays and badges.

## Naming conventions
| Thing | Pattern | Example |
|---|---|---|
| Token path (code) | dotted, lowercase, camelCase only inside a segment | `color.light.bg.base`, `font.lineHeight.base` |
| Figma variable | slash path, lowercase | `bg/base`, `font/size/md` |
| CSS custom property | `--` plus the token path with dashes | `--color-bg-base`, `--space-4` |
| Component (Figma) | `Group/Name`, PascalCase words | `Button/Primary`, `Tile` |
| Component (code) | kebab-case of the Figma name, used as the key in `DESIGN.md` `components` | `button-primary`, `tile` |
| Variant property | Title Case name, PascalCase value | `Size=Md`, `State=Hover` |
| Boolean property | `Has` or `Show` plus noun | `Has icon`, `Show delta` |
| Layer | lowercase noun, no numbering, role not appearance | `label`, `value`, `icon` |
| Frame (screen) | `Screen/Mode/Breakpoint` | `Dashboard/Dark/Mobile` |
| Icon | `icon/name`, one size per component set | `icon/arrow-up` |

Avoid: `Frame 12`, `Group`, `Rectangle 4`, colour or size words in names (`blue-button`, `big-title`), abbreviations the team does not use.

## Components
| Component | Code name | Status | Variants |
|---|---|---|---|
| `Button/Primary` | `button-primary` | Ready | Size (Sm, Md), State (Default, Hover, Pressed, Focus, Disabled, Loading) |
| `Tile` | `tile` | Ready | Span (1, 2), Has header action, State (Default, Loading, Error) |
| `Stat/Kpi` | `stat-kpi` | Ready | Trend (Up good, Up bad, Flat), Has sparkline |
| `Chip/Status` | `chip-status` | Ready | Level (Info, Warning, Critical) |

### Button/Primary
- **Purpose:** the single primary action in a view; at most one per tile.
- **Anatomy:** container, optional leading icon, label.
- **Properties:** Size (Sm, Md), State, Has icon (boolean).
- **Auto layout:** horizontal, padding `space/3` by `space/4`, gap `space/2`, hug width, fill allowed in forms; min target 44.
- **Tokens:** background `accent/base`, label `accent/on`, radius `radius/md`, text `Text/Label`, focus ring `focus/ring` 2px offset 2px.
- **States:** Hover darkens the fill by one step over `duration/instant`; Pressed offsets 1px; Disabled keeps the label readable and drops pointer events; Loading replaces the label with a spinner and keeps the width.
- **Content:** verb first, two words at most ("Retry", "View zone").
- **Accessibility:** native button; Loading sets `aria-busy`; disabled buttons explain why in adjacent text.
- **Code:** one component, props `size`, `loading`, `icon`; no styling props beyond these.

### Tile
- **Purpose:** the container for one idea; the unit of the bento grid.
- **Anatomy:** container, title, optional header action, content slot.
- **Properties:** Span (1, 2), Has header action, State.
- **Auto layout:** vertical, padding `space/4`, gap `space/2`, fill width in a grid cell, hug height unless the hero.
- **Tokens:** surface `bg/raised`, border `border/subtle`, radius `radius/lg`, shadow `Elevation/Sm` in light, title `Text/Label` in `text/muted`.
- **States:** Loading shows skeletons the size of the final content; Error shows a message and Retry inside the tile, never blanking the page.
- **Accessibility:** a landmark with a heading; reading order follows visual order.

### Stat/Kpi
- **Purpose:** one number with its change and basis.
- **Anatomy:** label, value, delta (arrow, sign, percentage, basis), optional sparkline.
- **Auto layout:** vertical, gap `space/1`; value uses tabular figures.
- **Tokens:** value `Text/Display` (hero) or `Text/Heading`, delta `success`, `danger` or `warning` with an arrow and the sign, never colour alone.

### Chip/Status
- **Purpose:** a status word with an icon, for lists and tiles.
- **Properties:** Level (Info, Warning, Critical).
- **Tokens:** border and text from the matching status role, pill radius, `Text/Caption`.

## Patterns and widgets
| Pattern | Made of | Rules |
|---|---|---|
| KPI row | 3 `Stat/Kpi` in `Tile`s | equal width, same height, one hero per view |
| Attention list | `Tile` with rows of text and `Chip/Status` | sorted by severity then recency; empty state says why |
| Time-range control | segmented `Button` group | active range shown in the header and on every tile |

Widgets (glanceable surfaces):
| Widget | Sizes | Shows | Tap target |
|---|---|---|---|
| City health | Small 2x2, Medium 4x2 | health percentage and one-line status | opens the dashboard |

## Screens
| Frame | Modes | States to include |
|---|---|---|
| `Dashboard/Light/Desktop`, `Dashboard/Dark/Desktop` | Light, Dark | Default, Loading, Partial failure, Stale data |
| `Dashboard/Light/Tablet`, `Dashboard/Dark/Tablet` | Light, Dark | Default, Loading |
| `Dashboard/Light/Mobile`, `Dashboard/Dark/Mobile` | Light, Dark | Default, Loading, Empty |

## Handoff
- Every component frame carries its code name, status and a link to its section above.
- Spacing and sizes are expressed as variables, never as raw numbers; annotate any exception.
- Specs for behaviour (states, motion, keyboard) are in `UX-SPEC.md`; build options are in its "Build notes".
- Changes: edit `tokens.json` first, regenerate the preview, update the affected component section, bump the version on the Cover page.
