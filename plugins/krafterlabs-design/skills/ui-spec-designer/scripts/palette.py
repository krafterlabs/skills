#!/usr/bin/env python3
"""Generate the `color` token group (primitives, light and dark roles) from one accent colour.

Deterministic: same inputs in, same bytes out. Stdlib only, offline. Every text and UI pair it emits
meets the validator's floors (4.5:1 for text, 3:1 for UI), so nobody tunes hex values by hand.

  palette.py <accent-hex> [--neutral-hue DEG] [--print]      print the color group as JSON
  palette.py <accent-hex> --write <pack-dir>                  replace `color` in <pack>/tokens.json
  palette.py --theme <theme.json> [--write <pack-dir>]        base palette: primary (accent), optional
                                                              neutral (hex, sets the grey hue) and fonts
                                                              {body, mono}; fonts become offline system stacks

A theme file, e.g. one transcribed from a named theme, is plain JSON:
  {"name": "Ocean Depths", "primary": "#1A6B8A", "neutral": "#2D3E4A", "fonts": {"body": "Inter", "mono": "JetBrains Mono"}}
Named fonts are never fetched: Inter becomes the system sans stack, a serif name becomes Georgia and
serif, a mono name the system mono stack. Only web-safe names (Arial, Georgia, Verdana...) stay first.

Roles match the sample pack: bg.base, bg.raised, text.primary, text.muted, border.subtle, accent.base,
accent.on, focus.ring, success, warning, danger. Neutrals are tinted with the accent's hue (or
--neutral-hue); pass --neutral-hue with a saturated brand colour if you want greys that stay quiet.
After writing, run sync_design.py, sync_preview.py and validate.py.
"""
import colorsys
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate import contrast, HEX  # noqa: E402

NEUTRAL_L = {"0": 1.0, "50": 0.965, "100": 0.93, "200": 0.89, "400": 0.64, "600": 0.40,
             "750": 0.20, "850": 0.12, "900": 0.10, "950": 0.07}


def to_hex(h, s, l):
    r, g, b = colorsys.hls_to_rgb(h % 1.0, min(max(l, 0), 1), min(max(s, 0), 1))
    return "#{:02X}{:02X}{:02X}".format(round(r * 255), round(g * 255), round(b * 255))


def from_hex(x):
    h = x.lstrip("#")[:6]
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    hh, ll, ss = colorsys.rgb_to_hls(r, g, b)
    return hh, ss, ll


def tune(h, s, start_l, against, need, direction):
    """Move lightness from start_l (direction -1 darker, +1 lighter) until all `against` colours reach `need`."""
    l = start_l
    for _ in range(100):
        c = to_hex(h, s, l)
        if all(contrast(c, a) >= need for a in against):
            return c
        l += direction * 0.01
    raise ValueError(f"cannot reach {need}:1 for hue {h:.2f}")


def generate(accent, neutral_hue=None):
    ah, as_, al = from_hex(accent)
    nh = ah if neutral_hue is None else (neutral_hue % 360) / 360
    ns = 0.06
    neutral = {k: to_hex(nh, ns, v) for k, v in NEUTRAL_L.items()}
    lt_bg, lt_raised = neutral["50"], neutral["0"]
    dk_bg, dk_raised = neutral["950"], neutral["850"]
    sat = max(as_, 0.45)

    accent_lt = tune(ah, sat, al if 0.2 < al < 0.6 else 0.45, ["#FFFFFF", lt_bg], 4.5, -1)
    accent_dk = tune(ah, sat, max(al, 0.6), [dk_bg, dk_raised], 4.5, +1)
    accent_dk_on = tune(ah, 0.3, 0.07, [accent_dk], 4.5, -1) if contrast(neutral["950"], accent_dk) < 4.5 else neutral["950"]

    status = {"green": 0.36, "amber": 0.55, "red": 0.04}
    hues = {"green": 140 / 360, "amber": 38 / 360, "red": 4 / 360}
    ramps, light_roles, dark_roles = {}, {}, {}
    for name in ("green", "amber", "red"):
        lt = tune(hues[name], 0.7, 0.5, [lt_bg, lt_raised], 4.5, -1)
        dk = tune(hues[name], 0.75, 0.55, [dk_bg, dk_raised], 4.5, +1)
        ramps[name] = {"300": dk, "700": lt}
    pal = {"neutral": neutral,
           "accent": {"300": accent_dk, "600": accent_lt, "950": accent_dk_on},
           **ramps}
    A = lambda a, b: {"$value": "{color.palette.%s.%s}" % (a, b)}
    light = {"bg": {"base": A("neutral", "50"), "raised": A("neutral", "0")},
             "text": {"primary": A("neutral", "900"), "muted": A("neutral", "600")},
             "border": {"subtle": A("neutral", "200")},
             "accent": {"base": A("accent", "600"), "on": A("neutral", "0")},
             "focus": {"ring": {"$value": "{color.light.accent.base}"}},
             "success": A("green", "700"), "warning": A("amber", "700"), "danger": A("red", "700")}
    dark = {"bg": {"base": A("neutral", "950"), "raised": A("neutral", "850")},
            "text": {"primary": A("neutral", "100"), "muted": A("neutral", "400")},
            "border": {"subtle": A("neutral", "750")},
            "accent": {"base": A("accent", "300"), "on": A("accent", "950")},
            "focus": {"ring": {"$value": "{color.dark.accent.base}"}},
            "success": A("green", "300"), "warning": A("amber", "300"), "danger": A("red", "300")}
    return {"$type": "color",
            "palette": {h: {s: {"$value": v} for s, v in ramp.items()} for h, ramp in pal.items()},
            "light": light, "dark": dark}


WEB_SAFE = {"arial", "helvetica", "georgia", "times new roman", "courier new", "verdana", "trebuchet ms", "tahoma"}
SANS = ["system-ui", "-apple-system", "Segoe UI", "Roboto", "sans-serif"]
MONO = ["ui-monospace", "SFMono-Regular", "Menlo", "Consolas", "monospace"]
SERIF = ["Georgia", "Times New Roman", "serif"]


def font_stack(name, mono=False):
    """Offline font stack for a named font: the name only stays first when it is web-safe."""
    n = (name or "").strip()
    low = n.lower()
    generic = MONO if (mono or "mono" in low or "code" in low or "courier" in low) else (
        SERIF if any(k in low for k in ("serif", "georgia", "times", "playfair", "garamond", "merriweather", "lora")) and "sans" not in low else SANS)
    return [n] + generic if low in WEB_SAFE and n not in generic else generic


def load_theme(path):
    t = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(t, dict) or not HEX.match(str(t.get("primary", ""))):
        raise ValueError("theme needs a hex \"primary\" colour")
    if "neutral" in t and not HEX.match(str(t["neutral"])):
        raise ValueError("theme neutral must be a hex colour")
    return t


def main(argv):
    theme = None
    if "--theme" in argv:
        i = argv.index("--theme")
        try:
            theme = load_theme(argv[i + 1])
        except (IndexError, OSError, ValueError) as e:
            print(f"error: --theme: {e}", file=sys.stderr)
            return 2
        argv = argv[:i] + [theme["primary"]] + argv[i + 2:]
    args = [a for a in argv if not a.startswith("--")]
    nh = from_hex(theme["neutral"])[0] * 360 if theme and "neutral" in theme else None
    if "--neutral-hue" in argv:  # an explicit hue wins over a theme's neutral
        try:
            nh = float(argv[argv.index("--neutral-hue") + 1])
            args = [a for a in args if a != argv[argv.index("--neutral-hue") + 1]]
        except (IndexError, ValueError):
            print("error: --neutral-hue needs degrees 0-360", file=sys.stderr)
            return 2
    write = None
    if "--write" in argv:
        i = argv.index("--write")
        if i + 1 >= len(argv):
            print("error: --write needs a pack directory", file=sys.stderr)
            return 2
        write = argv[i + 1]
        args = [a for a in args if a != write]
    if len(args) != 1 or not HEX.match(args[0]):
        print(__doc__)
        return 2
    try:
        color = generate(args[0], nh)
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    if write:
        tp = Path(write) / "tokens.json"
        if not tp.exists():
            print(f"error: {tp} not found", file=sys.stderr)
            return 2
        data = json.loads(tp.read_text(encoding="utf-8"))
        data["color"] = color
        fonts = (theme or {}).get("fonts") or {}
        fam = data.get("font", {}).get("family", {})
        for key, token in (("body", "sans"), ("mono", "mono")):
            if fonts.get(key) and token in fam:
                fam[token]["$value"] = font_stack(fonts[key], mono=(key == "mono"))
        tp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        tp.write_text(re.sub(r'\[\s*("[^"\]]*"),\s*("[^"\]]*"),\s*([0-9.]+)\s*\]', r'[\1, \2, \3]', tp.read_text(encoding="utf-8")), encoding="utf-8")
        print(f"color group written to {tp}; now run sync_design.py, sync_preview.py, validate.py")
        return 0
    print(json.dumps(color, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
