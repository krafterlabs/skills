# Craft checklist (anti-default)

last-reviewed: 2026-12-20. Aligned with the principles in Anthropic's `frontend-design` skill (grounded subject, two-pass plan then review, restraint, self-critique), restated here in our own words so this skill stays self-contained.

## Ground the design in the subject
Before choosing anything, state in one line: the subject, the audience, the primary job. Pull vocabulary, data shapes and imagery from that world (what does a ride-ops manager actually look at?). If you cannot name it, go back to the grill.

## Two passes
1. **Plan compactly**: 4-6 named colours, type roles, a layout concept (sentence + ASCII wireframe), 3 principles.
2. **Review against the brief**: would this plan appear for any similar prompt? If yes, change the generic parts and say what changed and why. Only then write the pack.

## Defaults to avoid unless the brief asks for them
- Cream background + high-contrast serif + terracotta accent.
- Near-black background + one acid accent.
- Newspaper columns with hairline rules and zero radius everywhere.
- The card kit: identical rounded cards, one radius for everything, the same soft shadow, gradient washes as decoration.
- Template chrome: tracked ALL-CAPS eyebrows over every heading, "A · B · C" meta strings, "WORD: fragment" labels, arrows appended to every link, a monospace face for all small labels.
- A big number + small label + gradient accent as the only hero.
- Accenting one word in a headline; numbered markers (01/02/03) on content that is not a sequence.
- Fade-and-slide-up on every section; hover lift on every card.

Brief wins: if the user asks for one of these looks, do it well.

## Restraint
Spend boldness in one place: one memorable element (a hero number treatment, a layout move, a type choice). Everything else quiet and consistent. Structure (borders, dividers, labels) must carry information, not decorate.

## Self-critique before showing
(Quality floor is enforced by `validate.py`: contrast, reduced motion, light and dark, offline. Do not restate it.)
Squint test (what does the eye hit first?), 5-second test (can the top job be done?), swap test (could this be any other product's page?), content stress (longest name, biggest number, zero items), dark-mode check.
