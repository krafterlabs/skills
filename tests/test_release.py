import json
import subprocess
import sys
import unittest

from tests.helpers import REPO, TempRepo, load_tool, plugin_json

release = load_tool("release.py", "release_tool")


class Pure(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(release.parse("1.2.3"), (1, 2, 3))
        self.assertEqual(release.parse("1.2.3-rc.1"), (1, 2, 3))
        self.assertIsNone(release.parse("1.2"))
        self.assertIsNone(release.parse(""))

    def test_pending_lists_only_untagged(self):
        got = release.pending({"a": "1.0.0", "b": "0.2.0"}, ["a-v1.0.0"])
        self.assertEqual(got, [("b-v0.2.0", "b", "0.2.0")])

    def test_pending_is_empty_when_all_tagged(self):
        self.assertEqual(release.pending({"a": "1.0.0"}, ["a-v1.0.0", "v0.1.0"]), [])

    def test_pending_ignores_blank_versions(self):
        self.assertEqual(release.pending({"a": ""}, []), [])

    def test_changed_plugins_counts_code_not_docs_tests_or_generated(self):
        files = [
            "plugins/a/hooks/register.tsx",
            "plugins/b/README.md",
            "plugins/b/hooks/x.test.ts",
            "plugins/c/.claude-plugin/plugin.json",
            "plugins/d/tests/t.py",
            "tools/validate.py",
            "plugins/e/plugin.json",
        ]
        self.assertEqual(release.changed_plugins(files), {"a", "e"})

    def test_unbumped_flags_unchanged_and_lowered_versions(self):
        files = ["plugins/a/hooks/r.tsx", "plugins/b/hooks/r.tsx", "plugins/c/hooks/r.tsx"]
        base = {"a": "1.0.0", "b": "1.0.0", "c": "1.0.0"}
        head = {"a": "1.0.0", "b": "1.0.1", "c": "0.9.0"}
        self.assertEqual([n for n, *_ in release.unbumped(files, base, head)], ["a", "c"])

    def test_new_and_deleted_plugins_need_no_bump(self):
        files = ["plugins/new/hooks/r.tsx", "plugins/gone/hooks/r.tsx"]
        self.assertEqual(release.unbumped(files, {"gone": "1.0.0"}, {"new": "0.1.0"}), [])

    def test_doc_only_change_needs_no_bump(self):
        self.assertEqual(release.unbumped(["plugins/a/README.md"], {"a": "1.0.0"}, {"a": "1.0.0"}), [])


class Versions(TempRepo):
    def test_plugin_versions_reads_manifests(self):
        self.write("plugins/a/plugin.json", plugin_json("a", version="1.2.3"))
        self.write("plugins/b/plugin.json", plugin_json("b", version="0.0.1"))
        self.assertEqual(release.plugin_versions(self.root), {"a": "1.2.3", "b": "0.0.1"})


class Cli(unittest.TestCase):
    def run_tool(self, *args):
        return subprocess.run([sys.executable, str(REPO / "tools" / "release.py"), *args],
                              capture_output=True, text=True)

    def test_pending_prints_triples(self):
        out = self.run_tool("pending")
        self.assertEqual(out.returncode, 0, out.stderr)
        for line in out.stdout.splitlines():
            self.assertEqual(len(line.split()), 3, line)

    def test_check_bump_against_head_is_clean(self):
        self.assertEqual(self.run_tool("check-bump", "HEAD").returncode, 0)

    def test_usage_on_bad_args(self):
        self.assertEqual(self.run_tool().returncode, 2)


if __name__ == "__main__":
    unittest.main()
