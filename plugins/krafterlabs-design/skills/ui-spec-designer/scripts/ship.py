#!/usr/bin/env python3
"""Pack a finished design pack into one shareable archive. Only on request. Stdlib, offline, never uploads.

  ship.py <pack> [--stack NAME] [--out FILE]

Runs validate.py first and stops on any failure. Writes <slug>-design-pack.zip (or --out) holding
PROMPT.md, AGENT-BRIEF.md, DESIGN.md, DESIGN-SYSTEM.md, UX-SPEC.md, a minified tokens.json and
MANIFEST.json (files with size and sha256, read order, stack, skill version). preview.html is left out
when it inlines a large script (a bundled library); otherwise it is included. The report says which.
Output is reproducible: fixed file order, fixed zip timestamps, no wall-clock date (set
SOURCE_DATE_EPOCH to record one). This is the only step that compresses.
"""
import argparse
import hashlib
import json
import os
import re
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from validate import validate  # noqa: E402

ORDER = ["PROMPT.md", "AGENT-BRIEF.md", "DESIGN.md", "DESIGN-SYSTEM.md", "UX-SPEC.md", "tokens.json", "preview.html"]
BIG_SCRIPT = 20_000
FIXED_TIME = (1980, 1, 1, 0, 0, 0)


def skill_version():
    m = re.search(r'^\s+version:\s*"?([\w.+-]+)', (HERE.parent / "SKILL.md").read_text(encoding="utf-8"), re.M)
    return m.group(1) if m else "unknown"


def collect(pack):
    """(name, bytes) in read order, plus a note about preview.html."""
    files, note = [], "preview.html included"
    for n in ORDER:
        data = (pack / n).read_bytes()
        if n == "tokens.json":
            data = json.dumps(json.loads(data.decode("utf-8")), separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        if n == "preview.html":
            scripts = re.findall(rb"<script[^>]*>(.*?)</script>", data, re.S | re.I)
            if any(len(s) > BIG_SCRIPT for s in scripts):
                note = "preview.html left out: it inlines a large script (a bundled library); build it from the source"
                continue
        files.append((n, data))
    return files, note


def build(pack, stack=None, out=None):
    pack = Path(pack)
    rep = validate(pack)
    if rep.failed:
        rep.print()
        return None, "validation failed; nothing written"
    files, note = collect(pack)
    manifest = {"pack": pack.resolve().name, "skill_version": skill_version(), "stack": stack or "unspecified",
                "read_order": [n for n, _ in files],
                "files": [{"name": n, "bytes": len(d), "sha256": hashlib.sha256(d).hexdigest()} for n, d in files]}
    epoch = os.environ.get("SOURCE_DATE_EPOCH")
    if epoch and epoch.isdigit():
        manifest["date"] = datetime.fromtimestamp(int(epoch), timezone.utc).strftime("%Y-%m-%d")
    dest = Path(out) if out else Path(f"{manifest['pack']}-design-pack.zip")
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as z:
        for n, d in files + [("MANIFEST.json", (json.dumps(manifest, indent=2) + "\n").encode("utf-8"))]:
            zi = zipfile.ZipInfo(n, FIXED_TIME)
            zi.compress_type, zi.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
            z.writestr(zi, d)
    return dest, note


def main(argv):
    ap = argparse.ArgumentParser(description="Archive a validated design pack as one zip.")
    ap.add_argument("pack")
    ap.add_argument("--stack")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    if not Path(a.pack).is_dir():
        print(f"error: {a.pack} is not a directory", file=sys.stderr)
        return 2
    dest, note = build(a.pack, a.stack, a.out)
    if dest is None:
        print(note, file=sys.stderr)
        return 1
    print(f"wrote {dest} ({dest.stat().st_size} bytes); {note}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
