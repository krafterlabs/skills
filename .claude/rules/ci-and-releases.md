---
description: GitHub Actions workflows, required checks and release process
paths:
  - ".github/**"
  - "tools/check.sh"
---

# CI and releases

The `master` branch is protected: changes land by pull request, with one approval and a passing `ci-ok` check. The workflow in `ci.yml` is built so that this single check summarises everything else. Jobs run in parallel, every job has a timeout, workflow permissions default to read-only and are widened only on the one job that needs them, and a concurrency group cancels superseded runs of the same branch so that pushes in quick succession do not queue. Skipped jobs count as success for `ci-ok`; failed or cancelled ones do not.

Keep the pipeline fast. Python checks run on the oldest and newest supported interpreters in a matrix, the Claude Code CLI is installed at a pinned version from a cache, and the plugin-test job runs only when a change touches plugins, tools or the workflow itself. Never add a path filter to the workflow trigger, because a filtered workflow cannot report the required check and would block the merge. Pin third-party actions to a major version and let Dependabot propose updates.

Releases are per plugin. After bumping `version` in a plugin's `plugin.json`, regenerating the manifests and merging, push a tag named `<plugin>-v<version>`. The release workflow validates the repository, confirms that the tag matches that plugin's version, and creates the GitHub release. Merging to `master` is what publishes a change to anyone who added the marketplace; the tag adds a changelog and an immutable reference. Listing in Anthropic's official directory is a manual submission and is not part of CI.
