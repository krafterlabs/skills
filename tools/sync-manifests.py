#!/usr/bin/env python3
"""Generate per-platform manifests from plugins/*/plugin.json.

Usage: sync-manifests.py [--check]   (--check exits 1 on drift, writes nothing)
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLATFORMS = (".claude-plugin", ".cursor-plugin")
OWNER = {"name": "0xStackRover"}
MARKETPLACE_NAME = "krafterlabs"
DESCRIPTION = "Krafterlabs plugins and skills for Claude Code and Cursor, including the Krafterlabs band for the ACP control plane."


def render(obj):
    return json.dumps(obj, indent=2) + "\n"


def build():
    out = {}
    entries = {plat: [] for plat in PLATFORMS}
    for pj in sorted((ROOT / "plugins").glob("*/plugin.json")):
        pdir = pj.parent
        src = json.loads(pj.read_text())
        wanted = src.get("platforms")
        for plat in PLATFORMS:
            if wanted is not None and plat.strip(".").split("-")[0] not in wanted:
                continue
            m = {k: v for k, v in src.items() if k not in ("extensions", "platforms", "category")}
            if (pdir / "skills").is_dir():
                m.setdefault("skills", "./skills/")
            out[pdir / plat / "plugin.json"] = render(m)
            entries[plat].append({
                "name": src["name"],
                "source": f"./plugins/{pdir.name}",
                "description": src.get("description", ""),
                "version": src.get("version", "0.0.0"),
                **{k: src[k] for k in ("author", "license", "homepage", "repository", "keywords", "category") if k in src},
            })
    for plat in PLATFORMS:
        out[ROOT / plat / "marketplace.json"] = render(
            {"name": MARKETPLACE_NAME, "owner": OWNER, "description": DESCRIPTION, "plugins": entries[plat]})
    return out


def main():
    check = "--check" in sys.argv[1:]
    drift = []
    for path, content in build().items():
        current = path.read_text() if path.exists() else None
        if current != content:
            drift.append(path.relative_to(ROOT))
            if not check:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content)
    if check:
        if drift:
            print("Manifests out of sync; run python3 tools/sync-manifests.py:")
            for d in drift:
                print(f"  {d}")
            return 1
        print("Manifests in sync")
        return 0
    print(f"Wrote {len(drift)} file(s)" if drift else "Already up to date")
    return 0


if __name__ == "__main__":
    sys.exit(main())
