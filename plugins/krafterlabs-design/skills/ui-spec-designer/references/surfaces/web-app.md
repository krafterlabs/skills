# Surface: web-app

last-reviewed: 2026-12-20

## Usage scene
Task completion over long sessions: create, edit, review, triage. Users build muscle memory, so consistency beats novelty.

## Pattern defaults
- Shell: sidebar + content (5+ destinations) or top nav (2-5). Master-detail for triage. Command palette for power users.
- Primary workflow first: name it, design its happy path in full, then the error and empty states.
- Forms: single column, labels above, inline validation on blur, errors say how to fix, primary action bottom-left aligned with fields, Enter submits.
- Tables: sticky header, column sort, row hover and selection, bulk actions bar, density toggle, empty state with a primary action.

## Required elements
First-run/empty state, loading, error, offline or retry, permission-denied, destructive confirmation with undo where possible, unsaved-changes guard, keyboard shortcuts for frequent actions, responsive down to 360px (collapse shell, tables become cards or scroll within a container).

## Feel defaults
dense-precise or calm; `comfortable`; motion `instant`-`base`.

## Accessibility notes
Visible focus ring (2px, 3:1 against adjacent), skip-to-content, logical heading order, labels bound to inputs, live regions for async results, 44px min touch targets on touch layouts.

## Common failures to design against
Modal stacks, hidden primary actions, icon-only buttons without labels or tooltips, toasts that carry the only copy of an error, tables that break at narrow widths.
