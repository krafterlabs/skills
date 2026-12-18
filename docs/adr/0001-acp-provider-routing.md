# ADR 0001: ACP provider routing

## Status
Accepted

## Context
This repo's work is delegated between coding agents through ACP
(`acp launch`). Three providers are available: Claude, Gemini (`agy`,
`gemini-4-hydrogen-medium`) and grok (`grok-4.7`). By default ACP routes every
role to Claude, so Gemini and grok are never used unless routes say so.

## Decision
Routes live in `~/.acp/config.yml` (per machine, not in this repo):

| Role | Small | Normal | Complex |
|---|---|---|---|
| explorer | Gemini (read-only `agy-think`) | Gemini (read-only) | Claude |
| researcher, designer | Gemini | Gemini | Claude |
| writer (docs, ADRs) | grok | grok | Claude |
| implementer | grok | Claude | Claude |
| reviewer | Claude | Claude | Claude |

Every route falls back to Claude `balanced`.

Rules:
- Gemini does the thinking: exploring, research, design, plans.
- grok implements only docs, ADRs and basic changes with no complex logic,
  and only after a Gemini-written plan covers the change in depth.
- Reviewers are Claude, so a different model checks the work than wrote it.
- A worker's write scope (`--paths`) is limited to the files its plan names.

## Consequences
- Cheaper models take the low-risk work; Claude keeps logic and review.
- Gemini and grok workers stop at their folder trust prompt in a new
  worktree. ACP does not answer it; a human must trust the folder (or
  pre-trust it in the provider's settings) before launching.
- Quota for Gemini and grok is unknown to `acp quota`.
- Config is per machine, so a fresh checkout routes to Claude until
  `~/.acp/config.yml` is set up as above.

## Alternatives considered
- Everything on Claude: simplest, but spends the weekly quota on trivial work.
- grok or Gemini reviewing: rejected for now; their profiles are
  `scoped_write`, and review should be independent and read-only.

## Verification
- `acp config validate`
- `acp launch --preview <role> --text probe` shows the chosen provider.
- `python3 tools/validate.py` and `python3 tools/sync-manifests.py --check`
