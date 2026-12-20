#!/usr/bin/env python3
"""Create <out>/<slug>/ from assets/. Deterministic, offline, never overwrites.

  scaffold.py <slug> [--surface tui] [--out design]   -> design/<slug>/
  scaffold.py --flat --out <folder>       -> files directly in <folder> (slug not needed)

<out> is resolved against the current directory and must stay inside it. The assets hold a complete
SAMPLE pack; every file carries the marker "ui-spec-designer:sample", and validate.py fails until
the markers are gone, so sample content cannot ship by accident.
"""
import argparse
import json
import re
import shutil
import sys
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
SURFACES = json.loads((Path(__file__).resolve().parent / "surfaces.json").read_text(encoding="utf-8"))
FILES = ["PROMPT.md", "DESIGN.md", "DESIGN-SYSTEM.md", "tokens.json", "UX-SPEC.md", "AGENT-BRIEF.md", "preview.html"]


def main(argv):
    ap = argparse.ArgumentParser(description="Create a spec pack from the sample assets.")
    ap.add_argument("slug", nargs="?", help="lowercase letters, digits, dashes (max 49 chars); not used with --flat")
    ap.add_argument("--out", default="design", help="output folder relative to the current directory (default: design)")
    ap.add_argument("--surface", choices=sorted(SURFACES), default="dashboard", help="what is being designed; sets which token groups are optional (default: dashboard)")
    ap.add_argument("--flat", action="store_true", help="write the files directly into --out instead of --out/<slug>")
    args = ap.parse_args(argv)
    if args.flat:
        if args.slug:
            print("error: --flat takes no slug; the folder is --out", file=sys.stderr)
            return 2
    elif not args.slug:
        print("error: a slug is required (or use --flat --out <folder>)", file=sys.stderr)
        return 2
    elif not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,48}", args.slug):
        print(f"error: invalid slug '{args.slug}' (lowercase letters, digits, dashes; must start with a letter or digit)", file=sys.stderr)
        return 2
    root = Path.cwd().resolve()
    dest = (root / args.out).resolve() if args.flat else (root / args.out / args.slug).resolve()
    if root not in dest.parents:
        print(f"error: --out must stay inside the current directory ({root})", file=sys.stderr)
        return 2
    if dest.exists() and (not args.flat or any(dest.iterdir())):
        print(f"error: refusing to overwrite {dest.relative_to(root)}", file=sys.stderr)
        return 1
    dest.mkdir(parents=True, exist_ok=True)
    for f in FILES:
        shutil.copy2(ASSETS / f, dest / f)
    if args.surface == "console":  # an app shell, not the top-bar bento sample
        shutil.copy2(ASSETS / "preview-app-shell.html", dest / "preview.html")
    tp = dest / "tokens.json"
    tp.write_text(tp.read_text(encoding="utf-8").replace('"surface": "dashboard"', f'"surface": "{args.surface}"', 1), encoding="utf-8")
    print(f"created {dest.relative_to(root)} with {len(FILES)} sample files; replace every sample value, then run validate.py")
    opt = SURFACES[args.surface]["optional_groups"]
    print(f"surface {args.surface}: read {SURFACES[args.surface]['playbook']}" + (f"; token groups you may omit: {', '.join(opt)}" if opt else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
