import json
import unittest

from tests.helpers import TempRepo, load_tool, plugin_json

sync = load_tool("sync-manifests.py", "sync_tool")


class SyncCase(TempRepo):
    def setUp(self):
        super().setUp()
        self._root = sync.ROOT
        sync.ROOT = self.root
        self.addCleanup(setattr, sync, "ROOT", self._root)

    def build(self):
        return {str(p.relative_to(self.root)): json.loads(c) for p, c in sync.build().items()}


class Build(SyncCase):
    def test_both_hosts_by_default(self):
        self.write("plugins/demo/plugin.json", plugin_json())
        out = self.build()
        for key in ("plugins/demo/.claude-plugin/plugin.json", "plugins/demo/.cursor-plugin/plugin.json",
                    ".claude-plugin/marketplace.json", ".cursor-plugin/marketplace.json"):
            self.assertIn(key, out)

    def test_platforms_limits_hosts(self):
        self.write("plugins/demo/plugin.json", plugin_json(platforms=["claude"]))
        out = self.build()
        self.assertIn("plugins/demo/.claude-plugin/plugin.json", out)
        self.assertNotIn("plugins/demo/.cursor-plugin/plugin.json", out)
        self.assertEqual(out[".cursor-plugin/marketplace.json"]["plugins"], [])

    def test_skills_path_only_when_folder_exists(self):
        self.write("plugins/hooks-only/plugin.json", plugin_json("hooks-only"))
        self.write("plugins/with-skills/plugin.json", plugin_json("with-skills"))
        self.write("plugins/with-skills/skills/x/SKILL.md", "x")
        out = self.build()
        self.assertNotIn("skills", out["plugins/hooks-only/.claude-plugin/plugin.json"])
        self.assertEqual(out["plugins/with-skills/.claude-plugin/plugin.json"]["skills"], "./skills/")

    def test_plugin_manifest_drops_internal_keys(self):
        self.write("plugins/demo/plugin.json", plugin_json(extensions={"com.openai": {}}, platforms=["claude"]))
        manifest = self.build()["plugins/demo/.claude-plugin/plugin.json"]
        for key in ("extensions", "platforms", "category"):
            self.assertNotIn(key, manifest)
        self.assertEqual(manifest["name"], "demo")

    def test_marketplace_entry_carries_metadata(self):
        self.write("plugins/demo/plugin.json", plugin_json())
        entry = self.build()[".claude-plugin/marketplace.json"]["plugins"][0]
        self.assertEqual(entry["source"], "./plugins/demo")
        for key in ("name", "description", "version", "author", "license", "homepage",
                    "repository", "keywords", "category"):
            self.assertIn(key, entry)

    def test_marketplace_identity(self):
        self.write("plugins/demo/plugin.json", plugin_json())
        market = self.build()[".claude-plugin/marketplace.json"]
        self.assertEqual(market["name"], "krafterlabs")
        self.assertTrue(market["description"])
        self.assertTrue(market["owner"]["name"])

    def test_plugins_are_sorted(self):
        for n in ("zeta", "alpha"):
            self.write(f"plugins/{n}/plugin.json", plugin_json(n))
        names = [p["name"] for p in self.build()[".claude-plugin/marketplace.json"]["plugins"]]
        self.assertEqual(names, ["alpha", "zeta"])


class Main(SyncCase):
    def run_main(self, *args):
        import sys
        argv, sys.argv = sys.argv, ["sync-manifests.py", *args]
        try:
            return sync.main()
        finally:
            sys.argv = argv

    def test_write_then_check_is_clean(self):
        self.write("plugins/demo/plugin.json", plugin_json())
        self.assertEqual(self.run_main("--check"), 1)
        self.assertEqual(self.run_main(), 0)
        self.assertEqual(self.run_main("--check"), 0)
        self.assertTrue((self.root / ".claude-plugin" / "marketplace.json").is_file())

    def test_check_never_writes(self):
        self.write("plugins/demo/plugin.json", plugin_json())
        self.run_main("--check")
        self.assertFalse((self.root / ".claude-plugin").exists())

    def test_hand_edit_is_detected_and_repaired(self):
        self.write("plugins/demo/plugin.json", plugin_json())
        self.run_main()
        self.write(".claude-plugin/marketplace.json", "{}")
        self.assertEqual(self.run_main("--check"), 1)
        self.run_main()
        self.assertEqual(self.run_main("--check"), 0)


if __name__ == "__main__":
    unittest.main()
