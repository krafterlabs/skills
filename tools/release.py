#!/usr/bin/env python3
"""Release helpers for the CI workflows. Standard library only.

  release.py pending             print "<tag> <plugin> <version>" for every plugin
                                 version that has no git tag yet
  release.py check-bump BASE     exit 1 if a plugin's shipped files changed since
                                 git ref BASE but its plugin.json version did not rise
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEMVER = re.compile(r"^(\d+)\.(\d+)\.(\d+)")
# Changes under a plugin that do not ship behaviour and so need no version bump.
IGNORED_SUFFIXES = (".md", ".test.ts", ".test.tsx")
IGNORED_PARTS = (".claude-plugin", ".cursor-plugin", "tests")


def parse(version):
    m = SEMVER.match(version or "")
    return tuple(int(x) for x in m.groups()) if m else None


def plugin_versions(root=None):
    root = root or ROOT
    out = {}
    for pj in sorted((root / "plugins").glob("*/plugin.json")):
        out[pj.parent.name] = json.loads(pj.read_text()).get("version", "")
    return out


def pending(versions, tags):
    """Tags that should exist for the current versions but do not."""
    return [(f"{n}-v{v}", n, v) for n, v in sorted(versions.items()) if v and f"{n}-v{v}" not in set(tags)]


def changed_plugins(files):
    """Plugin names whose shipped (non-doc, non-test, non-generated) files changed."""
    names = set()
    for f in files:
        parts = f.split("/")
        if len(parts) < 3 or parts[0] != "plugins":
            continue
        if f.endswith(IGNORED_SUFFIXES) or any(p in IGNORED_PARTS for p in parts[2:]):
            continue
        names.add(parts[1])
    return names


def unbumped(files, base_versions, head_versions):
    """Plugins that changed, existed at base, and whose version did not rise."""
    bad = []
    for name in sorted(changed_plugins(files)):
        if name not in head_versions or name not in base_versions:
            continue  # deleted or brand new: nothing to bump
        old, new = parse(base_versions[name]), parse(head_versions[name])
        if old is None or new is None or new <= old:
            bad.append((name, base_versions[name], head_versions[name]))
    return bad


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout


def base_versions_at(ref):
    out = {}
    for path in git("ls-tree", "-r", "--name-only", ref, "plugins/").splitlines():
        if re.fullmatch(r"plugins/[^/]+/plugin\.json", path):
            out[path.split("/")[1]] = json.loads(git("show", f"{ref}:{path}")).get("version", "")
    return out


def main(argv):
    if argv[:1] == ["pending"]:
        for tag, name, version in pending(plugin_versions(), git("tag").split()):
            print(tag, name, version)
        return 0
    if len(argv) == 2 and argv[0] == "check-bump":
        files = git("diff", "--name-only", argv[1], "HEAD").splitlines()
        bad = unbumped(files, base_versions_at(argv[1]), plugin_versions())
        for name, old, new in bad:
            print(f"ERROR plugin '{name}' changed but version is still {new} (base {old}); "
                  f"bump it in plugins/{name}/plugin.json so installed copies update")
        return 1 if bad else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
