# Surface: mobile-screen

last-reviewed: 2026-12-20

## Usage scene
One hand, one thumb, interrupted attention, variable connectivity, often outdoors (glare, motion). Design for the worst moment: walking, bright sun, 20% battery.

## Pattern defaults
- Bottom tabs (3-5) + stack navigation; primary action in the thumb zone (lower third); large top-level title collapsing on scroll.
- Cards or list rows with a single primary tap target; swipe actions are shortcuts, never the only path.
- Bottom sheets for secondary tasks; full screens for complex ones.
- Forms: one question per screen when high-stakes; correct keyboard type; autofill hints; sticky primary button above the keyboard.

## Required elements
Touch targets 48dp (Android) / 44pt (iOS) minimum with 8dp spacing; safe-area insets (notch, gesture bar); loading skeletons; offline state with retry; pull-to-refresh where data is a feed; system back behaviour respected; dynamic type / font scaling up to 200% without clipping; dark mode.

## Platform rules (state which in the spec)
- Android (Material 3 conventions): top app bar, FAB for the single primary action, navigation bar bottom, ripple feedback, edge-to-edge.
- iOS (HIG conventions): large titles, tab bar, swipe-back, sheets with detents, no FAB.
- Cross-platform: share tokens, diverge on navigation and gestures.

## Feel defaults
calm; `roomy`; motion `fast`-`slow` with spatial continuity (shared element where a card opens); haptics for confirmations.

## Accessibility notes
TalkBack/VoiceOver labels and order, contrast 4.5:1 in sun-glare conditions (aim higher for primary text), no gesture-only actions, reduce-motion support.

## Common failures to design against
Primary action at the top, tiny tap targets, hover-dependent UI, content hidden behind the keyboard, text truncation at larger font sizes.
