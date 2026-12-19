"""Proof tests for the run modes (interactive, guided, supervised, autonomous) — standard library only.

Each test comes from a Test Plan row of bundle 2026-12-19.run_modes
(phase-04-specification/phase.md#test-plan) and the planned text in that plan's appendix. A text
check reads only the place its row names: a section from its heading to the next heading of the
same or a higher level, a table row, or a fenced block. T-10 and T-12 are the exhaustive scans and
state their scope.
"""

import json
import pathlib
import re
import subprocess
import sys
import unittest

from test_skill_text import fenced, fold, section, table_row, text_of

REPO = pathlib.Path(__file__).resolve().parents[2]
SDD = REPO / "skills" / "sdd"
GOVERNING = SDD / "sdd-governing-workflow" / "SKILL.md"
REFS = SDD / "sdd-governing-workflow" / "references"
CONFIGURATION = REFS / "configuration.md"
CONFIG_UPGRADE = REFS / "config-upgrade.md"
DELEGATED_EXECUTION = REFS / "delegated-execution.md"
FEATURE_ANALYSIS = SDD / "sdd-feature-analysis" / "SKILL.md"
INTERVIEW = SDD / "sdd-interview" / "SKILL.md"
INTENT = REPO / "skills" / "code" / "code-review" / "references" / "domains" / "resolution" / "INTENT.md"
START = REPO / "commands" / "start.md"
README = REPO / "README.md"
PLUGIN = REPO / ".claude-plugin" / "plugin.json"
MARKETPLACE = REPO / ".claude-plugin" / "marketplace.json"
GUARDRAILS = REPO / "scripts" / "check_guardrails.py"
PHASE_SKILLS = ["sdd-feature-analysis", "sdd-code-analysis", "sdd-compliance-review",
                "sdd-specification", "sdd-implementation", "sdd-close-out"]
MODES = "`interactive` · `guided` · `supervised` · `autonomous`"


class TextCase(unittest.TestCase):
    def sec(self, path, heading_re):
        s = section(text_of(path), heading_re)
        self.assertIsNotNone(s, f"no heading /{heading_re}/ in {path}")
        return s

    def row(self, text, first_cell):
        r = table_row(text, first_cell)
        self.assertIsNotNone(r, f"no table row {first_cell}")
        return r


def project_template():
    return fenced(section(text_of(CONFIGURATION), r"^Templates$") or "", r"^`\.speccen/speccen-config\.yaml`")


class ModeValuesTest(TextCase):
    def test_mode_takes_four_values(self):
        # 2026-12-19.run_modes/T-1
        keys = self.sec(CONFIGURATION, r"^Keys$")
        self.assertIn(MODES, self.row(keys, "`mode`"))
        conf = self.sec(GOVERNING, r"^Configuration$")
        self.assertIn(MODES + " (`interactive`)", self.row(conf, "`mode`"))
        failsafe = fold(self.sec(GOVERNING, r"^Effective settings$"))
        self.assertIn("every doubt resolves to `interactive`", failsafe)
        self.assertIn("A `mode` value that is **present but invalid** is `interactive`", failsafe)


class OneModePerRunTest(TextCase):
    def test_removed_keys(self):
        # 2026-12-19.run_modes/T-2
        keys = self.sec(CONFIGURATION, r"^Keys$")
        for cell in ("`stops`", "`fixes`", "`phases.<phase>.mode`", "`phases.<phase>.stops`",
                     "`phases.<phase>.fixes`"):
            self.assertIsNone(table_row(keys, cell), f"{cell} row still present")
        block = project_template()
        self.assertIsNotNone(block)
        lines = block.split("\n")
        self.assertFalse([l for l in lines if re.match(r"^\s*(stops|fixes):", l)])
        at = lines.index("phases:")
        self.assertFalse([l for l in lines[at:] if re.match(r"^\s+mode:", l)])
        eff = fold(self.sec(GOVERNING, r"^Effective settings$"))
        self.assertIn("`mode` and `repairs` resolve from the top-level key only", eff)


class SessionStartModeTest(TextCase):
    def test_mode_question_and_parameter(self):
        # 2026-12-19.run_modes/T-3
        step1 = self.sec(GOVERNING, r"^Step 1 — Resolve the bundle")
        for line in ('- `interactive` — "You answer every interview and give every go"',
                     '- `guided` — "You answer the Phase 01 interview; Phase 02 follows without a stop, then you give every go"',
                     '- `supervised` — "The delegate decides; it stops on every open material decision and every hard stop"',
                     '- `autonomous` — "The delegate decides and proposes; it stops only on hard stops"'):
            self.assertIn(line, step1)
        flat = fold(step1)
        self.assertIn("`--mode <value>` in `$ARGUMENTS` answers this question at bundle creation", flat)
        # changed by 2026-12-19.factory_mode (R-1)
        self.assertIn("(an unknown value: say so in one line, then ask). `--mode factory` skips Steps 1 and 2", flat)
        step3 = fold(self.sec(GOVERNING, r"^Step 3 — Resume Session Protocol"))
        self.assertIn("a `--mode` that differs from the bundle's mode is reported in one line and ignored", step3)

    def test_start_command_passes_mode(self):
        # 2026-12-19.run_modes/T-4
        text = text_of(START)
        hint = [l for l in text.split("\n") if l.startswith("argument-hint:")]
        self.assertEqual(len(hint), 1)
        # changed by 2026-12-19.factory_mode (R-1)
        self.assertIn("--mode interactive|guided|supervised|autonomous|factory", hint[0])
        self.assertIn("--brief <issue-url|file>", hint[0])
        body = fold(text.split("---", 2)[2])
        self.assertIn("If `$ARGUMENTS` contains `--mode <value>`, pass it through", body)


class GuidedExitTest(TextCase):
    def test_guided_leaves_phase_01_by_gate_test(self):
        # 2026-12-19.run_modes/T-5
        mb = fold(self.sec(FEATURE_ANALYSIS, r"^Mode behaviour$"))
        self.assertIn("**`guided`** — you run Steps 1–4 with the Architect, as in `interactive`", mb)
        self.assertIn('"Is this where we stand? — yes / not yet"', mb)
        self.assertIn("`## Delegate gate check`", mb)
        self.assertIn("repair it up to `repairs.gate` times; if it still fails, stop and ask the Architect", mb)
        self.assertIn("transition to Phase 02 with no go signal", mb)
        gates = self.sec(GOVERNING, r"^Gate Enforcement$")
        self.assertIn("`guided`", self.row(gates, "FEATURE ANALYSIS → CODE ANALYSIS"))


class StopConditionOneTest(TextCase):
    def test_condition_one_follows_the_mode(self):
        # 2026-12-19.run_modes/T-6
        self.assertTrue(DELEGATED_EXECUTION.is_file(), "delegated-execution.md is missing")
        stops = fold(self.sec(DELEGATED_EXECUTION, r"^Stop conditions$"))
        self.assertIn("unless the mode is `autonomous`", stops)
        proceed = fold(self.sec(DELEGATED_EXECUTION, r"^Proceeding on a proposal$"))
        self.assertIn("The mode decides what condition 1 does. In `supervised` it is a stop.", proceed)
        record = self.sec(DELEGATED_EXECUTION, r"^Decisions record$")
        self.assertIn("`MATERIAL — unconfirmed` (taken under `autonomous`)", record)
        self.assertNotIn("`stops`", text_of(DELEGATED_EXECUTION))


class RepairsTest(TextCase):
    def test_repairs_block(self):
        # 2026-12-19.run_modes/T-7
        self.assertTrue(DELEGATED_EXECUTION.is_file(), "delegated-execution.md is missing")
        conf = self.sec(GOVERNING, r"^Configuration$")
        self.assertIn("`1` – `10` (`5`)", self.row(conf, "`repairs.gate`"))
        self.assertIn("`1` – `5` (`2`)", self.row(conf, "`repairs.tests`"))
        retro = self.row(conf, "`repairs.retrospective`")
        self.assertIn("`0` – `5` (`2`)", retro)
        self.assertIn("`factory` only", retro)
        failsafe = fold(self.sec(GOVERNING, r"^Effective settings$"))
        self.assertIn("A `repairs.gate` value that is not a whole number from `1` to `10` counts as `1`.", failsafe)
        self.assertIn("A `repairs.tests` value that is not a whole number from `1` to `5` counts as `1`.", failsafe)
        self.assertIn("A `repairs.retrospective` value that is not a whole number from `0` to `5` counts as `0`.",
                      failsafe)
        stops = fold(self.sec(DELEGATED_EXECUTION, r"^Stop conditions$"))
        self.assertIn("a planned test still fails after `repairs.tests` reverts and retries", stops)
        self.assertIn("The Phase 03 loop runs at most two iterations.", stops)
        gate = self.sec(DELEGATED_EXECUTION, r"^Gate test$")
        self.assertIn("`repairs.gate`", gate)
        self.assertNotIn("`fixes`", gate)


class UpgradeToSixTest(TextCase):
    def test_version_6_rewrites_the_project_file(self):
        # 2026-12-19.run_modes/T-8
        up = self.sec(CONFIG_UPGRADE, r"^Upgrading to version 6")
        self.assertIn("`mode: interactive`", self.row(up, "`mode: gated` (any `stops`)"))
        self.assertIn("`mode: supervised`",
                      self.row(up, "`mode: autonomous` with `stops: ask`, or with `stops` missing everywhere"))
        self.assertIn("`mode: autonomous`", self.row(up, "`mode: autonomous` with `stops: proceed`"))
        self.assertIn("`repairs.gate: n`", self.row(up, "`fixes: n` (or none)"))
        flat = fold(up)
        self.assertIn("Keep the old top-level `stops` as `v5-stops:`", flat)
        self.assertIn("say in one line which phase lost which value", flat)
        rule = fold(self.sec(CONFIG_UPGRADE, r"^Upgrading the project file$"))
        self.assertIn("**Never change anything already there** — except the version-6 upgrade below", rule)
        self.assertIn("\nversion: 6 ", project_template())
        step0 = fold(self.sec(GOVERNING, r"^Step 0 — Bring the project configuration up to date"))
        self.assertIn("If its `version` is the current one (`6`), do nothing.", step0)


class OlderFilesTest(TextCase):
    def test_unversioned_files_are_mapped_when_read(self):
        # 2026-12-19.run_modes/T-9
        older = fold(self.sec(GOVERNING, r"^Files written before version 6$"))
        self.assertIn("Map it when you read it, and never rewrite it", older)
        self.assertIn("the file's own `stops`, else the project file's `v5-stops`, else `ask`", older)
        self.assertIn("Say once per session, in one line, which file was mapped to what.", older)
        bundle = fenced(self.sec(CONFIGURATION, r"^Templates$"), r"^`<bundle>/speccen-config\.yaml`")
        self.assertIsNotNone(bundle)
        self.assertIn("\nversion: 6", "\n" + bundle)


def scanned_files():
    roots = [REPO / "skills", REPO / "commands", REPO / "agents", REPO / ".claude-plugin"]
    files = [REPO / "README.md", REPO / "ARCHITECTURE.md"]
    for root in roots:
        files += [p for p in root.rglob("*") if p.is_file() and p.suffix in (".md", ".json", ".yaml", ".yml")]
    return files


class VocabularyTest(TextCase):
    def test_no_gated_mode_value_left(self):
        # 2026-12-19.run_modes/T-10 — exhaustive scan of skills/, commands/, agents/, .claude-plugin/,
        # README.md and ARCHITECTURE.md for the mode value `gated`
        hits = []
        for p in scanned_files():
            for n, line in enumerate(text_of(p).split("\n"), 1):
                if "`gated`" in line or '"gated"' in line:
                    hits.append(f"{p.relative_to(REPO)}:{n}")
        allowed = [h for h in hits if h.startswith("skills/sdd/sdd-governing-workflow/references/config-upgrade.md:")]
        self.assertEqual(hits, allowed)
        self.assertIn("**`interactive` only.**", fold(self.sec(INTERVIEW, r"^Outside a bundle")))
        for path in (PLUGIN, MARKETPLACE):
            text = text_of(path)
            for word in ("interactive", "guided", "supervised", "autonomous"):
                self.assertIn(f'"{word}"', text, f"{word} keyword missing in {path.name}")
        self.assertIn("a gated workflow", text_of(SDD.parent / "audit" / "audit-maturity" / "SKILL.md"))
        self.assertIn("two-phase gated workflow", text_of(SDD.parent / "code" / "code-documentation" / "SKILL.md"))


class RenamedReferencesTest(unittest.TestCase):
    def test_delegated_references_and_guardrails(self):
        # 2026-12-19.run_modes/T-11
        self.assertTrue(DELEGATED_EXECUTION.is_file())
        self.assertFalse((REFS / "autonomous-execution.md").exists())
        for skill in PHASE_SKILLS:
            self.assertTrue((SDD / skill / "references" / "delegated.md").is_file(), skill)
            self.assertFalse((SDD / skill / "references" / "autonomous.md").exists(), skill)
        r = subprocess.run([sys.executable, "-I", str(GUARDRAILS)], capture_output=True, text=True,
                           encoding="utf-8", cwd=REPO)
        self.assertEqual((r.returncode, r.stdout.strip().splitlines()[-1:]), (0, ["ok"]), r.stdout)


class DecisionsFileTest(TextCase):
    def test_decisions_md(self):
        # 2026-12-19.run_modes/T-12 — the scan covers skills/
        self.assertTrue(DELEGATED_EXECUTION.is_file(), "delegated-execution.md is missing")
        layout = fenced(text_of(GOVERNING), r"^### Folder layout", lang="")
        self.assertIsNotNone(layout)
        self.assertIn("├── decisions.md", layout)
        record = self.sec(DELEGATED_EXECUTION, r"^Decisions record$")
        self.assertIn("type: Decisions", record)
        self.assertIn("A bundle created before version 6 keeps `delegated-decisions.md`; read it when"
                      " `decisions.md` is absent.", fold(text_of(GOVERNING)))
        self.assertIn("`decisions.md` (`delegated-decisions.md` in older bundles)", text_of(INTENT))
        stray = []
        for p in (REPO / "skills").rglob("*.md"):
            for n, line in enumerate(text_of(p).split("\n"), 1):
                if "delegated-decisions.md" in line and not re.search(r"older bundle|before version 6", line):
                    stray.append(f"{p.relative_to(REPO)}:{n}")
        self.assertEqual(stray, [])


class ReadmeCopyTest(TextCase):
    def test_readme_template_copy(self):
        # 2026-12-19.run_modes/T-13
        text = text_of(README)
        readme = fenced(text, r"^### The project defaults")
        self.assertEqual(readme, project_template())
        overrides = self.sec(README, r"^Bundle overrides and personal settings$")
        for block in re.findall(r"```yaml\n(.*?)\n```", overrides, re.S):
            self.assertFalse(re.search(r"^\s*stops:", block, re.M), block)
            self.assertFalse(re.search(r"^\s+mode:", block, re.M), block)
        self.assertNotIn("you own the specification and the accept", text)


if __name__ == "__main__":
    unittest.main()
