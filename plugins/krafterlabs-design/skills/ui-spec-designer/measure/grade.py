"""Grade measurement packs: python3 measure/grade.py <workspace>  (workspace/<brief>/<with_skill|without_skill>/). Stdlib only."""
import json, re, sys, subprocess, pathlib
V = str(pathlib.Path(__file__).resolve().parent.parent / "scripts" / "validate.py")
def lum(h):
    h = h.lstrip("#"); h = h[:6]
    c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in c]
    return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]
def cr(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True); return (la + .05) / (lb + .05)
def grade(d):
    d = pathlib.Path(d); files = [p for p in d.rglob("*") if p.is_file()]
    names = {p.name.lower() for p in files}; R = {}
    html = next((p for p in files if p.suffix == ".html"), None)
    h = html.read_text(errors="ignore") if html else ""
    alltext = "\n".join(p.read_text(errors="ignore") for p in files if p.suffix in (".md", ".json", ".html"))
    jsons = []
    for p in files:
        if p.suffix == ".json":
            try: jsons.append(json.loads(p.read_text()))
            except Exception: pass
    R["has_preview_html"] = bool(html)
    R["has_tokens_json_valid"] = bool(jsons)
    R["has_design_doc_md"] = any(n.endswith(".md") for n in names)
    R["preview_offline_no_http"] = bool(html) and not re.search(r"https?://(?!www\.w3\.org)", h)
    R["preview_light_and_dark"] = bool(re.search(r"prefers-color-scheme|data-theme|\.dark\b", h))
    R["reduced_motion_handled"] = "prefers-reduced-motion" in alltext
    R["states_specified"] = all(w in alltext.lower() for w in ("empty", "loading", "error"))
    R["keyboard_focus_specified"] = bool(re.search(r"focus", alltext, re.I))
    R["a11y_contrast_stated"] = bool(re.search(r"contrast|4\.5|WCAG", alltext, re.I))
    R["component_naming_or_variants"] = bool(re.search(r"variant|State=|button-|/Primary", alltext))
    R["layout_grid_specified"] = bool(re.search(r"grid|columns|gutter|breakpoint", alltext, re.I))
    R["token_alias_tier"] = bool(re.search(r"\{[a-z]+\.[a-z0-9.\-]+\}", alltext)) 
    r = subprocess.run([sys.executable, V, str(d)], capture_output=True, text=True)
    R["skill_validator_pass"] = r.returncode == 0
    return R, len(files), sum(len(p.read_text(errors="ignore")) for p in files if p.suffix in (".md", ".json", ".html"))
if __name__ == "__main__":
    base = pathlib.Path(sys.argv[1]); rows = {}
    briefs = [b["id"] for b in json.loads((pathlib.Path(__file__).parent / "briefs.json").read_text())["briefs"]]
    for b in briefs:
        for arm in ("with_skill", "without_skill"):
            d = base / b / arm
            if d.is_dir() and any(d.iterdir()):
                R, n, ch = grade(d); rows[f"{b}/{arm}"] = (R, n, ch)
    for k, (R, n, ch) in rows.items():
        print(f"{k}: {sum(R.values())}/{len(R)} checks, {n} files, {ch} chars; failed: {[x for x, v in R.items() if not v]}")
