# Surface: tui (terminal UI)

last-reviewed: 2026-12-20

## Usage scene
Keyboard-driven, long-lived, often over SSH or in a tmux pane. Users value speed, predictability and low visual noise. Mouse is optional.

## Constraints to settle first
- Minimum size (default 80x24) and behaviour when smaller ("terminal too small" screen, never garbled output).
- Colour depth: design the 16-colour ANSI fallback first, then enhance for 256 / truecolor. Respect `NO_COLOR`.
- Unicode: box-drawing and symbols are common; provide an ASCII fallback if the audience may use limited fonts.
- Everything is a grid of character cells: spacing tokens are in cells (1 cell = 1 col x 1 row), not px.

## Pattern defaults
- Header row (context + status), body split panes, footer row with key hints (`q quit  / search  ? help`).
- Focus is shown by a bold/bright border or inverted title; exactly one pane is focused.
- Navigation: arrows and vim keys (`hjkl`) both when the audience is mixed; `?` opens help; `/` search; `Esc` always backs out; `Ctrl-C` is never trapped.
- Lists: one row per item, truncate with an ellipsis in the middle for paths, right-align numbers.
- Long tasks: progress bar or spinner with elapsed time; the UI stays responsive.

## Required elements
Help overlay listing every key; command/palette or `:` command line if more than ~10 actions; error line (never crash with a stack trace on screen); empty states; resize handling; clean exit restoring the terminal.

## Token mapping
Tokens are semantic ANSI roles: `fg`, `fg-muted`, `bg`, `bg-raised`, `accent`, `success`, `warning`, `danger`, `info`, `selection`, plus 16-colour fallback names and hex for truecolor. Elevation = border style (single/double/rounded), not shadows. Motion = spinner frames and redraw rate only (state ms per frame).

## Feel defaults
dense-precise or utilitarian; `compact`; no animation beyond spinner/progress.

## Preview note
The HTML preview draws a monospace grid (CSS `ch` units) in a faux terminal at the minimum size and one larger size, with a palette switch (ANSI-16 / truecolor, light / dark theme).

## Libraries (see libraries.md)
Ratatui (Rust), Bubble Tea + Lip Gloss (Go), Textual (Python), Ink (Node), Blessed/Terminal-kit (Node, older).

## Common failures to design against
Colour-only meaning, hidden keybindings, no way out of a mode, layouts that break at 80 columns, flicker from full redraws.
