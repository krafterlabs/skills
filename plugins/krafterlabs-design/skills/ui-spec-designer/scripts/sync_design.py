#!/usr/bin/env python3
"""Generate the colors and rounded blocks of DESIGN.md front matter from tokens.json.

Deterministic: same tokens.json in, same bytes out. Stdlib only, offline. Do not hand-write these two
blocks; the validator compares them with tokens.json and fails on drift.

  sync_design.py <pack-dir>            rewrite the two blocks in DESIGN.md
  sync_design.py <pack-dir> --check    exit 1 if they are out of date
  sync_design.py <pack-dir> --print    print the generated blocks

Rules: colors come from color.light.* (name = path joined with dashes, `primary` = accent.base);
rounded comes from radius.* (name = last segment). Spacing, typography, motion and components stay
hand-written because their names are a design decision.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate import leaves, resolve  # noqa: E402


def generate(tokens):
    flat = {p: (leaf, typ) for p, leaf, typ in leaves(tokens)}
    colors = ["colors:"]
    primary = resolve(flat["color.light.accent.base"][0]["$value"], flat)
    colors.append(f'  primary: "{primary}"')
    for path in flat:
        if path.startswith("color.light."):
            name = path[len("color.light."):].replace(".", "-")
            colors.append(f'  {name}: "{resolve(flat[path][0]["$value"], flat)}"')
    rounded = ["rounded:"]
    for path in flat:
        if path.startswith("radius."):
            rounded.append(f"  {path[len('radius.'):]}: {resolve(flat[path][0]['$value'], flat)}")
    return colors, rounded


def replace_block(front, key, lines):
    pat = re.compile(rf"^{key}:\n(?:[ \t].*\n?)*", re.M)
    new = "\n".join(lines) + "\n"
    return pat.sub(lambda _m: new, front, count=1) if pat.search(front) else front.rstrip("\n") + "\n" + new


def main(argv):
    if not argv or argv[0].startswith("-"):
        print(__doc__)
        return 2
    pack = Path(argv[0])
    dp, tp = pack / "DESIGN.md", pack / "tokens.json"
    if not dp.exists() or not tp.exists():
        print("error: DESIGN.md and tokens.json must both exist", file=sys.stderr)
        return 2
    try:
        colors, rounded = generate(json.loads(tp.read_text(encoding="utf-8")))
    except (KeyError, ValueError, json.JSONDecodeError) as e:
        print(f"error: cannot generate from tokens.json: {e!r} (needs color.light.accent.base and valid aliases)", file=sys.stderr)
        return 1
    if "--print" in argv:
        print("\n".join(colors + rounded))
        return 0
    text = dp.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?\n)---\n", text, re.S)
    if not m:
        print("error: DESIGN.md needs YAML front matter between --- lines", file=sys.stderr)
        return 1
    front = replace_block(replace_block(m.group(1), "colors", colors), "rounded", rounded)
    out = "---\n" + front + "---\n" + text[m.end():]
    if "--check" in argv:
        if out != text:
            print("DESIGN.md colors/rounded are out of date: run sync_design.py")
            return 1
        print("in sync")
        return 0
    if out != text:
        dp.write_text(out, encoding="utf-8")
        print("DESIGN.md colors and rounded regenerated")
    else:
        print("already in sync")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
