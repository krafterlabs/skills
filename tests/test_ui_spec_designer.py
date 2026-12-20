"""Tests of the ui-spec-designer skill scripts (krafterlabs-design plugin). Stdlib only, offline."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.helpers import REPO

SKILL = REPO / "plugins" / "krafterlabs-design" / "skills" / "ui-spec-designer"
SCRIPTS = SKILL / "scripts"
ENV = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}


def run(script, *args, cwd=None):
    return subprocess.run([sys.executable, str(SCRIPTS / script), *args],
                          capture_output=True, text=True, cwd=cwd, env=ENV)


class Selftest(unittest.TestCase):
    def test_validator_selftest_passes(self):
        r = run("validate.py", "--selftest")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("SELFTEST PASS", r.stdout)


class Scaffold(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def test_creates_seven_files_and_refuses_to_overwrite(self):
        r = run("scaffold.py", "demo", cwd=self.tmp)
        self.assertEqual(r.returncode, 0, r.stderr)
        names = sorted(p.name for p in (self.tmp / "design" / "demo").iterdir())
        self.assertEqual(names, ["AGENT-BRIEF.md", "DESIGN-SYSTEM.md", "DESIGN.md", "PROMPT.md", "UX-SPEC.md", "preview.html", "tokens.json"])
        self.assertNotEqual(run("scaffold.py", "demo", cwd=self.tmp).returncode, 0)

    def test_rejects_bad_slugs(self):
        for slug in ("../evil", "Has Space", "UPPER", "-lead"):
            self.assertNotEqual(run("scaffold.py", slug, cwd=self.tmp).returncode, 0, slug)
        self.assertFalse((self.tmp.parent / "evil").exists())

    def test_unedited_scaffold_fails_validation_on_sample_markers(self):
        run("scaffold.py", "demo", cwd=self.tmp)
        r = run("validate.py", str(self.tmp / "design" / "demo"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("sample marker", r.stdout)


class LayoutChecks(unittest.TestCase):
    def setUp(self):
        sys.path.insert(0, str(SCRIPTS))
        import validate
        self.v = validate
        self.shell = (SKILL / "assets" / "preview-app-shell.html").read_text(encoding="utf-8")

    def test_app_shell_sample_has_no_layout_findings(self):
        self.assertEqual(self.v.layout_findings(self.shell, "console"), [])

    def test_smells_are_reported_as_warnings_not_failures(self):
        bad = self.shell.replace("</style>", ".a{width:320px}.menu{position:absolute}.g{grid-auto-flow:dense}</style>").replace(
            'id="undo">Undo</button>', 'id="undo"></button><input>')
        text = " | ".join(self.v.layout_findings(bad, "console"))
        for needle in ("fixed pixel widths", "dense", "popover", "accessible name"):
            self.assertIn(needle, text)
        self.assertIn("filter and sort", " ".join(self.v.layout_findings("<html></html>", "dashboard")))
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        run("scaffold.py", "demo", cwd=tmp)
        pv = tmp / "design" / "demo" / "preview.html"
        pv.write_text(pv.read_text(encoding="utf-8").replace("</style>", ".a{width:320px}</style>"), encoding="utf-8")
        out = run("validate.py", str(tmp / "design" / "demo")).stdout
        self.assertRegex(out, r"WARN\s+preview.html: fixed pixel widths")

    def test_hidden_toast_is_not_overridden_by_display(self):
        # `.toast { display: flex }` beats the hidden attribute unless a [hidden] rule restores it.
        self.assertIn(".toast[hidden] { display: none; }", self.shell)

    def test_prose_that_never_names_a_view_is_flagged(self):
        prose = "".join((SKILL / "assets" / n).read_text(encoding="utf-8") for n in ("DESIGN.md", "DESIGN-SYSTEM.md", "UX-SPEC.md"))
        self.assertEqual(self.v.unnamed_views((SKILL / "assets" / "preview.html").read_text(encoding="utf-8"), prose), [])
        self.assertEqual(self.v.unnamed_views(self.shell, prose), ["Agents", "Command palette", "Inbox", "Runs"])
        self.assertEqual(self.v.unnamed_views(self.shell, prose + " Inbox Runs Agents Command palette"), [])

    def test_overflow_check_skips_without_a_browser_and_reads_a_fake_one(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        page = tmp / "p.html"
        page.write_text("<html><body>ok</body></html>", encoding="utf-8")
        tool = str(SKILL / "measure" / "overflow.py")
        env = {**ENV, "PATH": "/nonexistent", "CHROME_BIN": ""}
        r = subprocess.run([sys.executable, tool, str(page)], capture_output=True, text=True, env=env)
        self.assertEqual((r.returncode, "skipped" in r.stdout), (0, True))
        self.assertEqual(subprocess.run([sys.executable, tool, str(page), "--require"], capture_output=True, text=True, env=env).returncode, 2)
        fake = tmp / "fakechrome"
        fake.write_text("#!%s\nprint('<html data-ow=\"overflow 900\"></html>')\n" % sys.executable, encoding="utf-8")
        fake.chmod(0o755)
        r = subprocess.run([sys.executable, tool, str(page), "--browser", str(fake), "--widths", "700"], capture_output=True, text=True, env=ENV)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("FAIL 700px dark: overflow 900", r.stdout)


class SyncPreview(unittest.TestCase):
    def test_shipped_sample_preview_is_in_sync(self):
        r = run("sync_preview.py", str(SKILL / "assets"), "--check")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_app_shell_sample_is_in_sync_and_scaffolds_for_console(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        shell = SKILL / "assets" / "preview-app-shell.html"
        self.assertIn("ui-spec-designer:sample", shell.read_text(encoding="utf-8"))
        r = run("scaffold.py", "ops", "--surface", "console", cwd=tmp)
        self.assertEqual(r.returncode, 0, r.stderr)
        pack = tmp / "design" / "ops"
        self.assertEqual((pack / "preview.html").read_bytes(), shell.read_bytes())
        self.assertEqual(run("sync_preview.py", str(pack), "--check").returncode, 0)
        self.assertNotIn("external URL", run("validate.py", str(pack)).stdout)

    def test_generation_is_byte_for_byte_reproducible(self):
        a = run("sync_preview.py", str(SKILL / "assets"), "--print").stdout
        b = run("sync_preview.py", str(SKILL / "assets"), "--print").stdout
        self.assertEqual(a, b)
        self.assertIn("--color-text-primary", a)


class AuditExisting(unittest.TestCase):
    def test_reports_colours_and_findings(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        css = "".join(f".a{i}{{color:#{i:02x}{i:02x}{i:02x};padding:7px}}\n" for i in range(30))
        (tmp / "app.css").write_text(css)
        r = run("audit_existing.py", str(tmp), "--json")
        self.assertEqual(r.returncode, 0, r.stderr)
        data = json.loads(r.stdout)
        self.assertEqual(data["files_scanned"], 1)
        self.assertGreater(data["colours_distinct"], 25)
        self.assertIn("7px", data["spacing_off_4px_scale"])
        self.assertTrue(any("hex colours" in f for f in data["findings"]))

    def test_skips_dependency_folders(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        (tmp / "node_modules").mkdir()
        (tmp / "node_modules" / "x.css").write_text("a{color:#123456}")
        data = json.loads(run("audit_existing.py", str(tmp), "--json").stdout)
        self.assertEqual(data["files_scanned"], 0)


class Review(unittest.TestCase):
    """Regression tests for findings from the independent review."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def test_detect_new_and_refactor(self):
        self.assertIn("mode: new", run("audit_existing.py", str(self.tmp), "--detect").stdout)
        (self.tmp / "a.css").write_text("a{color:#fff}")
        self.assertIn("mode: refactor", run("audit_existing.py", str(self.tmp), "--detect").stdout)

    def test_detect_design_md_alone_means_refactor(self):
        (self.tmp / "DESIGN.md").write_text("x")
        self.assertIn("mode: refactor", run("audit_existing.py", str(self.tmp), "--detect").stdout)

    def test_project_inside_a_folder_named_build_is_still_scanned(self):
        proj = self.tmp / "build" / "node_modules_free" / "app"
        proj.mkdir(parents=True)
        (proj / "x.css").write_text("a{color:#123456}")
        data = json.loads(run("audit_existing.py", str(proj), "--json").stdout)
        self.assertEqual(data["files_scanned"], 1)

    def test_leading_dot_durations_and_multiple_values(self):
        (self.tmp / "m.css").write_text("a{transition: opacity .2s ease, transform .35s ease}")
        data = json.loads(run("audit_existing.py", str(self.tmp), "--json").stdout)
        names = {d for d, _ in data["durations"]}
        self.assertEqual(names, {".2s", ".35s"})

    def test_scaffold_rejects_out_escape_and_missing_value(self):
        self.assertEqual(run("scaffold.py", "demo", "--out", "../escape", cwd=self.tmp).returncode, 2)
        self.assertEqual(run("scaffold.py", "demo", "--out", cwd=self.tmp).returncode, 2)
        self.assertFalse((self.tmp.parent / "escape").exists())

    def test_shadow_layer_lists_and_inset_become_valid_css(self):
        pack = self.tmp / "pack"
        shutil.copytree(SKILL / "assets", pack)
        tok = json.loads((pack / "tokens.json").read_text(encoding="utf-8"))
        tok["shadow"]["sm"]["$value"] = [
            {"color": "#00000019", "offsetX": "0px", "offsetY": "1px", "blur": "2px", "spread": "0px"},
            {"color": "#00000010", "offsetX": "0px", "offsetY": "0px", "blur": "4px", "spread": "0px", "inset": True}]
        (pack / "tokens.json").write_text(json.dumps(tok), encoding="utf-8")
        out = run("sync_preview.py", str(pack), "--print").stdout
        self.assertIn("--shadow-sm: 0px 1px 2px 0px #00000019, inset 0px 0px 4px 0px #00000010;", out)

    def test_validator_reports_instead_of_crashing_on_non_object_tokens(self):
        pack = self.tmp / "pack"
        shutil.copytree(SKILL / "assets", pack)
        (pack / "tokens.json").write_text("[1, 2]", encoding="utf-8")
        r = run("validate.py", str(pack))
        self.assertEqual(r.returncode, 1)
        self.assertNotIn("Traceback", r.stderr)


class OfflineGuarantee(unittest.TestCase):
    def test_scripts_import_no_network_or_process_modules(self):
        banned = re.compile(r"^\s*(?:import|from)\s+(urllib|socket|http|requests|ssl|ftplib|smtplib|subprocess)\b", re.M)
        for py in SCRIPTS.glob("*.py"):
            self.assertIsNone(banned.search(py.read_text()), py.name)

    def test_sample_preview_has_no_external_urls(self):
        html = (SKILL / "assets" / "preview.html").read_text().replace("http://www.w3.org/", "")
        self.assertIsNone(re.search(r"https?://", html))


class MeasureHarness(unittest.TestCase):
    MEASURE = REPO / "plugins" / "krafterlabs-design" / "skills" / "ui-spec-designer" / "measure"

    def test_briefs_and_prompts_are_complete(self):
        import json
        d = json.loads((self.MEASURE / "briefs.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(d["briefs"]), 3)
        for arm in ("with_skill", "without_skill"):
            for tag in ("<SKILL_DIR>", "<OUT>", "<BRIEF>"):
                self.assertIn(tag, d["prompts"][arm])

    def test_grader_runs_on_the_sample_pack_and_has_no_absolute_paths(self):
        src = (self.MEASURE / "grade.py").read_text(encoding="utf-8")
        self.assertNotIn("/Users/", src)
        # Grade a freshly scaffolded pack: assets/ also holds the console sample preview.
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        run("scaffold.py", "demo", cwd=tmp)
        r = subprocess.run([sys.executable, "-c",
            "import sys, pathlib; sys.path.insert(0, %r); import grade; "
            "R, n, c = grade.grade(%r); print(sum(R.values()), len(R), n)" % (
                str(self.MEASURE), str(tmp / "design" / "demo"))], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        passed, total, files = map(int, r.stdout.split())
        self.assertEqual(total, 13)
        self.assertEqual(files, 7)
        self.assertGreaterEqual(passed, 11)


class ScaffoldFlat(unittest.TestCase):
    SCRIPT = REPO / "plugins" / "krafterlabs-design" / "skills" / "ui-spec-designer" / "scripts" / "scaffold.py"

    def run_in(self, cwd, *args):
        return subprocess.run([sys.executable, str(self.SCRIPT), *args], cwd=cwd, capture_output=True, text=True)

    def test_flat_writes_directly_and_refuses_a_non_empty_folder(self):
        with tempfile.TemporaryDirectory() as d:
            r = self.run_in(d, "--flat", "--out", "pack")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(len(list((Path(d) / "pack").iterdir())), 7)
            self.assertEqual(self.run_in(d, "--flat", "--out", "pack").returncode, 1)

    def test_flat_rejects_a_slug_and_missing_slug_is_an_error(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(self.run_in(d, "x", "--flat", "--out", "p").returncode, 2)
            self.assertEqual(self.run_in(d).returncode, 2)


class SyncDesignAndContrast(unittest.TestCase):
    SK = REPO / "plugins" / "krafterlabs-design" / "skills" / "ui-spec-designer"

    def run_py(self, script, *args):
        return subprocess.run([sys.executable, str(self.SK / "scripts" / script), *args], capture_output=True, text=True)

    def test_sample_design_is_in_sync(self):
        self.assertEqual(self.run_py("sync_design.py", str(self.SK / "assets"), "--check").returncode, 0)

    def test_drift_is_detected_and_repaired(self):
        with tempfile.TemporaryDirectory() as d:
            pack = Path(d) / "p"
            shutil.copytree(self.SK / "assets", pack)
            dm = pack / "DESIGN.md"
            dm.write_text(dm.read_text(encoding="utf-8").replace('bg-base: "#F7F7F5"', 'bg-base: "#000000"', 1), encoding="utf-8")
            self.assertEqual(self.run_py("sync_design.py", str(pack), "--check").returncode, 1)
            self.assertEqual(self.run_py("sync_design.py", str(pack)).returncode, 0)
            self.assertEqual(self.run_py("sync_design.py", str(pack), "--check").returncode, 0)
            self.assertIn("#F7F7F5", dm.read_text(encoding="utf-8"))

    def test_contrast_pass_fail_and_bad_input(self):
        self.assertEqual(self.run_py("contrast.py", "#1A1C1E", "#F7F7F5").returncode, 0)
        self.assertEqual(self.run_py("contrast.py", "#777777", "#FFFFFF").returncode, 1)
        self.assertEqual(self.run_py("contrast.py", "#777777", "#FFFFFF", "--min", "3").returncode, 0)
        self.assertEqual(self.run_py("contrast.py", "red", "#FFFFFF").returncode, 2)


class PaletteAndSurface(unittest.TestCase):
    SK = REPO / "plugins" / "krafterlabs-design" / "skills" / "ui-spec-designer"

    def run_py(self, script, *args, cwd=None):
        return subprocess.run([sys.executable, str(self.SK / "scripts" / script), *args], cwd=cwd, capture_output=True, text=True)

    def test_palette_is_deterministic_and_yields_a_valid_pack_for_any_accent(self):
        for accent in ("#E4572E", "#FFD60A", "#000000", "#FFFFFF"):
            with tempfile.TemporaryDirectory() as d:
                pack = Path(d) / "p"
                shutil.copytree(self.SK / "assets", pack)
                self.assertEqual(self.run_py("palette.py", accent, "--write", str(pack)).returncode, 0)
                self.assertEqual(self.run_py("sync_design.py", str(pack)).returncode, 0)
                self.assertEqual(self.run_py("sync_preview.py", str(pack)).returncode, 0)
                out = self.run_py("validate.py", str(pack)).stdout
                other = [l for l in out.splitlines() if l.startswith("FAIL  ") and "sample marker" not in l]
                self.assertEqual(other, [], accent)
        self.assertEqual(self.run_py("palette.py", "#2F5BEA").stdout, self.run_py("palette.py", "#2F5BEA").stdout)

    def test_theme_file_sets_accent_neutral_and_offline_font_stacks(self):
        with tempfile.TemporaryDirectory() as d:
            pack = Path(d) / "p"
            shutil.copytree(self.SK / "assets", pack)
            theme = Path(d) / "t.json"
            theme.write_text(json.dumps({"name": "Ocean", "primary": "#1A6B8A", "neutral": "#2D3E4A",
                                         "fonts": {"body": "Inter", "mono": "JetBrains Mono"}}), encoding="utf-8")
            self.assertEqual(self.run_py("palette.py", "--theme", str(theme), "--write", str(pack)).returncode, 0)
            self.assertEqual(self.run_py("sync_design.py", str(pack)).returncode, 0)
            self.assertEqual(self.run_py("sync_preview.py", str(pack)).returncode, 0)
            tok = json.loads((pack / "tokens.json").read_text(encoding="utf-8"))
            self.assertEqual(tok["font"]["family"]["sans"]["$value"][-1], "sans-serif")
            self.assertEqual(tok["font"]["family"]["sans"]["$value"][0], "system-ui")
            self.assertEqual(tok["font"]["family"]["mono"]["$value"][-1], "monospace")
            out = self.run_py("validate.py", str(pack)).stdout
            self.assertEqual([l for l in out.splitlines() if l.startswith("FAIL  ") and "sample marker" not in l], [])
            same = self.run_py("palette.py", "#1A6B8A", "--neutral-hue", "205").stdout
            self.assertEqual(self.run_py("palette.py", "--theme", str(theme)).stdout.count("#"), same.count("#"))
        for bad in ("{}", "[]", "not json"):
            with tempfile.TemporaryDirectory() as d:
                (Path(d) / "t.json").write_text(bad, encoding="utf-8")
                self.assertEqual(self.run_py("palette.py", "--theme", str(Path(d) / "t.json")).returncode, 2, bad)
        self.assertEqual(self.run_py("palette.py", "--theme", "/nonexistent.json").returncode, 2)

    def test_font_stacks_are_offline_and_end_in_a_generic_family(self):
        sys.path.insert(0, str(self.SK / "scripts"))
        import palette
        self.assertEqual(palette.font_stack("Inter")[-1], "sans-serif")
        self.assertEqual(palette.font_stack("Playfair Display"), ["Georgia", "Times New Roman", "serif"])
        self.assertEqual(palette.font_stack("Arial")[0], "Arial")
        self.assertEqual(palette.font_stack("Fira Code")[-1], "monospace")

    def test_palette_rejects_bad_input(self):
        self.assertEqual(self.run_py("palette.py", "blue").returncode, 2)

    def test_scaffold_records_the_surface(self):
        with tempfile.TemporaryDirectory() as d:
            r = self.run_py("scaffold.py", "t", "--surface", "tui", cwd=d)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn('"surface": "tui"', (Path(d) / "design" / "t" / "tokens.json").read_text(encoding="utf-8"))
            self.assertIn("may omit", r.stdout)
            self.assertEqual(self.run_py("scaffold.py", "u", "--surface", "fridge", cwd=d).returncode, 2)


if __name__ == "__main__":
    unittest.main()


class PromptAndShip(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.pack = self.tmp / "demo"
        shutil.copytree(SKILL / "assets", self.pack)
        (self.pack / "preview-app-shell.html").unlink()
        for f in self.pack.iterdir():  # a finished pack has no sample markers
            if f.suffix in (".md", ".json", ".html"):
                f.write_text(f.read_text(encoding="utf-8").replace("<!-- ui-spec-designer:sample -->\n", "").replace("ui-spec-designer:sample", "done"), encoding="utf-8")

    def fails(self):
        return [l for l in run("validate.py", str(self.pack)).stdout.splitlines() if l.startswith("FAIL  ")]

    def test_prompt_is_required_and_must_name_real_files(self):
        self.assertEqual(self.fails(), [])
        p = self.pack / "PROMPT.md"
        text = p.read_text(encoding="utf-8")
        p.write_text(text.replace("`UX-SPEC.md`", "`UX-SPEC.md` `NOPE.md`"), encoding="utf-8")
        self.assertTrue(any("NOPE.md" in l for l in self.fails()))
        p.write_text(text.replace("`tokens.json`", "tokens"), encoding="utf-8")
        self.assertTrue(any("does not name tokens.json" in l for l in self.fails()))
        p.unlink()
        self.assertTrue(any("PROMPT.md: missing" in l for l in self.fails()))

    def test_ship_refuses_an_invalid_pack_and_writes_a_reproducible_archive(self):
        import zipfile, hashlib
        out = self.tmp / "o.zip"
        (self.pack / "PROMPT.md").unlink()
        self.assertEqual(run("ship.py", str(self.pack), "--out", str(out), cwd=self.tmp).returncode, 1)
        self.assertFalse(out.exists())
        shutil.copy2(SKILL / "assets" / "PROMPT.md", self.pack / "PROMPT.md")
        t = self.pack / "PROMPT.md"
        t.write_text(t.read_text(encoding="utf-8").replace("<!-- ui-spec-designer:sample -->\n", ""), encoding="utf-8")
        r = run("ship.py", str(self.pack), "--stack", "react", "--out", str(out), cwd=self.tmp)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        first = out.read_bytes()
        run("ship.py", str(self.pack), "--stack", "react", "--out", str(out), cwd=self.tmp)
        self.assertEqual(out.read_bytes(), first)
        with zipfile.ZipFile(out) as z:
            self.assertEqual(z.namelist()[0], "PROMPT.md")
            self.assertEqual(z.namelist()[-1], "MANIFEST.json")
            m = json.loads(z.read("MANIFEST.json"))
            self.assertEqual(m["stack"], "react")
            self.assertNotIn("date", m)
            for f in m["files"]:
                self.assertEqual(hashlib.sha256(z.read(f["name"])).hexdigest(), f["sha256"])
            self.assertNotIn(b"\n  ", z.read("tokens.json"))

    def test_ship_leaves_out_a_preview_that_inlines_a_library(self):
        pv = self.pack / "preview.html"
        pv.write_text(pv.read_text(encoding="utf-8").replace("</body>", "<script>/*" + "x" * 30000 + "*/</script></body>"), encoding="utf-8")
        out = self.tmp / "o.zip"
        r = run("ship.py", str(self.pack), "--out", str(out), cwd=self.tmp)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("left out", r.stdout)
        import zipfile
        self.assertNotIn("preview.html", zipfile.ZipFile(out).namelist())
