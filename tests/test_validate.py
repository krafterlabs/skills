import json
import unittest

from tests.helpers import GOOD_DESCRIPTION, TempRepo, evals, load_tool, plugin_json, skill_md

validate = load_tool("validate.py", "validate_tool")


class ValidateCase(TempRepo):
    def setUp(self):
        super().setUp()
        self._root, self._errors = validate.ROOT, validate.errors
        validate.ROOT, validate.errors = self.root, []
        self.addCleanup(self.restore)

    def restore(self):
        validate.ROOT, validate.errors = self._root, self._errors

    def problems(self):
        return "\n".join(validate.errors)

    def assertHas(self, fragment):
        self.assertIn(fragment, self.problems())

    def assertClean(self):
        self.assertEqual(validate.errors, [], self.problems())


class NameAndFrontmatter(unittest.TestCase):
    def test_valid_names(self):
        for n in ("a", "demo", "demo-skill", "a1-b2", "x" * 64):
            self.assertTrue(validate.valid_name(n), n)

    def test_invalid_names(self):
        for n in ("", "Demo", "-a", "a-", "a--b", "a_b", "x" * 65, "a b"):
            self.assertFalse(validate.valid_name(n), n)

    def test_frontmatter_scalars_and_folded_description(self):
        fm = validate.parse_frontmatter("---\nname: a\ndescription: >\n  one\n  two\n---\nbody")
        self.assertEqual(fm, {"name": "a", "description": "one two"})

    def test_frontmatter_missing(self):
        self.assertIsNone(validate.parse_frontmatter("# no frontmatter"))

    def test_metadata_block(self):
        text = skill_md(version='"1.2.3"')
        self.assertEqual(validate.metadata_block(text), {"version": "1.2.3"})
        self.assertEqual(validate.metadata_block("# nothing"), {})

    def test_semver(self):
        for v in ("0.1.0", "10.20.30", "1.0.0-rc.1"):
            self.assertTrue(validate.SEMVER_RE.match(v), v)
        for v in ("1", "1.0", "v1.0.0", "1.0.0.0", ""):
            self.assertFalse(validate.SEMVER_RE.match(v), v)


class SkillRules(ValidateCase):
    def check(self, **kw):
        validate.errors.clear()
        d = self.make_skill(skill=kw.pop("skill", None), ev=kw.pop("ev", None))
        validate.check_skill(d)

    def test_good_skill_passes(self):
        self.check()
        self.assertClean()

    def test_missing_version_metadata(self):
        self.check(skill=skill_md(version=None))
        self.assertHas("semver 'version'")

    def test_non_semver_version(self):
        self.check(skill=skill_md(version='"one"'))
        self.assertHas("semver 'version'")

    def test_missing_license(self):
        self.check(skill=skill_md(license_=None))
        self.assertHas("needs 'license'")

    def test_name_must_match_folder(self):
        self.check(skill=skill_md(name="other"))
        self.assertHas("must equal folder")

    def test_each_required_section(self):
        for missing in ("When to use", "Steps", "Output"):
            keep = tuple(s for s in ("When to use", "Steps", "Output") if s != missing)
            self.check(skill=skill_md(sections=keep))
            self.assertHas(f"missing required section '## {missing.title()}'")

    def test_section_match_is_case_insensitive(self):
        self.check(skill=skill_md(sections=("WHEN TO USE", "steps", "Output")))
        self.assertClean()

    def test_missing_title(self):
        self.check(skill=skill_md(title=False))
        self.assertHas("'# Title'")

    def test_description_needs_trigger_words(self):
        self.check(skill=skill_md(description="Greets people with a friendly hello message."))
        self.assertHas("explicit trigger conditions")

    def test_description_too_short(self):
        self.check(skill=skill_md(description="Use when asked."))
        self.assertHas("min 40")

    def test_description_too_long(self):
        self.check(skill=skill_md(description="Use when asked. " + "x" * 1030))
        self.assertHas("max 1024")

    def test_description_rejects_angle_brackets(self):
        self.check(skill=skill_md(description=GOOD_DESCRIPTION + " <b>"))
        self.assertHas("'<' or '>'")

    def test_over_500_lines(self):
        self.check(skill=skill_md(extra="\nline" * 500))
        self.assertHas("exceeds 500 lines")

    def test_exactly_500_lines_is_allowed(self):
        base = skill_md()
        pad = 500 - len(base.splitlines())
        self.check(skill=base + "\n" * pad)
        self.assertNotIn("exceeds", self.problems())

    def test_missing_frontmatter(self):
        self.check(skill="# just a title\n")
        self.assertHas("missing YAML frontmatter")

    def test_broken_relative_reference(self):
        self.check(skill=skill_md(extra="\nSee [x](references/NOPE.md)\n"))
        self.assertHas("broken reference")

    def test_absolute_path_reference(self):
        self.check(skill=skill_md(extra="\nSee [x](/etc/passwd)\n"))
        self.assertHas("absolute path")

    def test_missing_evals(self):
        self.check(ev=False)
        self.assertHas("missing evals.json")


class EvalRules(ValidateCase):
    def check(self, ev):
        validate.errors.clear()
        validate.check_skill(self.make_skill(ev=ev))

    def test_minimum_counts(self):
        for kw, key in ((dict(triggers=4), "trigger_cases"), (dict(negatives=2), "negative_cases"),
                        (dict(assertions=1), "quality_assertions")):
            self.check(evals(**kw))
            self.assertHas(f"'{key}' needs at least")

    def test_wrong_skill_name(self):
        self.check(evals(skill="nope"))
        self.assertHas("'skill' must equal")

    def test_wrong_polarity(self):
        bad = json.loads(evals())
        bad["trigger_cases"][0]["should_trigger"] = False
        self.check(json.dumps(bad))
        self.assertHas("should_trigger: true")
        bad = json.loads(evals())
        bad["negative_cases"][0]["should_trigger"] = True
        self.check(json.dumps(bad))
        self.assertHas("should_trigger: false")

    def test_invalid_json(self):
        self.check("{not json")
        self.assertHas("invalid JSON")


class PluginRules(ValidateCase):
    def check(self, manifest=None, name="demo"):
        validate.errors.clear()
        self.write(f"plugins/{name}/plugin.json", manifest if manifest is not None else plugin_json(name))
        validate.check_plugin(self.root / "plugins" / name)

    def test_good_plugin(self):
        self.check()
        self.assertClean()

    def test_each_required_string_field(self):
        for field in ("version", "description", "license", "homepage", "repository", "category"):
            self.check(plugin_json(**{field: None}))
            self.assertHas(f"missing '{field}'")

    def test_missing_author_name(self):
        self.check(plugin_json(author={}))
        self.assertHas("author.name")

    def test_keywords_must_be_non_empty_strings(self):
        for bad in ([], "x", [""], [1]):
            self.check(plugin_json(keywords=bad))
            self.assertHas("'keywords' must be")

    def test_bad_semver(self):
        self.check(plugin_json(version="1.0"))
        self.assertHas("not semver")

    def test_description_cap(self):
        self.check(plugin_json(description="x" * 301))
        self.assertHas("over 300 chars")

    def test_name_must_match_folder(self):
        self.check(plugin_json(name="other"), name="demo")
        self.assertHas("must equal folder")

    def test_missing_manifest(self):
        validate.errors.clear()
        (self.root / "plugins" / "bare").mkdir(parents=True)
        validate.check_plugin(self.root / "plugins" / "bare")
        self.assertHas("missing plugin.json")

    def test_components_must_not_live_in_manifest_dir(self):
        self.write("plugins/demo/.claude-plugin/skills/x.md", "x")
        self.check()
        self.assertHas("component folders must live at the plugin root")

    def test_command_needs_description(self):
        self.write("plugins/demo/commands/ok.md", "---\ndescription: Does a thing\n---\nbody")
        self.write("plugins/demo/commands/bad.md", "no frontmatter")
        self.check()
        self.assertHas("commands/bad.md")
        self.assertNotIn("commands/ok.md", self.problems())

    def test_skills_are_checked(self):
        self.make_skill(skill=skill_md(version=None))
        self.check()
        self.assertHas("semver 'version'")


class Main(ValidateCase):
    def test_exit_codes(self):
        self.write("plugins/demo/plugin.json", plugin_json())
        self.assertEqual(validate.main(), 0)
        self.write("plugins/demo/plugin.json", plugin_json(version="x"))
        validate.errors.clear()
        self.assertEqual(validate.main(), 1)


if __name__ == "__main__":
    unittest.main()
