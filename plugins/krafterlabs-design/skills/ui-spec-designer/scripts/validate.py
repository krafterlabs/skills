#!/usr/bin/env python3
"""Validate a ui-spec-designer pack. Stdlib only, offline, no network.

Usage:
  validate.py <pack-dir>     check DESIGN.md, DESIGN-SYSTEM.md, tokens.json, UX-SPEC.md, AGENT-BRIEF.md, preview.html
  validate.py --selftest     validate assets/ and prove the checks catch broken packs

Exit code 0 = pass (warnings allowed), 1 = at least one FAIL.
"""
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
DTCG_TYPES = {"color", "dimension", "fontFamily", "fontWeight", "duration", "cubicBezier",
              "number", "shadow", "strokeStyle", "border", "transition", "gradient", "typography"}
REQUIRED_TOKEN_GROUPS = ["color", "font", "space", "radius", "shadow", "motion"]
EXT_KEY = "com.krafterlabs.ui-spec-designer"
SURFACES = json.loads((SKILL_DIR / "scripts" / "surfaces.json").read_text(encoding="utf-8"))
SAMPLE_MARKER = "ui-spec-designer:sample"
TOKEN_HEX = re.compile(r"^#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")  # DTCG draft: 6 or 8 hex digits
REQUIRED_PAIRS = [("text.primary", "bg.base"), ("text.muted", "bg.base"),
                  ("accent.on", "accent.base"), ("focus.ring", "bg.base")]
HEX = re.compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")
ALIAS = re.compile(r"^\{([^{}]+)\}$")

DESIGN_SECTIONS = [  # (canonical, aliases) in the order the Google spec requires
    ("Overview", {"overview", "brand & style"}),
    ("Colors", {"colors"}),
    ("Typography", {"typography"}),
    ("Layout", {"layout", "layout & spacing"}),
    ("Elevation & Depth", {"elevation & depth", "elevation"}),
    ("Shapes", {"shapes"}),
    ("Motion & Micro-interaction", {"motion & micro-interaction", "motion & micro-interactions", "motion"}),
    ("Voice & Content Strategy", {"voice & content strategy"}),
    ("Components", {"components"}),
    ("Do's and Don'ts", {"do's and don'ts", "dos and don'ts"}),
]
# Motion and Voice are this skill's extensions, not confirmed alpha-spec sections: allowed, never required.
DESIGN_REQUIRED = {"Overview", "Colors", "Typography", "Layout", "Components", "Do's and Don'ts"}
UX_REQUIRED = ["Usage scene", "Top jobs", "Flows", "Screens and layout", "States",
               "Interaction and motion", "Accessibility", "Content and voice", "Build notes"]
SYSTEM_REQUIRED = ["File structure", "Variables", "Styles", "Layout grids", "Naming conventions",
                   "Components", "Patterns and widgets", "Screens", "Handoff"]
PACK_FILES = ("PROMPT.md", "DESIGN.md", "DESIGN-SYSTEM.md", "UX-SPEC.md", "AGENT-BRIEF.md", "tokens.json", "preview.html")


class Report:
    def __init__(self):
        self.items = []

    def fail(self, where, msg):
        self.items.append(("FAIL", where, msg))

    def warn(self, where, msg):
        self.items.append(("WARN", where, msg))

    @property
    def failed(self):
        return any(k == "FAIL" for k, _, _ in self.items)

    def print(self):
        for kind, where, msg in self.items:
            print(f"{kind}  {where}: {msg}")
        fails = sum(1 for k, _, _ in self.items if k == "FAIL")
        warns = sum(1 for k, _, _ in self.items if k == "WARN")
        print(f"{'FAIL' if fails else 'PASS'}: {fails} failure(s), {warns} warning(s)")


# ---------- tokens ----------

def leaves(node, path=(), inherited=None):
    """Yield (dotted_path, leaf_dict, effective_type) for every DTCG token."""
    if not isinstance(node, dict):
        return
    t = node.get("$type", inherited)
    if "$value" in node:
        yield ".".join(path), node, t
        return
    for k, v in node.items():
        if k.startswith("$"):
            continue
        yield from leaves(v, path + (k,), t)


def resolve(value, flat, seen=()):
    if isinstance(value, str):
        m = ALIAS.match(value)
        if m:
            ref = m.group(1)
            if ref in seen:
                raise ValueError(f"alias cycle at {ref}")
            if ref not in flat:
                raise ValueError(f"alias {{{ref}}} does not resolve")
            return resolve(flat[ref][0]["$value"], flat, seen + (ref,))
    return value


def luminance(hexval):
    h = hexval.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def contrast(a, b):
    la, lb = luminance(a), luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def check_tokens(pack, rep):
    p = pack / "tokens.json"
    if not p.exists():
        rep.fail("tokens.json", "missing")
        return None
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        rep.fail("tokens.json", f"invalid JSON: {e}")
        return None
    if not isinstance(data, dict):
        rep.fail("tokens.json", "top level must be a JSON object")
        return None
    ext0 = data.get("$extensions")
    mine0 = ext0.get(EXT_KEY) if isinstance(ext0, dict) else None
    surface = mine0.get("surface") if isinstance(mine0, dict) else None
    optional = set()
    if surface is not None:
        if surface not in SURFACES:
            rep.fail("tokens.json", f"unknown surface {surface!r}; use one of {sorted(SURFACES)}")
        else:
            optional = set(SURFACES[surface]["optional_groups"])
    for g in REQUIRED_TOKEN_GROUPS:
        if g not in data and g not in optional:
            rep.fail("tokens.json", f"missing required group '{g}'" + ("" if surface else " (declare a surface to make some groups optional)"))
    col = data.get("color")
    if isinstance(col, dict):
        if not isinstance(col.get("palette"), dict):
            rep.fail("tokens.json", "color.palette missing: define primitives there and alias them from color.light / color.dark")
        else:
            for mode in ("light", "dark"):
                lits = [k for k, v, _ in ((".".join(pp), lf, ty) for pp, lf, ty in leaves(col.get(mode, {})))
                        if isinstance(v, str) and not v.startswith("{")]
                if lits:
                    rep.warn("tokens.json", f"color.{mode}.{lits[0]} (and {len(lits) - 1} more) is a literal; alias a color.palette token instead")
    flat = {}
    for path, leaf, typ in leaves(data):
        flat[path] = (leaf, typ)
        if typ is None:
            rep.fail("tokens.json", f"{path}: no $type (set it on the token or an ancestor group)")
        elif typ not in DTCG_TYPES:
            rep.fail("tokens.json", f"{path}: unknown $type '{typ}'")
    for path, (leaf, typ) in flat.items():
        try:
            val = resolve(leaf["$value"], flat)
        except ValueError as e:
            rep.fail("tokens.json", f"{path}: {e}")
            continue
        if typ == "color" and not (isinstance(val, str) and TOKEN_HEX.match(val)):
            rep.fail("tokens.json", f"{path}: color must be a 6 or 8 digit hex string, got {val!r}")
        if typ == "dimension" and not (isinstance(val, str) and re.match(r"^-?\d+(\.\d+)?(px|rem|em)$", val)):
            rep.fail("tokens.json", f"{path}: dimension needs px/rem/em, got {val!r}")
        if typ == "duration" and not (isinstance(val, str) and re.match(r"^\d+(\.\d+)?ms$", val)):
            rep.fail("tokens.json", f"{path}: duration needs ms, got {val!r}")
        if typ == "cubicBezier" and not (isinstance(val, list) and len(val) == 4
                                         and all(isinstance(x, (int, float)) for x in val)):
            rep.fail("tokens.json", f"{path}: cubicBezier needs 4 numbers")

    def mode(m):
        return {k[len(f"color.{m}."):]: v for k, v in flat.items() if k.startswith(f"color.{m}.")}

    light, dark = mode("light"), mode("dark")
    if not light or not dark:
        rep.fail("tokens.json", "color needs both 'light' and 'dark' groups")
    elif set(light) != set(dark):
        diff = sorted(set(light) ^ set(dark))
        rep.fail("tokens.json", f"light/dark colour keys differ: {diff}")
    if "motion" not in optional or "motion" in data:
        if not any(k.startswith("motion.duration.") for k in flat):
            rep.fail("tokens.json", "motion.duration.* tokens missing")
        if not any(k.startswith("motion.easing.") for k in flat):
            rep.fail("tokens.json", "motion.easing.* tokens missing")

    ext = data.get("$extensions")
    mine = ext.get(EXT_KEY) if isinstance(ext, dict) else None
    pairs = mine.get("contrastPairs") if isinstance(mine, dict) else None
    if not isinstance(pairs, list) or not pairs:
        rep.fail("tokens.json", f"$extensions.{EXT_KEY}.contrastPairs missing (declare text/background pairs)")
    elif light and dark:
        declared = set()
        for entry in pairs:
            ok = (isinstance(entry, list) and len(entry) == 3 and isinstance(entry[0], str)
                  and isinstance(entry[1], str) and isinstance(entry[2], (int, float)) and not isinstance(entry[2], bool))
            if not ok:
                rep.fail("tokens.json", f"malformed contrast pair {entry!r}; expected [foreground, background, minimum]")
                continue
            fg, bg, need = entry
            declared.add((fg, bg))
            floor = 4.5 if fg.startswith("text.") else 3.0
            if need < floor:
                rep.fail("tokens.json", f"contrast pair {fg}/{bg}: minimum {need} is below the floor {floor}")
                need = floor
            for name, group in (("light", light), ("dark", dark)):
                if fg not in group or bg not in group:
                    rep.fail("tokens.json", f"contrast pair {fg}/{bg} not defined in {name}")
                    continue
                try:
                    f = resolve(group[fg][0]["$value"], flat)
                    b = resolve(group[bg][0]["$value"], flat)
                except ValueError as e:
                    rep.fail("tokens.json", str(e))
                    continue
                if not (isinstance(f, str) and isinstance(b, str) and HEX.match(f) and HEX.match(b)):
                    continue
                if len(f) == 9 or len(b) == 9:
                    rep.fail("tokens.json", f"contrast pair {fg}/{bg} ({name}) uses alpha; use opaque colours for contrast pairs")
                    continue
                ratio = contrast(f, b)
                if ratio + 1e-9 < need:
                    rep.fail("tokens.json", f"{name} contrast {fg} on {bg} = {ratio:.2f}:1, needs {need}:1")
        for fg, bg in REQUIRED_PAIRS:
            if (fg, bg) not in declared:
                rep.fail("tokens.json", f"required contrast pair {fg}/{bg} is not declared")
    return flat


# ---------- DESIGN.md ----------

def parse_yaml_subset(text, rep, where):
    """Tiny parser for the DESIGN.md token YAML: nested maps, scalar leaves."""
    root = {}
    stack = [(-1, root)]
    for raw in text.splitlines():
        line = raw.split(" #")[0].rstrip() if not raw.strip().startswith("#") else ""
        if not line.strip():
            continue
        indent = len(line) - len(line.lstrip(" "))
        m = re.match(r"^\s*([^:]+?):\s*(.*)$", line)
        if not m:
            rep.fail(where, f"cannot parse front matter line: {raw!r}")
            continue
        key, val = m.group(1).strip().strip("\"'"), m.group(2).strip()
        while stack and stack[-1][0] >= indent:
            stack.pop()
        parent = stack[-1][1]
        if key in parent:
            rep.fail(where, f"duplicate key '{key}'")
        if val == "":
            parent[key] = {}
            stack.append((indent, parent[key]))
        else:
            parent[key] = val.strip("\"'")
    return root


def flatten(tree, path=()):
    for k, v in tree.items():
        if isinstance(v, dict):
            yield from flatten(v, path + (k,))
        else:
            yield ".".join(path + (k,)), v


def check_design(pack, rep, tok_flat):
    p = pack / "DESIGN.md"
    if not p.exists():
        rep.fail("DESIGN.md", "missing")
        return
    text = p.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        rep.fail("DESIGN.md", "needs YAML front matter between --- lines")
        return
    tree = parse_yaml_subset(m.group(1), rep, "DESIGN.md")
    if "name" not in tree:
        rep.fail("DESIGN.md", "front matter needs 'name'")
    for key in ("colors", "typography", "spacing", "rounded", "components"):
        if key not in tree:
            rep.fail("DESIGN.md", f"front matter missing '{key}'")
    if "colors" in tree and "primary" not in tree["colors"]:
        rep.fail("DESIGN.md", "colors.primary is required by the DESIGN.md spec")
    paths = dict(flatten(tree))
    group_paths = set()
    def collect(t, path=()):
        for k, v in t.items():
            group_paths.add(".".join(path + (k,)))
            if isinstance(v, dict):
                collect(v, path + (k,))
    collect(tree)
    for ref in re.findall(r"\{([a-zA-Z0-9_.\-]+)\}", m.group(1)):
        if ref not in group_paths:
            rep.fail("DESIGN.md", f"broken token reference {{{ref}}}")
        elif not ref.startswith(("typography.", "components.")) and ref not in paths:
            rep.fail("DESIGN.md", f"reference {{{ref}}} points to a group, not a value")
    for path, val in paths.items():
        if path.startswith("colors.") and not HEX.match(val):
            rep.fail("DESIGN.md", f"{path}: use hex colours, got {val!r}")
    # sections: order, duplicates, required
    body = text[m.end():]
    seen, order = [], []
    for h in re.findall(r"^## (.+?)\s*$", body, re.M):
        canon = next((c for c, al in DESIGN_SECTIONS if h.strip().lower() in al), None)
        if canon is None:
            rep.warn("DESIGN.md", f"unknown section '## {h}' (spec sections only)")
            continue
        if canon in seen:
            rep.fail("DESIGN.md", f"duplicate section '{canon}'")
        seen.append(canon)
        order.append([c for c, _ in DESIGN_SECTIONS].index(canon))
    if order != sorted(order):
        rep.fail("DESIGN.md", "sections are out of the spec's required order")
    for req in DESIGN_REQUIRED:
        if req not in seen:
            rep.fail("DESIGN.md", f"missing required section '## {req}'")
    # parity with tokens.json (light mode): colours by name, radii by name, spacing and font sizes by value
    if tok_flat:
        def tv(key):
            try:
                return str(resolve(tok_flat[key][0]["$value"], tok_flat))
            except ValueError:
                return None  # already reported by check_tokens
        for path, val in paths.items():
            if path.startswith("colors."):
                name = path[len("colors."):]
                name = "accent.base" if name == "primary" else name.replace("-", ".")
                tk = f"color.light.{name}"
                if tk in tok_flat and tv(tk) and tv(tk).lower() != val.lower():
                    rep.fail("DESIGN.md", f"{path}={val} differs from tokens.json {tk}={tv(tk)}")
            elif path.startswith("rounded."):
                tk = "radius." + path[len("rounded."):]
                if tk in tok_flat and tv(tk) and tv(tk) != val:
                    rep.fail("DESIGN.md", f"{path}={val} differs from tokens.json {tk}={tv(tk)}")
        spaces = {tv(k) for k in tok_flat if k.startswith("space.")}
        sizes = {tv(k) for k in tok_flat if k.startswith("font.size.")}
        for path, val in paths.items():
            if path.startswith("spacing.") and val not in spaces:
                rep.fail("DESIGN.md", f"{path}={val} is not a value of any tokens.json space.* token")
            if path.endswith(".fontSize") and val not in sizes:
                rep.fail("DESIGN.md", f"{path}={val} is not a value of any tokens.json font.size.* token")


# ---------- UX-SPEC / AGENT-BRIEF ----------

def check_system(pack, rep):
    sp = pack / "DESIGN-SYSTEM.md"
    if not sp.exists():
        rep.fail("DESIGN-SYSTEM.md", "missing")
        return
    text = sp.read_text(encoding="utf-8")
    heads = [h.strip().lower() for h in re.findall(r"^## (.+?)\s*$", text, re.M)]
    for req in SYSTEM_REQUIRED:
        if req.lower() not in heads:
            rep.fail("DESIGN-SYSTEM.md", f"missing section '## {req}'")
    for sec in ("Variables", "Screens"):
        body = re.search(rf"^## {sec}\s*\n(.*?)(?=^## |\Z)", text, re.S | re.M | re.I)
        if body and not all(w in body.group(1) for w in ("Light", "Dark")):
            rep.fail("DESIGN-SYSTEM.md", f"section '## {sec}' must cover both Light and Dark: every layout is designed in both themes")
    dp = pack / "DESIGN.md"
    if dp.exists():
        m = re.match(r"^---\n(.*?)\n---\n", dp.read_text(encoding="utf-8"), re.S)
        block = re.search(r"^components:\n((?:[ \t]+.*\n?|\n)*)", m.group(1) + "\n", re.M) if m else None
        keys = re.findall(r"^  ([A-Za-z0-9_-]+):\s*$", block.group(1), re.M) if block else []
        for k in keys:
            if f"`{k}`" not in text:
                rep.fail("DESIGN-SYSTEM.md", f"component '{k}' from DESIGN.md is not listed as `{k}` in the Components table")


def check_markdown(pack, rep):
    ux = pack / "UX-SPEC.md"
    if not ux.exists():
        rep.fail("UX-SPEC.md", "missing")
    else:
        heads = [h.strip().lower() for h in re.findall(r"^## (.+?)\s*$", ux.read_text(encoding="utf-8"), re.M)]
        for req in UX_REQUIRED:
            if req.lower() not in heads:
                rep.fail("UX-SPEC.md", f"missing section '## {req}'")
    br = pack / "AGENT-BRIEF.md"
    if not br.exists():
        rep.fail("AGENT-BRIEF.md", "missing")
    else:
        t = br.read_text(encoding="utf-8")
        for needle in ("DESIGN.md", "DESIGN-SYSTEM.md", "tokens.json", "UX-SPEC.md", "preview.html"):
            if needle not in t:
                rep.fail("AGENT-BRIEF.md", f"does not mention {needle}")
    check_prompt(pack, rep)
    check_system(pack, rep)
    for f in ("PROMPT.md", "DESIGN.md", "DESIGN-SYSTEM.md", "UX-SPEC.md", "AGENT-BRIEF.md"):
        fp = pack / f
        if fp.exists() and re.search(r"(?i:lorem ipsum)|\b(?:TODO|TBD)\b|\{\{.*?\}\}|\[\[.*?\]\]", fp.read_text(encoding="utf-8")):
            rep.fail(f, "contains placeholder text (lorem ipsum / TODO / TBD / {{ }})")


def check_prompt(pack, rep):
    """PROMPT.md is the entry point: it must exist, and every file it names must exist and every pack file must be named."""
    pp = pack / "PROMPT.md"
    if not pp.exists():
        rep.fail("PROMPT.md", "missing (the single entry file an AI reads first)")
        return
    t = pp.read_text(encoding="utf-8")
    named = set(re.findall(r"`([A-Za-z0-9_-]+\.(?:md|json|html))`", t))
    for n in sorted(named - {"index.md"}):
        if n in PACK_FILES or "/" in n:
            continue
        if not (pack / n).exists():
            rep.fail("PROMPT.md", f"names {n}, which is not in the pack")
    for n in PACK_FILES:
        if n != "PROMPT.md" and n not in named:
            rep.fail("PROMPT.md", f"does not name {n} in the read order")
    for needle in ("Target stack", "Definition of done", "AGENT-BRIEF.md"):
        if needle not in t:
            rep.fail("PROMPT.md", f"missing '{needle}'")


# ---------- preview.html ----------

def check_preview(pack, rep, tok_flat):
    p = pack / "preview.html"
    if not p.exists():
        rep.fail("preview.html", "missing")
        return
    html = p.read_text(encoding="utf-8")
    if len(html.encode()) > 300_000:
        rep.warn("preview.html", "larger than 300 KB")
    stripped = html.replace("http://www.w3.org/", "")
    for m in re.finditer(r"https?://[^\s\"')<>]+", stripped):
        rep.fail("preview.html", f"external URL '{m.group(0)[:60]}' (must be fully offline)")
    for pat, label in ((r"<link[^>]+rel=[\"']?(stylesheet|preload|prefetch|preconnect)", "<link> resource"),
                       (r"<script[^>]+src=", "<script src>"),
                       (r"@import", "@import"),
                       (r"(?:src|href|action)=[\"']//", "protocol-relative URL"),
                       (r"<(?:iframe|embed|object|video|audio|source|track)\b", "embedded media element"),
                       (r"<img[^>]+src=[\"'](?!data:)", "<img> with non-data src")):
        if re.search(pat, html, re.I):
            rep.fail("preview.html", f"{label} found (must be self-contained)")
    if not re.search(r'<meta[^>]+name=["\']viewport', html):
        rep.fail("preview.html", "missing viewport meta")
    if not re.search(r"prefers-color-scheme|data-theme", html):
        rep.fail("preview.html", "no light/dark support (prefers-color-scheme or data-theme)")
    if re.search(r"transition|animation|@keyframes", html) and "prefers-reduced-motion" not in html:
        rep.fail("preview.html", "animates but has no prefers-reduced-motion rule")
    scripts = "\n".join(re.findall(r"<script[^>]*>(.*?)</script>", html, re.S | re.I))
    if re.search(r"\bfetch\s*\(|XMLHttpRequest|WebSocket|sendBeacon|\bimport\s*\(|\bEventSource\b", scripts):
        rep.fail("preview.html", "network API in <script> (must be self-contained)")
    if tok_flat is not None:  # tokens.json parsed: the generated block must match it exactly
        try:
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            from sync_preview import sync
            ok, msg = sync(pack, check=True)
        except Exception as e:
            ok, msg = False, f"could not generate the tokens block from tokens.json: {e}"
        if not ok:
            rep.fail("preview.html", msg)
    defined = set(re.findall(r"(--[a-zA-Z0-9_-]+)\s*:", html))
    used = set(re.findall(r"var\((--[a-zA-Z0-9_-]+)", html))
    for u in sorted(used - defined):
        rep.fail("preview.html", f"uses {u} but never defines it")
    if len(used) < 10:
        rep.fail("preview.html", "uses fewer than 10 CSS variables: values should come from tokens")
    if not re.search(r"(theme|dark|light)", html, re.I) or "<button" not in html:
        rep.warn("preview.html", "no visible theme toggle button found")


def layout_findings(html, surface=None):
    """Static layout smells in preview.html: advisory warnings, never failures. A page can pass every
    other check and still be rigid, so these point at what the validator cannot measure."""
    out = []
    css = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", html, re.S | re.I))
    css = re.sub(r"/\*tokens:start\*/.*?/\* tokens:end \*/", "", css, flags=re.S)
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    fixed = [m.group(0).strip() for m in re.finditer(
        r"(?<![\w-])(?:width|min-width|margin(?:-(?:left|right))?|padding-(?:left|right))\s*:\s*[^;{}]*\b\d{3,}px[^;{}]*", css)
        if not re.search(r"min\(|clamp\(|calc\(|var\(", m.group(0))]
    if fixed:
        out.append(f"fixed pixel widths or side margins ({len(fixed)}, e.g. '{fixed[0][:50]}'): use rem, %, fr, min() or clamp()")
    if re.search(r"grid-auto-flow\s*:[^;]*dense", css):
        out.append("grid-auto-flow: dense reorders tiles away from DOM reading order")
    if re.search(r"(?:menu|popover|dropdown|listbox)[^{}]*\{[^}]*position\s*:\s*absolute", css) and re.search(r"overflow(?:-x|-y)?\s*:\s*(?:hidden|auto|scroll)", css):
        out.append("an absolutely positioned menu or popover sits in a page that clips overflow: use the popover attribute or position: fixed")
    labels = set(re.findall(r"<label[^>]+for=[\"']([^\"']+)", html, re.I))
    unnamed = 0
    for m in re.finditer(r"<(input|select|textarea)\b([^>]*)>", html, re.I):
        a = m.group(2)
        if re.search(r"type=[\"']?(hidden|submit|button)", a, re.I) or re.search(r"aria-label(?:ledby)?=|title=", a, re.I):
            continue
        i = re.search(r"\bid=[\"']([^\"']+)", a)
        if not (i and i.group(1) in labels):
            unnamed += 1
    for m in re.finditer(r"<button\b([^>]*)>(.*?)</button>", html, re.S | re.I):
        text = re.sub(r"<[^>]+>|&#?\w+;", "", m.group(2)).strip()
        if not text and not re.search(r"aria-label(?:ledby)?=|title=", m.group(1), re.I):
            unnamed += 1
    if unnamed:
        out.append(f"{unnamed} interactive control(s) have no accessible name (aria-label, label or visible text)")
    if surface in ("dashboard", "console") and not (re.search(r"filter", html, re.I) and re.search(r"sort", html, re.I)):
        out.append(f"a {surface} should offer filter and sort controls on its data views (ignore for a glance-only page, and note it in UX-SPEC.md)")
    return out


def unnamed_views(html, prose):
    """Named views in preview.html (navigation entries, the page title, dialogs, asides) that the
    prose files never mention: a sign the design changed and the words did not."""
    names = []
    for nav in re.findall(r"<nav\b.*?</nav>", html, re.S | re.I):
        names += [re.sub(r"<[^>]+>|&#?\w+;", "", a).strip() for a in re.findall(r"<a\b[^>]*>(.*?)</a>", nav, re.S | re.I)]
    names += re.findall(r"<(?:dialog|aside)\b[^>]*aria-label=[\"']([^\"']+)", html, re.I)
    names += [re.sub(r"<[^>]+>", "", h).strip() for h in re.findall(r"<h1\b[^>]*>(.*?)</h1>", html, re.S | re.I)]
    low = prose.lower()
    return sorted({n for n in names if len(n) > 2 and n.lower() not in low})


def check_layout(pack, rep, tok_flat):
    p = pack / "preview.html"
    if not p.exists():
        return
    surface = None
    try:
        surface = json.loads((pack / "tokens.json").read_text(encoding="utf-8"))["$extensions"][EXT_KEY].get("surface")
    except Exception:
        pass
    html = p.read_text(encoding="utf-8")
    for msg in layout_findings(html, surface):
        rep.warn("preview.html", msg)
    prose = "\n".join((pack / n).read_text(encoding="utf-8") for n in ("DESIGN.md", "DESIGN-SYSTEM.md", "UX-SPEC.md") if (pack / n).exists())
    names = unnamed_views(html, prose)
    if names:
        rep.warn("preview.html", "views or components never named in DESIGN.md, DESIGN-SYSTEM.md or UX-SPEC.md (prose may be stale after a redesign): " + ", ".join(names[:6]))


def check_sample(pack, rep):
    """Templates are a SAMPLE pack. A real pack must not still contain sample markers."""
    marks = {n: SAMPLE_MARKER for n in PACK_FILES}
    for name, needle in marks.items():
        fp = pack / name
        if fp.exists() and needle in fp.read_text(encoding="utf-8"):
            rep.fail(name, f"still contains sample marker '{needle}': replace the sample content")


def validate(pack, allow_sample=False):
    rep = Report()
    pack = Path(pack)
    if not pack.is_dir():
        rep.fail(str(pack), "not a directory")
        return rep
    flat = check_tokens(pack, rep)
    check_design(pack, rep, flat)
    check_markdown(pack, rep)
    check_preview(pack, rep, flat)
    check_layout(pack, rep, flat)
    if not allow_sample:
        check_sample(pack, rep)
    return rep


# ---------- self-test ----------

def selftest():
    templates = SKILL_DIR / "assets"
    rep = validate(templates, allow_sample=True)
    rep.print()
    ok = not rep.failed
    mutations = [
        ("duplicate-free base passes", lambda d: None, False),
        ("missing dark colour", lambda d: _edit_json(d, lambda j: j["color"]["dark"].pop("text", None) or j["color"]["dark"].pop("bg")), True),
        ("bad contrast", lambda d: _sub(d / "tokens.json", '"#1A1C1E"', '"#EEEEEE"', 1), True),
        ("unresolved alias", lambda d: _sub(d / "tokens.json", "{color.light.accent.base}", "{color.light.nope}", 1), True),
        ("external URL in preview", lambda d: _sub(d / "preview.html", "<head>", '<head><link rel="stylesheet" href="https://example.com/x.css">', 1), True),
        ("preview colour drift", lambda d: _sub(d / "preview.html", "#2F5BEA", "#2F5BEB", 1), True),
        ("design section order", lambda d: _swap_sections(d / "DESIGN.md"), True),
        ("design broken ref", lambda d: _sub(d / "DESIGN.md", "{colors.primary}", "{colors.nope}", 1), True),
        ("contrast floor cannot be lowered", lambda d: _sub(d / "tokens.json", '["text.primary", "bg.base", 4.5]', '["text.primary", "bg.base", 1]', 1), True),
        ("required focus pair missing", lambda d: _sub(d / "tokens.json", '["focus.ring", "bg.base", 3]', '["success", "bg.base", 3]', 1), True),
        ("malformed contrast pair", lambda d: _sub(d / "tokens.json", '["text.primary", "bg.base", 4.5]', '["text.primary"]', 1), True),
        ("word todos is allowed", lambda d: _sub(d / "UX-SPEC.md", "## Open questions", "Todos for the team.\n## Open questions", 1), False),
        ("system spec missing", lambda d: (d / "DESIGN-SYSTEM.md").unlink(), True),
        ("screens cover only one theme", lambda d: _sub(d / "DESIGN-SYSTEM.md", "Dark", "Night", -1), True),
        ("system spec missing section", lambda d: _sub(d / "DESIGN-SYSTEM.md", "## Handoff", "## Notes", 1), True),
        ("component absent from system spec", lambda d: _sub(d / "DESIGN-SYSTEM.md", "`tile`", "`card`", -1), True),
        ("palette tier missing", lambda d: _edit_json(d, lambda j: j["color"].pop("palette")), True),
        ("tui may omit shadow and motion", lambda d: _tui_without_shadow_and_motion(d), False),
        ("dashboard cannot omit shadow", lambda d: _edit_json(d, lambda j: j.pop("shadow")), True),
        ("unknown surface", lambda d: _edit_json(d, lambda j: j["$extensions"][EXT_KEY].__setitem__("surface", "fridge")), True),
        ("sample markers must be removed", lambda d: None, True),
        ("tokens block out of sync", lambda d: _sub(d / "preview.html", "--space-4: 16px;", "--space-4: 17px;", 1), True),
        ("placeholder copy", lambda d: _sub(d / "UX-SPEC.md", "## Open questions", "TODO\n## Open questions", 1), True),
    ]
    for name, fn, should_fail in mutations:
        tmp = Path(tempfile.mkdtemp())
        try:
            shutil.copytree(templates, tmp / "pack")
            fn(tmp / "pack")
            failed = validate(tmp / "pack", allow_sample=(name != "sample markers must be removed")).failed
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        good = failed == should_fail
        print(f"selftest {'ok  ' if good else 'BAD '} {name}: validator {'failed' if failed else 'passed'}")
        ok = ok and good
    print("SELFTEST " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def _sub(path, old, new, count):
    t = path.read_text(encoding="utf-8")
    if old not in t:
        raise SystemExit(f"selftest setup: '{old}' not found in {path.name}")
    path.write_text(t.replace(old, new, count), encoding="utf-8")


def _edit_json(d, fn):
    p = d / "tokens.json"
    j = json.loads(p.read_text(encoding="utf-8"))
    fn(j)
    p.write_text(json.dumps(j, indent=2), encoding="utf-8")


def _tui_without_shadow_and_motion(d):
    """A TUI pack may drop shadow and motion: remove the groups, their preview uses, then resync."""
    def edit(j):
        j["$extensions"][EXT_KEY]["surface"] = "tui"
        j.pop("shadow")
        j.pop("motion")
    _edit_json(d, edit)
    pv = d / "preview.html"
    h = pv.read_text(encoding="utf-8")
    h = re.sub(r"var\(--duration-[a-z]+\)", "0ms", h)
    h = re.sub(r"var\(--easing-[a-z]+\)", "linear", h)
    h = re.sub(r"var\(--shadow-[a-z]+\)", "none", h)
    pv.write_text(h, encoding="utf-8")
    sys.path.insert(0, str(SKILL_DIR / "scripts"))
    import sync_preview  # imports this module back; safe because both are fully loaded by now
    sync_preview.sync(d)


def _swap_sections(path):
    t = path.read_text(encoding="utf-8")
    t = t.replace("## Colors", "## @@C", 1).replace("## Typography", "## Colors", 1).replace("## @@C", "## Typography", 1)
    path.write_text(t, encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "--selftest":
        sys.exit(selftest())
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    r = validate(sys.argv[1])
    r.print()
    sys.exit(1 if r.failed else 0)
