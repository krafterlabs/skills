#!/usr/bin/env python3
"""Summarise the visual system of an EXISTING codebase, deterministically. Stdlib, offline, read-only.

  audit_existing.py <project-dir> [--json]    full summary of what the code actually uses
  audit_existing.py <project-dir> --detect    one line: mode: new | refactor (and why)

Reads CSS/SCSS/HTML/JSX/TSX/Vue/Svelte/JS/TS files (prunes node_modules, build output, .git by
directory name relative to the project; max 2000 files, 1 MB each) and reports colours, fonts,
type sizes, spacing, radii, shadows, motion, breakpoints, custom properties and stack hints.
The result is compact on purpose (top entries only) so refactor work stays cheap.

Limits (by design, regex-based): hex colours only (no rgb()/hsl()/oklch()/Tailwind classes),
spacing in px only, no CSS-variable resolution. Treat counts as a map, not an inventory.
"""
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

EXTS = {".css", ".scss", ".less", ".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte", ".js", ".ts"}
UI_EXTS = {".css", ".scss", ".less", ".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte"}
SKIP = {"node_modules", ".git", "dist", "build", ".next", ".nuxt", "vendor", "coverage", "out",
        ".venv", "venv", "__pycache__", ".cache", "target"}
DESIGN_FILES = ("DESIGN.md", "PRODUCT.md", "tokens.json", "tailwind.config.js", "tailwind.config.ts")
MAX_FILES, MAX_BYTES, TOP = 2000, 1_000_000, 12


def iter_files(root, exts=EXTS):
    """Yield files under root, pruning SKIP directories (relative to root) before descending."""
    n = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP)
        for name in sorted(filenames):
            p = Path(dirpath) / name
            if p.suffix.lower() not in exts:
                continue
            try:
                if p.stat().st_size > MAX_BYTES:
                    continue
            except OSError:
                continue
            n += 1
            if n > MAX_FILES:
                return
            yield p


def detect(root):
    root = Path(root)
    for name in DESIGN_FILES:
        if (root / name).exists():
            return "refactor", f"found {name}"
    for p in iter_files(root, UI_EXTS):
        return "refactor", f"found UI file {p.relative_to(root)}"
    return "new", "no UI code, tokens or design docs found"


def norm_hex(h):
    h = h.lstrip("#").upper()
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return "#" + h[:6]


TIME = r"(?:\d*\.)?\d+m?s"


def audit(root):
    root = Path(root)
    c = {k: Counter() for k in ("hex", "font", "size", "space", "radius", "shadow", "duration", "easing", "bp", "var")}
    files = 0
    for p in iter_files(root):
        try:
            t = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        files += 1
        for h in re.findall(r"#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})\b", t):
            c["hex"][norm_hex(h)] += 1
        for f in re.findall(r"font-family\s*:\s*([^;}\n]+)", t):
            c["font"][f.strip().strip("'\"")[:60]] += 1
        for s in re.findall(r"font-size\s*:\s*((?:\d*\.)?\d+(?:px|rem|em))", t):
            c["size"][s] += 1
        for m in re.findall(r"(?:padding|margin|gap|row-gap|column-gap)(?:-[a-z]+)?\s*:\s*([^;}\n]+)", t):
            for v in re.findall(r"(?<![\w.-])((?:\d*\.)?\d+)px", m):
                c["space"][v + "px"] += 1
        for r in re.findall(r"border-radius\s*:\s*([^;}\n]+)", t):
            c["radius"][r.strip()[:30]] += 1
        for s in re.findall(r"box-shadow\s*:\s*([^;}\n]+)", t):
            c["shadow"][s.strip()[:60]] += 1
        for decl in re.findall(r"(?:transition|animation)[a-z-]*\s*:\s*([^;}\n]+)", t):
            for d in re.findall(r"(?<![\w.-])(" + TIME + r")\b", decl):
                c["duration"][d] += 1
        for e in re.findall(r"(cubic-bezier\([^)]*\)|ease-in-out|ease-in|ease-out|\bease\b|linear)", t):
            c["easing"][e] += 1
        for b in re.findall(r"@media[^{]*?\(\s*(?:min|max)-width\s*:\s*(\d+(?:px|em|rem))", t):
            c["bp"][b] += 1
        for v in re.findall(r"(--[a-zA-Z0-9_-]+)\s*:", t):
            c["var"][v] += 1
    stack = []
    pkg = root / "package.json"
    if pkg.exists():
        try:
            j = json.loads(pkg.read_text(encoding="utf-8"))
            deps = {**j.get("dependencies", {}), **j.get("devDependencies", {})}
            for name in ("react", "vue", "svelte", "next", "nuxt", "tailwindcss", "@mui/material",
                         "styled-components", "@emotion/react", "sass", "framer-motion", "motion", "recharts", "d3"):
                if name in deps:
                    stack.append(name)
        except (json.JSONDecodeError, OSError, AttributeError):
            pass
    for name in DESIGN_FILES:
        if (root / name).exists():
            stack.append(f"file:{name}")
    off_scale = sorted((v for v in c["space"] if v != "0px" and float(v[:-2]) % 4),
                       key=lambda v: (-c["space"][v], v))[:TOP]
    top = lambda k: c[k].most_common(TOP)
    return {
        "files_scanned": files,
        "stack_hints": stack,
        "colours_distinct": len(c["hex"]),
        "colours_top": top("hex"),
        "fonts": top("font"),
        "font_sizes_distinct": len(c["size"]),
        "font_sizes_top": top("size"),
        "spacing_px_top": top("space"),
        "spacing_off_4px_scale": off_scale,
        "radii": top("radius"),
        "shadows_distinct": len(c["shadow"]),
        "shadows_top": top("shadow"),
        "durations": top("duration"),
        "easings": top("easing"),
        "breakpoints": top("bp"),
        "custom_properties_distinct": len(c["var"]),
        "custom_properties_top": top("var"),
        "findings": findings(c),
    }


def findings(c):
    out = []
    if len(c["hex"]) > 25:
        out.append(f"{len(c['hex'])} distinct hex colours: palette is not systematic; consolidate into tokens")
    if len(c["size"]) > 10:
        out.append(f"{len(c['size'])} distinct font sizes: define a type scale of 6-8 steps")
    if len(c["shadow"]) > 5:
        out.append(f"{len(c['shadow'])} distinct shadows: define 2-3 elevation levels")
    if len(c["radius"]) > 6:
        out.append(f"{len(c['radius'])} distinct radii: define 3-4 radius tokens")
    if not c["var"]:
        out.append("no CSS custom properties: values are hard-coded, so tokens give the most leverage here")
    if len(c["easing"]) > 4:
        out.append("many different easings: define 2-3 motion curves")
    if len(c["duration"]) > 6:
        out.append(f"{len(c['duration'])} distinct durations: define a 4-5 step duration scale")
    return out


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 1 or not Path(args[0]).is_dir():
        print(__doc__)
        return 2
    if "--detect" in argv:
        mode, why = detect(args[0])
        print(f"mode: {mode} ({why})")
        return 0
    res = audit(args[0])
    if "--json" in argv:
        print(json.dumps(res, indent=2))
    else:
        for k, v in res.items():
            print(f"{k}: {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
