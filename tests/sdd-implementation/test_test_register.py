"""Tests for skills/sdd/sdd-implementation/scripts/test_register.py — test level — standard library only.

Each test builds a throwaway git repository with one bundle: two Proof tests (T-1 unit, T-2
integration), a mutant run for T-1 only, and a config file set per test. They call the CLI at its
boundary: `sync <bundle> --final [--write]`.
"""

import pathlib
import subprocess
import sys
import tempfile
import unittest

REPO = pathlib.Path(__file__).resolve().parents[2]
SCRIPT = REPO / "skills" / "sdd" / "sdd-implementation" / "scripts" / "test_register.py"
BUNDLE_ID = "2026-12-04.sample"

PLAN = """# Phase 04

Test Plan — kind feature, profile default.
{extra}
| ID | Target | Type | Class | Traces to | When | Retire when | What must be true |
|---|---|---|---|---|---|---|---|
| T-1 | rule | unit | proof-1 | R-1 | first | — | rule holds |
| T-2 | flow | integration | proof-1 | R-2 | first | — | flow holds |
"""
SPEC = "### Requirement R-1\n\n### Requirement R-2\n"
RUNS = """# Phase 05

## Test runs

| ID | Check | Result | Commit | Evidence |
|---|---|---|---|---|
| T-1 | red-first | red | a1 | x |
| T-1 | green | pass | a2 | x |
| T-1 | mutant | killed | a2 | x |
| T-2 | red-first | red | a1 | x |
| T-2 | green | pass | a2 | x |
"""


def git(repo, *args):
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


class LevelTests(unittest.TestCase):
    def make(self, project=None, bundle=None, plan_extra="", runs=RUNS, local=None, bundle_local=None):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        repo = pathlib.Path(tmp.name)
        git(repo, "init", "-q")
        b = repo / ".speccen" / "bundles" / BUNDLE_ID
        (b / "phase-04-specification").mkdir(parents=True)
        (b / "phase-05-implementation").mkdir(parents=True)
        (b / "STATE.md").write_text("---\ntype: State\n---\n", encoding="utf-8")
        (b / "phase-04-specification" / "phase.md").write_text(PLAN.format(extra=plan_extra), encoding="utf-8")
        (b / "phase-04-specification" / "specification.md").write_text(SPEC, encoding="utf-8")
        (b / "phase-05-implementation" / "phase.md").write_text(runs, encoding="utf-8")
        for content, fname, base in ((project, "speccen-config.yaml", repo / ".speccen"),
                                     (local, "speccen-config.local.yaml", repo / ".speccen"),
                                     (bundle, "speccen-config.yaml", b),
                                     (bundle_local, "speccen-config.local.yaml", b)):
            if content is not None:
                (base / fname).write_text(content, encoding="utf-8")
        (repo / "tests").mkdir()
        (repo / "tests" / "t.py").write_text(f"# {BUNDLE_ID}/T-1\n# {BUNDLE_ID}/T-2\n", encoding="utf-8")
        git(repo, "add", "tests/t.py")
        return repo, b

    def sync(self, b, *extra):
        r = subprocess.run([sys.executable, "-I", str(SCRIPT), "sync", str(b), "--final", *extra],
                           capture_output=True, text=True, encoding="utf-8")
        return r.returncode, r.stdout

    def test_full_fails_and_names_the_integration_test(self):
        _, b = self.make(project="tests: full\n")
        code, out = self.sync(b)
        self.assertEqual(code, 1)
        self.assertIn("[T-2 | not proof]", out)
        self.assertNotIn("[T-1 |", out)

    def test_standard_passes_without_integration_mutant(self):
        _, b = self.make(project="tests: standard\n")
        code, out = self.sync(b)
        self.assertEqual((code, out.strip()), (0, "ok"))

    def test_standard_still_requires_unit_mutant(self):
        runs = RUNS.replace("| T-1 | mutant | killed | a2 | x |\n", "")
        _, b = self.make(project="tests: standard\n", runs=runs)
        code, out = self.sync(b)
        self.assertEqual(code, 1)
        self.assertIn("[T-1 | not proof]", out)

    def test_light_needs_no_mutant_at_all(self):
        runs = RUNS.replace("| T-1 | mutant | killed | a2 | x |\n", "")
        _, b = self.make(project="tests: light\n", runs=runs)
        self.assertEqual(self.sync(b)[0], 0)

    def test_light_still_requires_red_first_and_green(self):
        runs = RUNS.replace("| T-2 | red-first | red | a1 | x |\n", "").replace("| T-2 | green | pass | a2 | x |\n", "")
        _, b = self.make(project="tests: light\n", runs=runs)
        code, out = self.sync(b)
        self.assertEqual(code, 1)
        self.assertIn("[T-2 | not seen red first]", out)
        self.assertIn("[T-2 | not passing]", out)

    def test_absent_key_is_standard(self):
        _, b = self.make(project="mode: gated\n")
        self.assertEqual(self.sync(b)[0], 0)

    def test_invalid_value_is_full(self):
        _, b = self.make(project="tests: lite\n")
        self.assertEqual(self.sync(b)[0], 1)

    def test_bundle_overrides_project(self):
        _, b = self.make(project="tests: full\n", bundle="tests: standard\n")
        self.assertEqual(self.sync(b)[0], 0)

    def test_phase_overrides_top_level(self):
        cfg = "tests: full\nphases:\n  implementation:\n    tests: standard\n    lock: false\n"
        _, b = self.make(bundle=cfg)
        self.assertEqual(self.sync(b)[0], 0)

    def test_phase_inherit_falls_back(self):
        cfg = "tests: standard\nphases:\n  implementation:\n    tests: inherit\n"
        _, b = self.make(bundle=cfg)
        self.assertEqual(self.sync(b)[0], 0)

    def test_local_overrides_bundle_but_project_lock_wins(self):
        _, b = self.make(project="tests: full\nlock: true\n", bundle="tests: light\n")
        self.assertEqual(self.sync(b)[0], 1)

    def test_bundle_local_overrides_bundle(self):
        _, b = self.make(bundle="tests: full\n", bundle_local="tests: light\n")
        self.assertEqual(self.sync(b)[0], 0)

    def test_fast_types_line_widens_standard(self):
        _, b = self.make(project="tests: standard\n", plan_extra="Fast types: unit, integration\n",
                         runs=RUNS)
        code, out = self.sync(b)
        self.assertEqual(code, 1)
        self.assertIn("[T-2 | not proof]", out)

    def test_register_states_level_and_lists_skipped_proofs(self):
        _, b = self.make(project="tests: standard\n")
        self.assertEqual(self.sync(b, "--write")[0], 0)
        text = (b / "test-register.md").read_text(encoding="utf-8")
        self.assertIn("**Test level:** standard", text)
        self.assertIn("mutant not required at level standard", text)
        self.assertIn("- T-2 (integration, proof-1) — mutant not required at level standard", text)
        self.assertNotIn("- T-1 (", text)

    def test_register_at_full_lists_none(self):
        _, b = self.make(project="tests: full\n")
        self.sync(b, "--write")
        text = (b / "test-register.md").read_text(encoding="utf-8")
        self.assertIn("## Mutant not required\n\nnone", text)


M = "2026-12-17.add_a_fourth_test_level_tests_none"
NONE_PLAN = """# Phase 04

Test Plan — kind {kind}, profile none, level none.

| ID | Target | Type | Class | Traces to | When | Retire when | What must be true |
|---|---|---|---|---|---|---|---|
| T-1 | the whole change | — | none | — | — | — | none, because the change is one line |
"""


class NoneLevelTests(unittest.TestCase):
    """Test level `none` (bundle 2026-12-17.add_a_fourth_test_level_tests_none, Test Plan T-1, T-5 – T-7, T-14).

    Reuses the LevelTests fixture helpers without inheriting its tests."""

    make = LevelTests.make
    sync = LevelTests.sync

    def make_none(self, level, kind="feature", plan=None, runs="# Phase 05\n"):
        _, b = self.make(project=f"tests: {level}\n", runs=runs)
        (b / "phase-04-specification" / "phase.md").write_text(
            plan if plan is not None else NONE_PLAN.format(kind=kind), encoding="utf-8")
        if plan is None:  # a test-free plan: the code holds no test marker
            (b.parents[2] / "tests" / "t.py").write_text("# no test markers\n", encoding="utf-8")
        return b

    def test_none_is_a_level(self):
        # 2026-12-17.add_a_fourth_test_level_tests_none/T-1
        b = self.make_none("none")
        self.sync(b, "--write")
        text = (b / "test-register.md").read_text(encoding="utf-8")
        self.assertIn("**Test level:** none (project file, tests).", text)
        b = self.make_none("nonsense")
        self.sync(b, "--write")
        text = (b / "test-register.md").read_text(encoding="utf-8")
        self.assertIn("**Test level:** full", text)

    def test_test_free_plan_passes_at_none(self):
        # 2026-12-17.add_a_fourth_test_level_tests_none/T-5
        b = self.make_none("none")
        code, out = self.sync(b)
        self.assertEqual((code, out.strip()), (0, "ok"))
        self.assertNotIn("no proof", out)

    def test_refactoring_at_none_is_a_divergence(self):
        # 2026-12-17.add_a_fourth_test_level_tests_none/T-6
        b = self.make_none("none", kind="refactoring")
        code, out = self.sync(b)
        self.assertEqual(code, 1)
        self.assertIn("[plan | none for refactoring]", out)
        b = self.make_none("light", kind="refactoring")
        _, out = self.sync(b)
        self.assertNotIn("none for refactoring", out)

    def test_planned_test_at_none_is_still_checked(self):
        # 2026-12-17.add_a_fourth_test_level_tests_none/T-7
        runs = "# Phase 05\n\n| ID | Check | Result | Commit | Evidence |\n|---|---|---|---|---|\n| T-1 | green | pass | a2 | x |\n"
        plan = PLAN.format(extra="").replace("profile default.", "profile none, level none.")
        b = self.make_none("none", plan=plan, runs=runs)
        code, out = self.sync(b)
        self.assertEqual(code, 1)
        self.assertIn("[T-1 | not seen red first]", out)
        runs = RUNS.replace("| T-1 | mutant | killed | a2 | x |\n", "")
        b = self.make_none("none", plan=plan, runs=runs)
        code, out = self.sync(b, "--write")
        self.assertEqual((code, out.strip()), (0, "ok"))
        text = (b / "test-register.md").read_text(encoding="utf-8")
        self.assertIn("mutant not required at level none", text)

    def test_other_levels_keep_the_proof_rule(self):
        # 2026-12-17.add_a_fourth_test_level_tests_none/T-14
        for level in ("light", "standard", "full"):
            b = self.make_none(level)
            code, out = self.sync(b)
            self.assertEqual(code, 1, level)
            self.assertIn("[R-1 | no proof]", out)
            self.assertIn("[R-2 | no proof]", out)


if __name__ == "__main__":
    unittest.main()
