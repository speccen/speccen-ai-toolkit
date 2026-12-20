import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "skills", "factory", "engine"))

from factory import envelope, keys, schema  # noqa: E402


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
