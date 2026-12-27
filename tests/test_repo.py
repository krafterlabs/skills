"""Tests of the real repository: what CI promises about master."""
import json
import re
import subprocess
import sys
import unittest

from tests.helpers import REPO, load_tool

CLAUDE_RULES = REPO / ".claude" / "rules"
CURSOR_RULES = REPO / ".cursor" / "rules"


def rule_body(path):
    return re.sub(r"\A---\n.*?\n---\n", "", path.read_text(), count=1, flags=re.S).strip()


class RealRepo(unittest.TestCase):
    def test_validator_passes(self):
        out = subprocess.run([sys.executable, str(REPO / "tools" / "validate.py")], capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)

    def test_manifests_in_sync(self):
        out = subprocess.run([sys.executable, str(REPO / "tools" / "sync-manifests.py"), "--check"],
                             capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)

    def test_every_plugin_is_in_the_marketplace_and_readme(self):
        market = json.loads((REPO / ".claude-plugin" / "marketplace.json").read_text())
        listed = {p["name"] for p in market["plugins"]}
        on_disk = {p.name for p in (REPO / "plugins").iterdir() if p.is_dir()}
        self.assertEqual(listed, on_disk)
        readme = (REPO / "README.md").read_text()
        for name in on_disk:
            self.assertIn(f"`{name}`", readme, f"README does not list {name}")

    def test_marketplace_name_is_krafterlabs(self):
        self.assertEqual(json.loads((REPO / ".claude-plugin" / "marketplace.json").read_text())["name"], "krafterlabs")

    def test_plugin_commands_are_documented_in_its_readme(self):
        for cmd in (REPO / "plugins").glob("*/commands/*.md"):
            plugin = cmd.parents[1]
            self.assertIn(f"/{plugin.name}:{cmd.stem}", (plugin / "README.md").read_text(), cmd.name)

    def test_claude_md_defers_to_agents_md(self):
        self.assertIn("@AGENTS.md", (REPO / "CLAUDE.md").read_text())


class Rules(unittest.TestCase):
    def test_claude_and_cursor_rules_pair_up(self):
        claude = {p.stem for p in CLAUDE_RULES.glob("*.md")}
        cursor = {p.stem for p in CURSOR_RULES.glob("*.mdc")}
        self.assertTrue(claude, "no Claude rules found")
        self.assertEqual(claude, cursor)

    def test_paired_rules_have_identical_bodies(self):
        for md in CLAUDE_RULES.glob("*.md"):
            self.assertEqual(rule_body(md), rule_body(CURSOR_RULES / f"{md.stem}.mdc"), md.stem)

    def test_rules_are_prose_not_bullet_dumps(self):
        for path in [*CLAUDE_RULES.glob("*.md"), *CURSOR_RULES.glob("*.mdc")]:
            body = rule_body(path)
            lines = [l for l in body.splitlines() if l.strip() and not l.startswith("#")]
            bullets = [l for l in lines if re.match(r"\s*([-*+]|\d+\.)\s", l)]
            self.assertLessEqual(len(bullets), len(lines) // 4, f"{path.name} is mostly bullets")
            self.assertGreaterEqual(len(lines), 3, f"{path.name} is too thin")
            self.assertTrue(body.startswith("# "), f"{path.name} needs a title")

    def test_rules_have_frontmatter_scope(self):
        for path in CLAUDE_RULES.glob("*.md"):
            self.assertRegex(path.read_text(), r"\A---\n(.*\n)*?paths:", path.name)
        for path in CURSOR_RULES.glob("*.mdc"):
            text = path.read_text()
            self.assertRegex(text, r"\A---\ndescription: .+", path.name)
            self.assertRegex(text, r"(globs:|alwaysApply: true)", path.name)

    def test_rules_stay_under_150_lines(self):
        for path in [*CLAUDE_RULES.glob("*.md"), *CURSOR_RULES.glob("*.mdc")]:
            self.assertLessEqual(len(path.read_text().splitlines()), 150, path.name)


class Workflows(unittest.TestCase):
    """No YAML parser in the standard library, so check the text for what we promise."""

    def text(self, name):
        return (REPO / ".github" / "workflows" / name).read_text()

    def test_ci_has_required_gate_and_hardening(self):
        ci = self.text("ci.yml")
        for needle in ("ci-ok:", "concurrency:", "cancel-in-progress: true", "permissions:", "timeout-minutes:"):
            self.assertIn(needle, ci, needle)

    def test_every_job_has_a_timeout(self):
        for name in ("ci.yml",):
            text = self.text(name)
            jobs = len(re.findall(r"^  [a-z][a-z0-9-]*:\n    (?:if:|needs:|runs-on:|strategy:)", text, re.M))
            self.assertEqual(text.count("timeout-minutes:"), jobs, f"{name}: a job has no timeout")

    def test_ci_runs_the_python_suite(self):
        self.assertIn("unittest discover", self.text("ci.yml"))

    def test_release_job_runs_once_on_master_after_the_gates(self):
        ci = self.text("ci.yml")
        self.assertFalse((REPO / ".github" / "workflows" / "release.yml").exists())
        self.assertIn("tools/release.py pending", ci)
        self.assertIn("needs: [ci-ok]", ci[ci.index("  release:"):])
        self.assertIn("github.event_name == 'push'", ci[ci.index("  release:"):])
        self.assertIn("contents: write", ci)
        self.assertIn("cancel-in-progress: false", ci[ci.index("  release:"):])

    def test_release_checkout_fetches_tags(self):
        self.assertIn("fetch-depth: 0", self.text("ci.yml")[self.text("ci.yml").index("  release:"):])

    def test_ci_enforces_version_bumps_on_pull_requests(self):
        ci = self.text("ci.yml")
        self.assertIn("release.py check-bump", ci)

    def test_no_workflow_approves_pull_requests(self):
        ci = self.text("ci.yml")
        self.assertNotIn("gh pr review", ci)
        self.assertNotIn("pull-requests: write", ci)

    def test_checkouts_do_not_persist_credentials(self):
        ci = self.text("ci.yml")
        self.assertEqual(ci.count("uses: actions/checkout@"), ci.count("persist-credentials: false"))

    def test_dependabot_covers_actions(self):
        self.assertIn("github-actions", (REPO / ".github" / "dependabot.yml").read_text())


if __name__ == "__main__":
    unittest.main()
