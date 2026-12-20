# Measure what the skill adds

Runs the same briefs with and without the skill and grades both arms with the same checks, so you can see whether the skill earns its tokens. Method follows the "with and without skill" evaluation idea: a line that changes no outcome is a candidate to delete.

## Run
1. For each brief in `briefs.json` and each arm (`with_skill`, `without_skill`), run one fresh agent with the matching prompt from `briefs.json` (replace `<SKILL_DIR>`, `<OUT>`, `<BRIEF>`). Output goes to `<workspace>/<brief id>/<arm>/`. Use the same model and effort for every run, and record tokens and time from each run.
2. Grade: `python3 measure/grade.py <workspace>` prints, per run, how many of 12 neutral checks pass, file count, size and the failed checks.

## Reading the result
- The 12 checks are skill-neutral (offline preview, light and dark, reduced motion, states, focus, contrast, naming, grid, token aliases, plus structure). `skill_validator_pass` is skill-specific, so the without-skill arm is expected to fail it; judge on the other 12.
- Checks both arms always pass are not discriminating: remove the matching instruction from the skill if the checks stay green.
- Treat one run per cell as a signal, not proof; repeat for a decision.

## Last measured
2026-12-20, Sonnet, medium effort, one run per cell: neutral checks 36/36 with the skill vs 29/36 without; tokens 312k vs 226k (+38%). Re-measured after the script changes: 293k tokens, 38 tool calls, 13/13 neutral checks per brief. Details in the plugin README changelog. Re-run after any change to the skill's instructions.

## Surface coverage run
2026-12-20, with skill only, one run each: web-app, home-widget, artifact, landing all produced six-file packs that passed `validate.py`. Neutral-check results are in the plugin README changelog.
