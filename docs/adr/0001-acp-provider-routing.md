# ADR 0001: ACP provider routing

## Status
Accepted (2026-12-18) — actively enforced via machine-local `~/.acp/config.yml` (`version: 1`).

## Context
This repo's work is delegated between coding agents through ACP (`acp launch`).
By default, ACP routes every role to Claude (`fast`, `balanced`, `deep`, or
`review`), which consumes Claude's 5-hour and weekly quota (`quota_ceiling_pct:
90`, `max_sessions: 3`). Offloading exploration, research, design, docs, and
small edits to Gemini and grok preserves Claude quota for complex logic and
independent review.

Three providers are active in `~/.acp/config.yml` (`version: 1`):
- **Claude** (`claude`, native `claude` adapter, `max_sessions: 3`): built-in
  profiles `fast` (`haiku`, `low`, `read_only`), `balanced` (`sonnet`, `medium`,
  `scoped_write`), `deep` (`opus`, `medium`, `scoped_write`), and `review`
  (`opus`, `medium`, `read_only`).
- **Gemini via `agy`** (`agy`, `adapter: generic`, `max_sessions: 2`, model
  `gemini-4-hydrogen-medium`): custom profiles `agy` (`scoped_write`) and
  `agy-think` (`read_only`). ACP's built-in `gemini` adapter is `enabled: false`,
  and `codex` is not used in routes.
- **grok** (`grok`, `adapter: generic`, `max_sessions: 2`, model `grok-4.7`):
  custom profile `grok` (`scoped_write`).

ACP selects a complexity band per ticket from four `--score` dimensions
(`scope` 0–3, `uncertainty` 0–3, `impact` 0–3, `coordination` 0–2; max total 11):
- `small`: total `0–2`
- `normal`: total `3–6`
- `complex`: total `7–11`, or any task with `impact=3` (`complex_at_impact: 3`)

## Decision
Routes live in `~/.acp/config.yml` (`version: 1`, per machine, not committed to
this repo). Each cell lists the exact ACP profile chain (primary, then fallback
where configured):

| Role | Small (0–2) | Normal (3–6) | Complex (7–11 or `impact=3`) |
|---|---|---|---|
| `explorer` | `agy-think` -> `fast` | `agy-think` -> `review` | `review` |
| `researcher` | `agy` -> `balanced` | `agy` -> `balanced` | `deep` |
| `designer` | `agy` -> `balanced` | `agy` -> `balanced` | `deep` |
| `writer` (docs, ADRs) | `grok` -> `balanced` | `grok` -> `balanced` | `balanced` |
| `implementer` | `grok` -> `balanced` | `balanced` | `deep` |
| `reviewer` *(default)* | `review` | `review` | `review` |

Profile-to-provider mapping:
- `agy-think`: `agy` (`gemini-4-hydrogen-medium`), `access: read_only`
- `agy`: `agy` (`gemini-4-hydrogen-medium`), `access: scoped_write`
- `grok`: `grok` (`grok-4.7`), `access: scoped_write`
- `fast` / `balanced` / `deep` / `review`: `claude` (`haiku` / `sonnet` / `opus` / `opus`)

Reference `~/.acp/config.yml` excerpt:

```yaml
version: 1
providers:
  agy:
    adapter: generic
    max_sessions: 2
    command: [agy, --mode, accept-edits, --model, gemini-4-hydrogen-medium, --prompt-interactive, "Your task brief is in the file whose path is in the environment variable ACP_BRIEF_FILE. Read it first with a shell command (cat \"$ACP_BRIEF_FILE\"), do only that task inside your assigned paths, then run acp report with your evidence."]
  grok:
    adapter: generic
    max_sessions: 2
    command: [grok, --permission-mode, acceptEdits, --model, grok-4.7, "Your task brief is in the file whose path is in the environment variable ACP_BRIEF_FILE. Read it first with a shell command (cat \"$ACP_BRIEF_FILE\"), do only that task inside your assigned paths, then run acp report with your evidence."]
profiles:
  agy: {provider: agy, model: gemini-4-hydrogen-medium, access: scoped_write}
  grok: {provider: grok, model: grok-4.7, access: scoped_write}
  agy-think: {provider: agy, model: gemini-4-hydrogen-medium, access: read_only}
routes:
  explorer:    {small: [agy-think, fast], normal: [agy-think, review], complex: [review]}
  researcher:  {small: [agy, balanced], normal: [agy, balanced], complex: [deep]}
  designer:    {small: [agy, balanced], normal: [agy, balanced], complex: [deep]}
  writer:      {small: [grok, balanced], normal: [grok, balanced], complex: [balanced]}
  implementer: {small: [grok, balanced], normal: [balanced], complex: [deep]}
```

`reviewer` is omitted from `routes` in `~/.acp/config.yml` because it inherits
ACP's embedded default `[review]` across `small`, `normal`, and `complex`.

### Rules
- **Gemini does the thinking**: `explorer`, `researcher`, and `designer` route to
  `agy-think` / `agy` for `small` and `normal` tasks, escalating to Claude
  (`review` / `deep`) for `complex` tasks.
- **grok handles scoped docs and small changes**: `grok` runs `writer` (`small`,
  `normal`) and `implementer` (`small`). By orchestrator convention, `grok`
  implementations should follow an in-depth Gemini-written plan.
- **Claude owns normal/complex implementation and all review**: `implementer`
  (`normal`/`complex`) and `reviewer` (all bands) stay on Claude so complex
  logic and independent review use a different model than the author/planner.
- **Explicit scoring and write scope**: Orchestrators must pass `--paths`
  matching only the files named in the plan, and pass `--score` dimensions
  accurately (using `impact=3` or higher `scope`/`uncertainty` when a task needs
  Claude escalation).

## Consequences
- **Quota preservation**: Low-risk exploration, research, design, docs, and
  small edits stay off Claude's 5-hour/weekly quota (`quota_ceiling_pct: 90`).
- **Cross-model review**: Plans written by Gemini and docs/small changes written
  by grok are reviewed by Claude (`opus` via `review`).
- **Generic adapter trade-offs (`agy` and `grok`)**:
  - **Folder trust prompts**: `agy` and `grok` workers stop at their folder trust
    prompt in a new worktree. ACP does not answer it; a human must pre-trust the
    folder or approve it before launching.
  - **Prompt-enforced scope**: Both `agy` (`--mode accept-edits`) and `grok`
    (`--permission-mode acceptEdits`) run via `adapter: generic`, so
    `read_only` (`agy-think`) and `--paths` limits rely on brief compliance
    rather than native adapter sandboxing.
  - **No quota visibility**: `acp quota` only tracks `claude`; `agy` and `grok`
    report `quota Unknown` (`quota_ceiling_pct: 0`).
- **Concurrency limits**: `max_sessions: 2` for `agy` and `grok` (`3` for
  `claude`); launching more concurrent workers on a provider queues them (exit
  code `3`).
- **Per-machine drift**: Config lives in `~/.acp/config.yml`, so a fresh
  machine or unconfigured environment falls back to ACP's embedded Claude
  defaults until `~/.acp/config.yml` is populated.

## Alternatives considered
- **Everything on Claude**: Simplest operationally, but spends Claude's 5-hour
  and weekly quota on exploration, docs, and trivial edits.
- **Claude `fast` (`haiku`) for `writer` and `small` `implementer`**: Native
  adapter integration, but still consumes Claude's shared quota; `grok` avoids
  that cost.
- **Gemini (`agy-think`) or `grok` as `reviewer`**: Rejected even though
  `agy-think` is marked `access: read_only`. Review needs a different model
  family from the planner/author (Claude `opus` via `review`) and native
  read-only tool enforcement, which `adapter: generic` (`--mode accept-edits`)
  does not guarantee on its own.
- **Built-in `gemini` or `codex` adapters**: Built-in `gemini` remains
  `enabled: false` in favor of `agy`, and `codex` is left unrouted to avoid
  splitting quota and trust management across a fourth provider.
- **Repo-local routing config**: Rejected for now in favor of machine-local
  `~/.acp/config.yml` so CLI commands and `max_sessions` stay per-workstation.

## Verification
Run after any edit to `~/.acp/config.yml` or this ADR:

1. **Validate config syntax and generation**:
   - `acp config validate` -> exits `0` and prints `valid, generation <hash>`.
   - `acp config show -effective` -> confirms `scoring` bands (`small` 0–2,
     `normal` 3–6, `complex` 7–11, `complex_at_impact: 3`) and inherited
     `reviewer` routes (`[review]`).
2. **Preview all roles across all three complexity bands**:
   - `small` (default `total=0`):
     - `acp launch --preview explorer --text probe` -> `agy-think`
     - `acp launch --preview researcher --text probe` -> `agy`
     - `acp launch --preview designer --text probe` -> `agy`
     - `acp launch --preview writer --text probe` -> `grok`
     - `acp launch --preview implementer --text probe` -> `grok`
     - `acp launch --preview reviewer --text probe` -> `review`
   - `normal` (e.g. `--score scope=2,uncertainty=1`, `total=3`):
     - `explorer` -> `agy-think`, `researcher` -> `agy`, `designer` -> `agy`,
       `writer` -> `grok`, `implementer` -> `balanced`, `reviewer` -> `review`
   - `complex` (e.g. `--score impact=3`):
     - `explorer` -> `review`, `researcher` -> `deep`, `designer` -> `deep`,
       `writer` -> `balanced`, `implementer` -> `deep`, `reviewer` -> `review`
3. **Check quota and environment health**:
   - `acp quota` -> shows `claude` 5h/week percentages (`agy` and `grok` are
     omitted / `quota Unknown` in previews).
   - `acp doctor` -> confirms ACP environment health before launching workers.
