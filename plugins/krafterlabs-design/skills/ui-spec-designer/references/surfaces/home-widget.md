# Surface: home-widget (home screen, lock screen, widgets, glance cards)

last-reviewed: 2026-12-20

## Usage scene
A 1-3 second glance, without opening the app. The widget answers one question ("when is my ride?", "how much today?") and deep-links to the right place.

## Pattern defaults
- One hero value + one supporting line + one action target. Small = value only; medium = value + context; large = list of 3-5.
- Information that changes is timestamped or live (time-to-arrival), never silently stale.
- Entire widget is one tap target by default; separate targets only in medium/large and at least 44pt.

## Required elements
Sizes to deliver (small, medium, large; lock screen inline/circular/rectangular if applicable), placeholder/loading state, empty state, stale state, error state, privacy state (what shows when the device is locked), dark and tinted/monochrome variants, deep-link target per tap area.

## Constraints to state in the spec
Limited refresh budget (state expected cadence), no free-form animation on most platforms (specify only supported transitions), limited fonts (system), strict safe margins (usually 16pt), text must survive 2 lines and large text sizes.

## Feel defaults
calm or playful; `roomy` margins inside a small canvas; no motion beyond platform defaults.

## Preview note
The HTML preview renders each size as a fixed-size frame on a faux wallpaper, with a light/dark/monochrome switch.

## Common failures to design against
Three competing numbers, tiny secondary text, relying on colour only, no stale indicator, action that opens the wrong screen.
