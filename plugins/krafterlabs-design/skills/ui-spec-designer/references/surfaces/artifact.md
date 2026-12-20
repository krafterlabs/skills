# Surface: artifact (single-file, shareable, often sandboxed)

last-reviewed: 2026-12-20

## Usage scene
Someone opens one file or one link: a report, calculator, explainer, small tool. No install, no login, often a phone or a chat client preview. It must work immediately and be understood in 10 seconds.

## Constraints to state
- One self-contained HTML file: inline CSS and JS, no network, system fonts, inline SVG, data embedded.
- Size budget (default < 300 KB for non-data content).
- Works without JS for the static content where feasible; degrade gracefully.
- Responsive from 360px; theme-aware (light/dark by system, plus toggle).
- Sandboxed viewers may block downloads, popups, clipboard, storage: do not depend on them, and say what is unavailable.

## Pattern defaults
Single column or bento for overviews; a clear title, a one-line "what this is", the main interaction above the fold, details below; a visible reset; shareable state encoded in the URL hash only if the viewer allows it.

## Required elements
Title and purpose line; inputs with labels, units and sensible defaults; instant feedback (compute on input); validation messages; empty/example state ("Try an example"); print stylesheet when the content is a report; keyboard operability.

## Feel defaults
calm or premium for reports; dense-precise for tools; motion `fast`.

## Common failures to design against
Depending on CDNs, assuming wide screens, hidden state, charts with no text alternative, inputs that need a Submit to do anything.
