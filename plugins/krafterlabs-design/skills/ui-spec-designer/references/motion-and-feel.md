# Motion and feel

last-reviewed: 2026-12-20

"Feel" is what the user senses without naming it: speed, confidence, calm, playfulness. Specify it as numbers, not adjectives, so a builder can reproduce it.

## Motion budget
- Motion confirms cause and effect, shows where something went, or keeps continuity. If it does none, cut it.
- Per screen: one hero transition at most; everything else is micro-feedback.
- Never block input on an animation. Interactions that repeat all day (tables, filters) get the shortest motion.

## Duration scale (token names in `motion.duration`)
| Token | ms | Use |
|---|---|---|
| instant | 80 | hover, press, toggles |
| fast | 140 | menus, tooltips, chips |
| base | 220 | panels, tabs, cards enter |
| slow | 360 | page-level, sheets |
| deliberate | 600 | onboarding, celebratory, charts drawing in (once) |

## Easing (token names in `motion.easing`)
- `standard` cubic-bezier(0.2, 0, 0, 1): most things; fast start, soft landing.
- `enter` cubic-bezier(0, 0, 0, 1): elements arriving.
- `exit` cubic-bezier(0.3, 0, 1, 1): elements leaving; shorter than enter.
- `spring-ish` cubic-bezier(0.34, 1.56, 0.64, 1): playful moods only.

## Reduced motion
- `prefers-reduced-motion: reduce` removes translation and scale and shortens fades to `instant`; keep state changes visible via colour/opacity only.

## Feel presets (pick 1-2; they set defaults)
| Feel | Radius | Density | Motion | Colour | Type |
|---|---|---|---|---|---|
| calm | 10-14px | comfortable | fast/base, standard | low-chroma neutrals, one accent | humanist sans, generous leading |
| dense-precise | 4-6px | compact | instant/fast | neutral greys, status colours only | system sans or mono numerals |
| playful | 16-24px | roomy | base + spring-ish | saturated accents, illustrations | rounded sans |
| premium | 8-12px | roomy | slow, standard | restrained, one metallic or deep accent | high-contrast serif + sans |
| utilitarian | 2-6px | compact | none to instant | high contrast, flat | system |
| bold | 0-8px | comfortable | base, large scale shifts | strong contrast, big type | heavy display weight |
