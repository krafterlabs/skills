"""Shared fixtures: load the tools by path and build throwaway repo trees."""
import importlib.util
import json
import shutil
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def load_tool(filename, modname):
    """Import tools/<filename> (hyphens are not importable by name)."""
    spec = importlib.util.spec_from_file_location(modname, REPO / "tools" / filename)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


GOOD_DESCRIPTION = (
    "Greets a user and demonstrates the layout. Use when the user asks for a "
    "greeting example or wants the skill structure explained."
)


def skill_md(name="demo-skill", description=GOOD_DESCRIPTION, version='"0.1.0"',
             license_="MIT", sections=("When to use", "Steps", "Output"), title=True, extra=""):
    fm = ["---", f"name: {name}", f"description: {description}"]
    if license_:
        fm.append(f"license: {license_}")
    if version:
        fm += ["metadata:", f"  version: {version}"]
    fm.append("---")
    body = ["# Demo skill" if title else "", ""]
    for s in sections:
        body += [f"## {s}", "Text.", ""]
    return "\n".join(fm + body) + extra


def evals(skill="demo-skill", triggers=5, negatives=3, assertions=2):
    return json.dumps({
        "skill": skill,
        "trigger_cases": [{"prompt": f"p{i}", "should_trigger": True} for i in range(triggers)],
        "negative_cases": [{"prompt": f"n{i}", "should_trigger": False} for i in range(negatives)],
        "quality_assertions": [{"prompt": f"q{i}", "assertion": "a"} for i in range(assertions)],
    })


def plugin_json(name="demo", **over):
    base = {
        "name": name, "version": "0.1.0", "description": "A demo plugin.",
        "author": {"name": "someone"}, "license": "MIT",
        "homepage": "https://example.com", "repository": "https://example.com/repo",
        "category": "development", "keywords": ["demo"],
    }
    base.update(over)
    return json.dumps({k: v for k, v in base.items() if v is not None})


class TempRepo(unittest.TestCase):
    """A test case with a fresh temp directory standing in for the repo root."""

    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)

    def write(self, rel, text):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return path

    def make_skill(self, plugin="demo", name="demo-skill", skill=None, ev=None):
        base = f"plugins/{plugin}/skills/{name}"
        self.write(f"{base}/SKILL.md", skill if skill is not None else skill_md(name))
        if ev is not False:
            self.write(f"{base}/evals.json", ev if ev is not None else evals(name))
        return self.root / base
