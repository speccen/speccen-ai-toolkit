import os
import re
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "skills", "factory", "engine"))

from factory import envelope, keys, modes, schema  # noqa: E402


class KeysTests(unittest.TestCase):
    def test_extract_keys_uppercases_and_dedupes_in_order(self):
        self.assertEqual(
            keys.extract_keys("fix acme-3949 and ACME-3949, ACME-12", keys.pattern(["ACME"])),
            ["ACME-3949", "ACME-12"],
        )

    def test_extract_keys_ignores_other_projects_and_empty(self):
        self.assertEqual(keys.extract_keys("ABC-1 UTF-8 nothing", keys.pattern(["ACME"])), [])
        self.assertEqual(keys.extract_keys(None, keys.pattern(["ACME"])), [])

    def test_several_projects_and_empty_list(self):
        self.assertEqual(keys.extract_keys("ACME-1 SHOP-2", keys.pattern(["ACME", "SHOP"])), ["ACME-1", "SHOP-2"])
        with self.assertRaises(ValueError):
            keys.pattern([])


class ModesTests(unittest.TestCase):
    def test_the_modes_are_the_ones_the_governing_skill_lists(self):
        skill = os.path.join(os.path.dirname(__file__), "..", "..", "skills", "sdd", "sdd-governing-workflow", "SKILL.md")
        with open(skill, encoding="utf-8") as f:
            listed = f.read().split("from most to least presence of the Architect:")[1].split("\n\n")[0]
        self.assertEqual(list(modes.MODES), re.findall(r"^- \*\*`(\w+)`\*\*", listed, re.MULTILINE))

    def test_the_schema_allows_exactly_the_current_modes(self):
        bundle = schema.load("speccen")["properties"]["items"]["items"]
        self.assertEqual(bundle["properties"]["mode"]["enum"], list(modes.MODES))

    def test_a_current_mode_is_read_as_it_is(self):
        for mode in ("interactive", "guided", "supervised", "autonomous", "factory"):
            self.assertEqual(modes.resolve(f"version: 6\nmode: {mode}   # a comment\n"), mode)

    def test_old_gated_is_interactive(self):
        self.assertEqual(modes.resolve("mode: gated\n", "mode: autonomous\n"), "interactive")

    def test_old_autonomous_stays_autonomous_whatever_its_stops(self):
        for stops in ("", "stops: ask\n", "stops: proceed\n"):
            self.assertEqual(modes.resolve("mode: autonomous\n" + stops), "autonomous")

    def test_without_its_own_mode_a_bundle_has_the_projects(self):
        self.assertEqual(modes.resolve("tests: light\n", "mode: supervised\n"), "supervised")
        self.assertEqual(modes.resolve("mode: inherit\n", "mode: supervised\n"), "supervised")

    def test_without_any_mode_it_is_interactive(self):
        self.assertEqual(modes.resolve("", ""), "interactive")

    def test_an_invalid_mode_is_interactive_never_the_projects(self):
        self.assertEqual(modes.resolve("mode: yolo\n", "mode: autonomous\n"), "interactive")

    def test_a_mode_inside_a_phase_is_not_the_runs_mode(self):
        self.assertEqual(modes.resolve("phases:\n  specification:\n    mode: gated\n", "mode: autonomous\n"),
                         "autonomous")


class EnvelopeAndSchemaTests(unittest.TestCase):
    def sample(self):
        return envelope.make(
            "git", "2026-12-06T00:00:00Z", "2026-09-21T00:00:00Z",
            items=[{"key": "ACME-1"}], unkeyed=[],
        )

    def test_valid_envelope_has_no_errors(self):
        self.assertEqual(schema.validate(self.sample(), schema.load("envelope")), [])

    def test_missing_read_at_is_reported(self):
        obj = self.sample()
        del obj["readAt"]
        errors = schema.validate(obj, schema.load("envelope"))
        self.assertTrue(any("readAt" in e for e in errors), errors)

    def test_bad_status_is_an_enum_error(self):
        obj = self.sample()
        obj["status"] = "maybe"
        errors = schema.validate(obj, schema.load("envelope"))
        self.assertTrue(any("status" in e and "one of" in e for e in errors), errors)

    def test_lowercase_key_fails_pattern(self):
        obj = self.sample()
        obj["items"][0]["key"] = "acme-1"
        errors = schema.validate(obj, schema.load("envelope"))
        self.assertTrue(any("key" in e for e in errors), errors)


if __name__ == "__main__":
    unittest.main()
