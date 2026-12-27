---
description: GitHub Actions workflows, required checks and release process
paths:
  - ".github/**"
  - "tools/check.sh"
---

# CI and releases

The `master` branch is protected: changes land by pull request, with one approval and a passing `ci-ok` check. The workflow in `ci.yml` is built so that this single check summarises everything else. Jobs run in parallel, every job has a timeout, workflow permissions default to read-only and are widened only on the one job that needs them, and a concurrency group cancels superseded runs of the same branch so that pushes in quick succession do not queue. Skipped jobs count as success for `ci-ok`; failed or cancelled ones do not.

Keep the pipeline fast. Python checks run on the oldest and newest supported interpreters in a matrix, the Claude Code CLI is installed at a pinned version from a cache, and the plugin-test job runs only when a change touches plugins, tools or the workflow itself. Never add a path filter to the workflow trigger, because a filtered workflow cannot report the required check and would block the merge. Pin third-party actions to a full commit SHA with the version in a comment, and let Dependabot propose updates. No workflow approves a pull request: the approval comes from a person. Checkouts set `persist-credentials: false`.

Releases are automatic. Bump `version` in a plugin's `plugin.json`, regenerate the manifests and merge; the release workflow runs on every push to `master`, repeats the validator, the sync check and the Python tests, and then creates the tag `<plugin>-v<version>` and a GitHub release for any plugin version that has no tag yet. Nobody pushes tags by hand. A pull request that changes a plugin's shipped files without raising its version fails the `changes` job, because Claude Code detects updates by comparing versions and an unbumped change would never reach installed copies. Documentation, tests and generated manifests do not need a bump.

Merging to `master` publishes a change to anyone who added the marketplace, and users receive it through Claude Code's marketplace auto-update or an explicit `plugin update`. Auto-update is a setting on each user's own installation, so the repository cannot switch it on for them; the README tells users how. Listing in Anthropic's official directory is a manual submission and is not part of CI.
