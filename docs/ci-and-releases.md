# CI and releases

## CI

Pull requests run `ci.yml`: Python checks on 3.10 and 3.13, and the plugin job (Claude Code CLI pinned and cached) whenever plugins, tools or workflows changed. The `ci-ok` job summarises them and is the single required check on `master`, which also needs one approval; the `approve` job supplies it for same-repo pull requests once `ci-ok` passes. A new push to a pull request cancels that branch's earlier run; runs on `master` each get their own group, so one never cancels another that may be releasing. Dependabot keeps the actions up to date.

Run the same checks locally with `tools/check.sh`.

## Releases

Releases are automatic. To ship a change to a plugin, bump `version` in its `plugin.json`, run `python3 tools/sync-manifests.py` and merge. On every push to `master`, the `release` job in `ci.yml` waits for `ci-ok` (so nothing is validated twice), then tags `<plugin>-v<version>` and publishes a GitHub release for any version that has no tag yet. The job runs one at a time and checks out with `fetch-depth: 0`: `tools/release.py pending` reads git tags, and a shallow checkout has none, which once made it re-release `acp-v0.1.0` and fail with `tag_name already exists`. Nobody pushes tags by hand. CI fails a pull request that changes a plugin's shipped files (not docs or tests) without raising its version, because Claude Code detects updates by that version.

Listing in Anthropic's official directory is a manual submission and is not part of CI.
