"""Proof tests for the skill text of test level `none` — standard library only.

Each test comes from a Test Plan row of bundle 2026-12-17.add_a_fourth_test_level_tests_none
(phase-04-specification/phase.md#test-plan) and the planned text in that plan's appendix. A text
check reads only the place its row names: a section from its heading to the next heading of the
same or a higher level, a table row, or a fenced block. Line ends are normalised (CRLF to LF), and
a paragraph is matched with its line breaks folded to spaces.
"""

import pathlib
import re
import subprocess
import sys
import unittest

REPO = pathlib.Path(__file__).resolve().parents[2]
SDD = REPO / "skills" / "sdd"
GOVERNING = SDD / "sdd-governing-workflow" / "SKILL.md"
REFS = SDD / "sdd-governing-workflow" / "references"
CONFIGURATION = REFS / "configuration.md"
CONFIG_UPGRADE = REFS / "config-upgrade.md"
AUTONOMOUS_EXECUTION = REFS / "delegated-execution.md"
SPECIFICATION = SDD / "sdd-specification" / "SKILL.md"
SPECIFICATION_AUTO = SDD / "sdd-specification" / "references" / "delegated.md"
IMPLEMENTATION = SDD / "sdd-implementation" / "SKILL.md"
IMPLEMENTATION_AUTO = SDD / "sdd-implementation" / "references" / "delegated.md"
RETROSPECTIVE = SDD / "sdd-retrospective" / "SKILL.md"
TESTING_CLASSES = REPO / "skills" / "code" / "code-review" / "references" / "domains" / "testing" / "CLASSES.md"
README = REPO / "README.md"
GUARDRAILS = REPO / "scripts" / "check_guardrails.py"


def text_of(path):
    return pathlib.Path(path).read_text(encoding="utf-8").replace("\r\n", "\n")


def fold(text):
    """Join wrapped lines so a sentence that spans two lines matches as one."""
    return re.sub(r"[ \t]*\n[ \t]*(?![-*|#>]|\d+\.|\n)", " ", text)


def section(text, heading_re):
    """Text from the first heading whose title matches heading_re to the next heading of the same
    or a higher level, skipping fenced code; None when there is no such heading."""
    out, level, fence = None, None, False
    for line in text.split("\n"):
        if re.match(r"^\s*(```|~~~)", line):
            fence = not fence
        m = None if fence else re.match(r"^(#{1,6})\s+(.*)$", line)
        if out is None:
            if m and re.search(heading_re, m.group(2)):
                out, level = [line], len(m.group(1))
        else:
            if m and len(m.group(1)) <= level:
                break
            out.append(line)
    return None if out is None else "\n".join(out)


def block_after(text, marker_re):
    """The paragraph (lines up to a blank line) that starts at the first line matching marker_re."""
    lines = text.split("\n")
    for i, line in enumerate(lines):
        if re.search(marker_re, line):
            out = []
            for l in lines[i:]:
                if not l.strip():
                    break
                out.append(l)
            return "\n".join(out)
    return None


def table_row(text, first_cell):
    for line in text.split("\n"):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.lstrip().startswith("|") and cells and cells[0] == first_cell:
            return line
    return None


def fenced(text, after_re, lang="yaml"):
    """The first fenced block of the given language after the first line matching after_re."""
    m = re.search(after_re, text, re.M)
    if not m:
        return None
    f = re.search(r"```" + lang + r"\n(.*?)\n```", text[m.end():], re.S)
    return f.group(1) if f else None


class TextCase(unittest.TestCase):
    def sec(self, path, heading_re):
        s = section(text_of(path), heading_re)
        self.assertIsNotNone(s, f"no heading /{heading_re}/ in {path}")
        return s


class ConfigurationKeyTest(TextCase):
    def test_tests_key_lists_none(self):
        # 2026-12-17.add_a_fourth_test_level_tests_none/T-2
        keys = self.sec(CONFIGURATION, r"^Keys$")
        row = table_row(keys, "`tests`")
        self.assertIsNotNone(row)
        self.assertIn("`none` · `light` · `standard` · `full`", row)
        row = table_row(keys, "`phases.<phase>.tests`")
        self.assertIsNotNone(row)
        self.assertIn("`inherit` · `none` · `light` · `standard` · `full`", row)
        conf = self.sec(GOVERNING, r"^Configuration$")
        row = table_row(conf, "`tests`")
        self.assertIsNotNone(row)
        self.assertIn("`none` · `light` · `standard` · `full` (`standard`)", row)
        failsafe = fold(self.sec(GOVERNING, r"^Effective settings$"))
        self.assertIn("A `tests` value that is present but invalid counts as `full` at that level"
                      " — the deepest testing, never a shallower one.", failsafe)


class TestsQuestionTest(TextCase):
    def test_tests_question_offers_none(self):
        # 2026-12-17.add_a_fourth_test_level_tests_none/T-3
        step = self.sec(GOVERNING, r"^Step 1 — Resolve the bundle")
        para = block_after(step, r"Then ask the test level")
        self.assertIsNotNone(para)
        flat = fold(para)
        self.assertIn("options `none`, `light`, `standard`, `full`", flat)
        self.assertIn("Leave `none` out when the Work kind answer is `refactoring`.", flat)
        self.assertIn('- `none` — "No new tests; the Test Plan says why; the existing suite still runs"', para)
        self.assertIn("Test level: none / light / standard / full", fold(step))


class SpecificationTestPlanTest(TextCase):
    def test_test_plan_at_level_none(self):
        # 2026-12-17.add_a_fourth_test_level_tests_none/T-4
        plan = fold(self.sec(SPECIFICATION, r"^Test Plan$"))
        self.assertIn("**Level `none`.** At level `none` no requirement needs a Proof row.", plan)
        self.assertIn("`Test Plan — kind fix, profile none, level none.`", plan)
        self.assertIn("at least one `none` row", plan)
        self.assertIn("`none, because <the reason>`", plan)
        self.assertIn("is written and checked in Phase 05 by its class, with no mutant check", plan)
        self.assertIn("`none` is not allowed for a refactoring", plan)
        self.assertIn("that is a stop in a delegated mode and a question to the Architect in `interactive` and `guided` mode", plan)
        self.assertIn("Every requirement `R-<n>` of the specification has at least one `proof-*` row"
                      " — except at level `none`.", plan)
        auto = fold(text_of(SPECIFICATION_AUTO))
        self.assertIn("At level `none`, a requirement needs no `proof-*` row and a scenario needs no test:"
                      " it needs the check the plan names for it.", auto)


class ExistingSuiteTest(TextCase):
    def test_existing_suite_step(self):
        # 2026-12-17.add_a_fourth_test_level_tests_none/T-8
        text = text_of(IMPLEMENTATION)
        at44 = text.find("#### 4.4 — The test runs and the register")
        at45 = text.find("#### 4.5 — The existing suite (level `none`)")
        self.assertTrue(0 <= at44 < at45, "Step 4.5 must follow Step 4.4")
        step = fold(self.sec(IMPLEMENTATION, r"^4\.5 — The existing suite"))
        self.assertIn("run the project's existing test suite with the command from the Phase 02 test conventions", step)
        self.assertIn("It must pass", step)
        self.assertIn('<a id="existing-suite"></a> ## Existing suite', step)
        self.assertIn('write "no suite" with the Phase 02 evidence', step)
        mutant = self.sec(IMPLEMENTATION, r"^4\.3 — Mutant check")
        self.assertIsNotNone(table_row(mutant, "`none`"))
        self.assertIn("no test", table_row(mutant, "`none`"))
        qc = self.sec(IMPLEMENTATION, r"^Phase 05a complete when")
        self.assertIn("- [ ] At level `none`: the existing suite ran and passed, or its absence is recorded"
                      " (`## Existing suite`)", qc)


class AutonomousAcceptTest(TextCase):
    def test_accept_at_none_rests_on_evidence(self):
        # 2026-12-17.add_a_fourth_test_level_tests_none/T-9
        accept = fold(block_after(text_of(IMPLEMENTATION_AUTO), r"^- \*\*Step 7 \(accept\)\.\*\*") or "")
        self.assertIn("at level `none`, every acceptance scenario has instead either a passing planned test"
                      " or a cited check that shows its THEN (a command and its output, or a `file:line`),"
                      " the build is clean, and the existing suite of Step 4.5 passed or is recorded as"
                      ' "no suite";', accept)


class ArchitectOnlyTest(TextCase):
    def test_only_the_architect_sets_none(self):
        # 2026-12-17.add_a_fourth_test_level_tests_none/T-10
        stays = self.sec(AUTONOMOUS_EXECUTION, r"^What stays with the Architect$")
        self.assertIn("5. waives a planned test, or sets or lowers the test level to `none` (Invariant 10);", stays)
        inv = fold(self.sec(GOVERNING, r"^Invariants$"))
        self.assertIn("waives a test, sets the test level to `none`,", inv)
        self.assertIn("every requirement has a Proof test, except at test level `none` (see **Tests**)", inv)
        keys = fold(self.sec(CONFIGURATION, r"^Keys$"))
        self.assertIn("Setting or lowering a bundle to `none` is the Architect's decision only, never a"
                      " delegated one.", keys)


class TemplateVersionTest(TextCase):
    def test_template_version_and_readme_copy(self):
        # 2026-12-17.add_a_fourth_test_level_tests_none/T-11
        templates = self.sec(CONFIGURATION, r"^Templates$")
        block = fenced(templates, r"^`\.speccen/speccen-config\.yaml`")
        self.assertIsNotNone(block)
        self.assertIn("\nversion: 6 ", block)
        lines = block.split("\n")
        i = lines.index("#   light     red-first and green for every Proof and Regression test; no mutant checks")
        self.assertEqual(lines[i - 1], "#   none      no new tests are required; the Test Plan says why; the existing suite still runs")
        self.assertIn("#   tests       inherit · none · light · standard · full — see the top-level tests", lines)
        readme = fenced(text_of(README), r"^### The project defaults")
        self.assertEqual(readme, block)
        upgrade = fold(text_of(CONFIG_UPGRADE))
        self.assertIn("An upgrade to version 5 inserts one comment line into the top-level `tests` block,"
                      " directly above `#   light`", upgrade)
        self.assertIn("When an existing key gains a value, its `version` goes up by one too, and the comment"
                      " line for the value is inserted; no value changes.", upgrade)
        step0 = fold(self.sec(GOVERNING, r"^Step 0 — Bring the project configuration up to date"))
        self.assertIn("If its `version` is the current one (`6`), do nothing.", step0)


class RetrospectiveAndReviewTest(TextCase):
    def test_reason_audit_and_missing_proof(self):
        # 2026-12-17.add_a_fourth_test_level_tests_none/T-12
        retro = fold(self.sec(RETROSPECTIVE, r"^Step 3 — Perform the review"))
        self.assertIn("At test level `none`, a requirement without a Proof test is not a finding, and neither"
                      " is a missing mutant.", retro)
        self.assertIn("a delivered change that is larger than its reason claims — more files, a new"
                      " behaviour, a refactoring — is a finding.", retro)
        row = table_row(text_of(TESTING_CLASSES), "`testing.missing-proof`")
        self.assertIsNotNone(row)
        self.assertIn("Not at test level `none`", row)


class GuardrailTest(unittest.TestCase):
    def test_guardrail_check_passes(self):
        # 2026-12-17.add_a_fourth_test_level_tests_none/T-13
        r = subprocess.run([sys.executable, "-I", str(GUARDRAILS)], capture_output=True, text=True,
                           encoding="utf-8", cwd=REPO)
        self.assertEqual((r.returncode, r.stdout.strip().splitlines()[-1:]), (0, ["ok"]), r.stdout)


if __name__ == "__main__":
    unittest.main()
