#!/usr/bin/env python3
"""Validate plugins and skills. Stdlib only. Exit 1 on any error."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+(-[0-9A-Za-z.-]+)?$")
# Every SKILL.md must have these H2 sections (case-insensitive, any order).
REQUIRED_SECTIONS = ("when to use", "steps", "output")
errors = []


def err(path, msg):
    errors.append(f"{path.relative_to(ROOT)}: {msg}")


def valid_name(n):
    return 1 <= len(n) <= 64 and bool(NAME_RE.match(n))


def parse_frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None
    fm, key = {}, None
    for line in m.group(1).split("\n"):
        kv = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if kv:
            key = kv.group(1)
            v = kv.group(2).strip()
            if v in (">", "|", ">-", "|-"):
                v = ""
            fm[key] = v.strip("\"'")
        elif key and line.startswith((" ", "\t")):
            fm[key] = (fm[key] + " " + line.strip()).strip()
    return fm


def metadata_block(text):
    """Return the `metadata:` map of a frontmatter as a dict of strings."""
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return {}
    b = re.search(r"^metadata:[ \t]*\n((?:[ \t]+.*(?:\n|$))+)", m.group(1) + "\n", re.M)
    out = {}
    for line in (b.group(1).splitlines() if b else []):
        kv = re.match(r"^\s+([A-Za-z_-]+):\s*(.*)$", line)
        if kv:
            out[kv.group(1)] = kv.group(2).strip().strip("\"'")
    return out


def load_json(path):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError) as e:
        err(path, f"invalid JSON: {e}")
        return None


def check_skill(sdir):
    skill_md = sdir / "SKILL.md"
    if not valid_name(sdir.name):
        err(sdir / "SKILL.md", f"directory '{sdir.name}' is not valid kebab-case (1-64 chars)")
    if not skill_md.is_file():
        err(sdir, "missing SKILL.md")
        return
    text = skill_md.read_text()
    if len(text.splitlines()) > 500:
        err(skill_md, "exceeds 500 lines")
    fm = parse_frontmatter(text)
    if fm is None:
        err(skill_md, "missing YAML frontmatter")
        return
    if fm.get("name") != sdir.name:
        err(skill_md, f"name '{fm.get('name')}' must equal folder '{sdir.name}'")
    meta = metadata_block(text)
    if not SEMVER_RE.match(meta.get("version", "")):
        err(skill_md, "frontmatter needs 'metadata:' with a semver 'version' (e.g. version: \"0.1.0\")")
    if not fm.get("license"):
        err(skill_md, "frontmatter needs 'license'")
    body_only = re.sub(r"^---\n.*?\n---\n", "", text, count=1, flags=re.S)
    if not re.search(r"^# \S", body_only, re.M):
        err(skill_md, "missing a top-level '# Title' heading")
    headings = {h.strip().lower() for h in re.findall(r"^##\s+(.+)$", body_only, re.M)}
    for sec in REQUIRED_SECTIONS:
        if sec not in headings:
            err(skill_md, f"missing required section '## {sec.title()}'")
    d = fm.get("description", "")
    if not d:
        err(skill_md, "missing description")
    else:
        if len(d) < 40:
            err(skill_md, f"description is {len(d)} chars (min 40): say what it does and when to use it")
        if len(d) > 1024:
            err(skill_md, f"description is {len(d)} chars (max 1024)")
        if "<" in d or ">" in d:
            err(skill_md, "description contains '<' or '>'")
        if not re.search(r"\b(use when|use this|triggers? (on|when)|when the user)\b", d, re.I):
            err(skill_md, "description must state explicit trigger conditions (e.g. 'Use when ...')")
    # relative links / file references
    body = text.split("---", 2)[-1]
    refs = set(re.findall(r"\]\(([^)#\s]+)\)", body))
    refs |= set(re.findall(r"`((?:references|scripts|assets)/[^`\s]+)`", body))
    for r in refs:
        if re.match(r"^[a-z]+://", r) or r.startswith("mailto:"):
            continue
        if r.startswith("/") or re.match(r"^[A-Za-z]:\\", r):
            err(skill_md, f"absolute path '{r}'")
        elif not (sdir / r).exists():
            err(skill_md, f"broken reference '{r}'")
    # evals
    ev = sdir / "evals.json"
    if not ev.is_file():
        err(sdir / "SKILL.md", "missing evals.json")
        return
    data = load_json(ev)
    if not isinstance(data, dict):
        if data is not None:
            err(ev, "must be a JSON object")
        return
    for key, minimum in (("trigger_cases", 5), ("negative_cases", 3), ("quality_assertions", 2)):
        v = data.get(key)
        if not isinstance(v, list) or len(v) < minimum:
            err(ev, f"'{key}' needs at least {minimum} entries")
    for c in data.get("trigger_cases", []):
        if not isinstance(c, dict) or c.get("should_trigger") is not True:
            err(ev, "trigger_cases entries need should_trigger: true")
            break
    for c in data.get("negative_cases", []):
        if not isinstance(c, dict) or c.get("should_trigger") is not False:
            err(ev, "negative_cases entries need should_trigger: false")
            break
    if data.get("skill") != sdir.name:
        err(ev, f"'skill' must equal '{sdir.name}'")


def check_plugin(pdir):
    if not valid_name(pdir.name):
        err(pdir / "plugin.json", f"plugin dir '{pdir.name}' is not valid kebab-case")
    for bad in (".claude-plugin", ".cursor-plugin"):
        for comp in ("skills", "commands", "rules", "hooks"):
            if (pdir / bad / comp).exists():
                err(pdir / bad / comp, "component folders must live at the plugin root")
    pj = pdir / "plugin.json"
    if not pj.is_file():
        err(pdir, "missing plugin.json")
    else:
        data = load_json(pj)
        if isinstance(data, dict):
            if data.get("name") != pdir.name:
                err(pj, f"name must equal folder '{pdir.name}'")
            for k in ("version", "description", "license", "homepage", "repository", "category"):
                if not isinstance(data.get(k), str) or not data[k]:
                    err(pj, f"missing '{k}'")
            if isinstance(data.get("version"), str) and not SEMVER_RE.match(data["version"]):
                err(pj, f"version '{data['version']}' is not semver")
            if isinstance(data.get("description"), str) and len(data["description"]) > 300:
                err(pj, "description is over 300 chars")
            au = data.get("author")
            if not (isinstance(au, dict) and au.get("name")):
                err(pj, "missing 'author.name'")
            kw = data.get("keywords")
            if not (isinstance(kw, list) and kw and all(isinstance(x, str) and x for x in kw)):
                err(pj, "'keywords' must be a non-empty list of strings (they become marketplace tags)")
            ext = data.get("extensions")
            if ext is not None and not isinstance(ext, dict):
                err(pj, "'extensions' must be an object")
        elif data is not None:
            err(pj, "must be a JSON object")
    cmds = pdir / "commands"
    if cmds.is_dir():
        for c in sorted(cmds.glob("*.md")):
            cfm = parse_frontmatter(c.read_text())
            if not cfm or not cfm.get("description"):
                err(c, "command needs YAML frontmatter with a 'description'")
    skills = pdir / "skills"
    if skills.is_dir():
        for s in sorted(p for p in skills.iterdir() if p.is_dir()):
            check_skill(s)


def main():
    plugins = ROOT / "plugins"
    dirs = sorted(p for p in plugins.iterdir() if p.is_dir()) if plugins.is_dir() else []
    for p in dirs:
        check_plugin(p)
    tpl = ROOT / "templates" / "starter-plugin"
    if tpl.is_dir():
        check_plugin(tpl)
    if errors:
        print("\n".join(f"ERROR {e}" for e in errors))
        print(f"\n{len(errors)} error(s)")
        return 1
    print(f"OK: {len(dirs)} plugin(s) + template validated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
