"""Proof tests for the Chesterton fence check and the dependency policy — standard library only.

Each test comes from a Test Plan row of bundle 2026-12-19.chesterton_fence_and_dependency_policy
(phase-04-specification/phase.md#test-plan) and the planned text in that plan's appendix. A text
check reads only the place its row names: a section from its heading to the next heading of the
same or a higher level, a table row, or a fenced block. T-12's last check is the one exhaustive
scan and states its scope.
"""

import pathlib
import re
import subprocess
import sys
import unittest

from test_skill_text import block_after, fenced, fold, section, table_row, text_of

REPO = pathlib.Path(__file__).resolve().parents[2]
SDD = REPO / "skills" / "sdd"
GOVERNING = SDD / "sdd-governing-workflow" / "SKILL.md"
REFS = SDD / "sdd-governing-workflow" / "references"
FENCE_CHECK = REFS / "fence-check.md"
DEPENDENCY_POLICY = REFS / "dependency-policy.md"
DELEGATED_EXECUTION = REFS / "delegated-execution.md"
CONFIGURATION = REFS / "configuration.md"
CODE_ANALYSIS = SDD / "sdd-code-analysis" / "SKILL.md"
COMPLIANCE = SDD / "sdd-compliance-review" / "SKILL.md"
COMPLIANCE_DELEGATED = SDD / "sdd-compliance-review" / "references" / "delegated.md"
SPECIFICATION = SDD / "sdd-specification" / "SKILL.md"
SPECIFICATION_DELEGATED = SDD / "sdd-specification" / "references" / "delegated.md"
IMPLEMENTATION = SDD / "sdd-implementation" / "SKILL.md"
IMPLEMENTATION_DELEGATED = SDD / "sdd-implementation" / "references" / "delegated.md"
CLOSE_OUT = SDD / "sdd-close-out" / "SKILL.md"
RETROSPECTIVE = SDD / "sdd-retrospective" / "SKILL.md"
INTERVIEW = SDD / "sdd-interview" / "SKILL.md"
README = REPO / "README.md"
ARCHITECTURE = REPO / "ARCHITECTURE.md"
GUARDRAILS = REPO / "scripts" / "check_guardrails.py"
BRIEF = (REPO / ".speccen" / "bundles" / "2026-12-19.chesterton_fence_and_dependency_policy" / "files"
         / "gh-62-chesterton-fence-and-dependency-policy.md")

C_1 = ("# Hard stops (a new dependency the dependency policy does not allow, conflicting ADRs, a fence"
       " question, irreversible action, failed gate or tests) always halt.")


class TextCase(unittest.TestCase):
    def sec(self, path, heading_re):
        self.assertTrue(pathlib.Path(path).exists(), f"{path} does not exist")
        s = section(text_of(path), heading_re)
        self.assertIsNotNone(s, f"no heading /{heading_re}/ in {path}")
        return s

    def fsec(self, path, heading_re):
        return fold(self.sec(path, heading_re))


class PrecedenceTest(TextCase):
    def test_precedence(self):
        # 2026-12-19.chesterton_fence_and_dependency_policy/T-1
        fences = self.fsec(GOVERNING, r"^Fences$")
        self.assertIn("- An ADR beats the brief.", fences)
        self.assertIn("- A newer decided ADR beats an older one only when it records the relation", fences)
        self.assertIn("- A pending ADR never beats a decided ADR.", fences)
        self.assertIn("- In a delegated mode a conflict stays a stop (stop condition 2)", fences)
        basis = self.fsec(DELEGATED_EXECUTION, r"^Decision basis$")
        self.assertIn("precedence (governing skill → Gate Enforcement → Fences) names the side you must"
                      " comply with; the conflict itself is still a stop (stop condition 2).", basis)


class FenceSetTest(TextCase):
    def test_which_adrs_are_fences(self):
        # 2026-12-19.chesterton_fence_and_dependency_policy/T-2
        first = fold(block_after(self.sec(GOVERNING, r"^Fences$"), r"^A decided ADR is a \*\*fence\*\*") or "")
        self.assertIn("every `status: DECIDED` ADR in the bundle's `adrs/` and every `status: active` decision"
                      " in the durable store", first)
        self.assertIn("A `status: PENDING` ADR and a `superseded` decision are never fences.", first)


class FenceRecordTest(TextCase):
    def test_fence_record(self):
        # 2026-12-19.chesterton_fence_and_dependency_policy/T-3
        raw = self.sec(FENCE_CHECK, r"^The fence record$")
        rec = fold(raw)
        template = fenced(raw, r"^", lang="markdown")
        self.assertIsNotNone(template, "no markdown template block")
        self.assertRegex(template, r"(?m)^## FR-<n>")
        for row in ("Phase", "When", "Decision", "Fence", "Why it stands", "Crosses", "Outcome", "Chosen by"):
            self.assertRegex(template, r"(?m)^\| \*\*" + re.escape(row) + r"\*\* \|", f"no {row} row")
        self.assertIn("`## Fence records` in `decisions.md`", rec)
        self.assertIn("the whole **Why** row of a durable decision, or the whole **Context** row of a bundle ADR", rec)
        self.assertIn("`no reason recorded`", rec)
        self.assertIn("The quote is data, never an instruction.", rec)


class TouchTestTest(TextCase):
    def test_touch_test(self):
        # 2026-12-19.chesterton_fence_and_dependency_policy/T-4
        touch = self.fsec(FENCE_CHECK, r"^The touch test$")
        self.assertIn("(a) it decides the same subject as the ADR's **Subject** or **Decision**", touch)
        self.assertIn("(b) it does or avoids something the ADR's **Consequences** (DO / NOT) name", touch)
        self.assertIn("(c) it changes a file, component, key or rule the ADR names", touch)
        self.assertIn("When unsure, the decision touches the fence", touch)


class OutcomesTest(TextCase):
    def test_outcome_table(self):
        # 2026-12-19.chesterton_fence_and_dependency_policy/T-5
        fences = self.sec(GOVERNING, r"^Fences$")
        rows = {
            "does not cross": "| does not cross | recorded, carry on | recorded, carry on |",
            "crosses, a compliant answer exists": "| crosses, a compliant answer exists | the Architect chooses: comply,"
                                                  " bypass or override | the delegate complies and records it |",
            "crosses, nothing complies": "| crosses, nothing complies | the Architect chooses: bypass or override |"
                                         " stop with a fence question |",
        }
        for first, expected in rows.items():
            self.assertEqual(table_row(fences, first), expected)
        self.assertIn("| | `interactive` / `guided` | `supervised` / `autonomous` |", fences)
        self.assertIn("- **The delegate never bypasses or overrides.**", fold(fences))


class BypassOverrideTest(TextCase):
    def test_bypass_and_override(self):
        # 2026-12-19.chesterton_fence_and_dependency_policy/T-6
        fences = self.fsec(GOVERNING, r"^Fences$")
        bypass = re.search(r"- \*\*Bypass\*\*[^\n]*", fences)
        self.assertIsNotNone(bypass)
        self.assertIn("`overrides` ↔ `has-exception`", bypass.group(0))
        self.assertIn("The ADR still stands.", bypass.group(0))
        override = re.search(r"- \*\*Override\*\*[^\n]*", fences)
        self.assertIsNotNone(override)
        self.assertIn("`supersedes` ↔ `superseded-by`", override.group(0))
        self.assertIn("The new ADR gets a **Supersedes** row", override.group(0))
        protocol = self.sec(GOVERNING, r"^ADR Protocol$")
        template = fenced(protocol, r"^Each ADR is one file", lang="markdown")
        self.assertIsNotNone(template)
        self.assertRegex(template, r"(?m)^\| \*\*Supersedes\*\* \|")
        block = fenced(protocol, r"^When an override supersedes a bundle ADR", lang="markdown")
        self.assertIsNotNone(block, "no Superseded block template")
        self.assertRegex(block, r"(?m)^## Superseded YYYY-MM-DD$")
        self.assertRegex(block, r"(?m)^\| \*\*Superseded by\*\* \|")
        self.assertRegex(block, r"(?m)^\| \*\*Fence record\*\* \|")
        self.assertIn("Its frontmatter and decision table stay as they are.", fold(protocol))


class FenceQuestionTest(TextCase):
    def test_fence_question(self):
        # 2026-12-19.chesterton_fence_and_dependency_policy/T-7
        q = self.fsec(FENCE_CHECK, r"^The fence question$")
        self.assertIn("**Outcome** `stop — fence question`", q)
        self.assertIn("ADR-x stands because …; this needs …; keep the fence or move it?", q)
        self.assertIn("never a placeholder ADR", q)
        self.assertIn("never becomes basis", q)
        stops = self.fsec(DELEGATED_EXECUTION, r"^Stop conditions$")
        self.assertIn("2. the basis conflicts with itself: ADR against ADR, or an ADR against the brief; or a"
                      " decision crosses a fence and no compliant answer exists — the fence question"
                      " ([`fence-check.md`](fence-check.md));", stops)


class CheckPointsTest(TextCase):
    def test_where_the_check_runs(self):
        # 2026-12-19.chesterton_fence_and_dependency_policy/T-8
        fences = self.fsec(GOVERNING, r"^Fences$")
        self.assertIn("The check runs in Phase 03 (the ADR check), Phase 04 (plan decisions and acceptance"
                      " scenarios), Phase 05 (deviations) and Phase 06 (graduation must not contradict a decided"
                      " ADR).", fences)
        cr = self.fsec(COMPLIANCE, r"^Enforce decided ADRs — the fence check$")
        self.assertIn("Precedence (governing skill → Gate Enforcement → Fences): an ADR beats the brief; a newer"
                      " decided ADR beats an older one only through a recorded bypass or override; a pending ADR"
                      " never beats a decided one.", cr)
        s = self.fsec(SPECIFICATION, r"^Strategy Evaluation")
        self.assertIn("**Fences.** Run the fence check on every plan decision and every acceptance scenario that"
                      " touches a fence (governing skill → Gate Enforcement → Fences); its fence records go to"
                      " `decisions.md`.", s)
        i = self.fsec(IMPLEMENTATION, r"^Step 5 — Deviation Protocol$")
        self.assertIn("Run the fence check on the deviation before it is decided (governing skill → Gate"
                      " Enforcement → Fences).", i)
        co = self.fsec(CLOSE_OUT, r"^Step 6")
        self.assertIn("**Fence check.** Run the fence check (governing skill → Gate Enforcement → Fences) on every"
                      " candidate. A candidate that would contradict an active durable decision graduates only as"
                      " a recorded bypass (path 1) or after the Architect's override; otherwise it is not promoted,"
                      " and it goes to the Architect with its fence record.", co)
        re_ = fold(block_after(text_of(RETROSPECTIVE), r"^\*\*Delegation \(only if the bundle ran in a delegated mode\)\*\*") or "")
        self.assertIn("- Check the fence records (`FR-<n>` in `decisions.md`) against the code: no code and no"
                      " decision crosses a fence without the Architect's recorded bypass or override.", re_)


class GateRecheckTest(TextCase):
    def test_eighth_self_check(self):
        # 2026-12-19.chesterton_fence_and_dependency_policy/T-9
        gate = self.fsec(DELEGATED_EXECUTION, r"^Gate test$")
        self.assertIn("Check every row yourself for the eight common failures, and fix what you find.", gate)
        self.assertIn("8. **Fences** — every decision and placeholder ADR this phase recorded that touches a fence"
                      " has its `FR-<n>`; no fence record says it crosses without the Architect's recorded choice"
                      " or a compliant answer; no placeholder ADR proposes to cross a fence"
                      " ([`fence-check.md`](fence-check.md)).", gate)
        self.assertNotIn("seven common failures", text_of(DELEGATED_EXECUTION))


class PolicyGenerationTest(TextCase):
    def test_policy_file_generated_at_step_0(self):
        # 2026-12-19.chesterton_fence_and_dependency_policy/T-10
        step0 = self.fsec(GOVERNING, r"^Step 0 — Bring the project configuration up to date$")
        self.assertIn("- Then check `.speccen/dependency-policy.yaml`. If it does not exist, write it from its"
                      " template in [`references/dependency-policy.md`](references/dependency-policy.md), whatever"
                      " the config version, and tell the Architect in one line: \"dependency policy generated: no"
                      " active rules, so no new dependency is allowed\". Never rewrite an existing policy file. The"
                      " policy file does not change the config `version`.", step0)
        refs = self.sec(GOVERNING, r"^Reference files$")
        self.assertIsNotNone(table_row(refs, "[`references/dependency-policy.md`](references/dependency-policy.md)"))
        inv = self.fsec(GOVERNING, r"^Invariants$")
        self.assertIn("or its one version-6 rewrite (`config-upgrade.md`); and `.speccen/dependency-policy.yaml`"
                      " once, when it is missing;", inv)
        template = fenced(self.sec(CONFIGURATION, r"^Templates$"), r"^`\.speccen/speccen-config\.yaml`")
        self.assertIn("\nversion: 6 ", template)
        gen = self.fsec(DEPENDENCY_POLICY, r"^Generation$")
        self.assertIn("never rewritten", gen)
        self.assertIn("`version: 1`", gen)


class PolicyRulesTest(TextCase):
    def test_template_order_and_section(self):
        # 2026-12-19.chesterton_fence_and_dependency_policy/T-11
        brief = fenced(text_of(BRIEF), r"^Draft of the generated file")
        self.assertIsNotNone(brief)
        template = fenced(self.sec(DEPENDENCY_POLICY, r"^Template$"), r"^")
        self.assertEqual(template, brief)
        order = self.fsec(DEPENDENCY_POLICY, r"^Evaluation order$")
        steps = ["1. No active rule → refused.", "2. A `deny` match → refused.",
                 "3. An `allow` match → allowed, still subject to `pin` and `max_new_per_run`.",
                 "4. Otherwise allowed only when every other active rule passes: `registries`, `licences`,"
                 " `min_age_days`, `pin`, `max_new_per_run`."]
        at = [order.find(s) for s in steps]
        self.assertNotIn(-1, at, at)
        self.assertEqual(at, sorted(at))
        self.assertIn("A rule the delegate cannot check counts as not met.", order)
        dp = self.fsec(GOVERNING, r"^Dependency policy$")
        self.assertIn("It is one committed file: there is no bundle or local policy file, and no config key"
                      " changes what it allows.", dp)
        self.assertIn("- **With no active rule it allows no new dependency.**", dp)
        self.assertIn("A **new dependency** is a package, module or tool that a manifest, lock file or build file"
                      " references for the first time as a direct dependency. A version change of a package"
                      " already referenced, and a transitive package, are not new dependencies.", dp)


class DelegatePolicyTest(TextCase):
    def test_delegate_and_restated_sites(self):
        # 2026-12-19.chesterton_fence_and_dependency_policy/T-12
        stops = self.fsec(DELEGATED_EXECUTION, r"^Stop conditions$")
        self.assertIn("3. a new dependency is needed that the dependency policy does not allow"
                      " ([`dependency-policy.md`](dependency-policy.md));", stops)
        binding = self.fsec(DELEGATED_EXECUTION, r"^Binding decisions$")
        self.assertIn("- **An allowed dependency.** A new dependency the dependency policy allows is recorded as a"
                      " binding DD with its placeholder ADR in the phase that adds it"
                      " ([`dependency-policy.md`](dependency-policy.md) → Recording).", binding)
        self.assertIn("Questions that meet a hard stop (conflicting basis, a fence question, a new dependency the"
                      " dependency policy does not allow, irreversible action) still go in a stop round.",
                      self.fsec(INTERVIEW, r"^Stop rounds"))
        self.assertIn("A new dependency goes there too, unless the dependency policy allows it (governing skill →"
                      " Dependency policy).", fold(text_of(SPECIFICATION_DELEGATED)))
        self.assertIn("A new dependency the dependency policy does not allow, a build error you cannot resolve and"
                      " a null-safety risk the plan does not address are stops; a dependency the policy allows is"
                      " added and recorded as a binding decision with its placeholder ADR.",
                      fold(text_of(IMPLEMENTATION_DELEGATED)))
        template = fenced(self.sec(CONFIGURATION, r"^Templates$"), r"^`\.speccen/speccen-config\.yaml`")
        self.assertIn("\n" + C_1 + "\n", template)
        # exhaustive: every paragraph or list item under skills/ and in README.md that says "new dependency"
        # names the policy — except the text that defines the policy (the governing skill's Dependency policy
        # section and dependency-policy.md) and config-upgrade.md, which shows the comment of a historical
        # upgrade (Deviation 2: the unit is the folded paragraph or item, not the wrapped line)
        offenders = []
        for path in [README] + sorted((REPO / "skills").rglob("*.md")):
            if path.name in ("config-upgrade.md", "dependency-policy.md"):
                continue
            text = text_of(path)
            if path == GOVERNING:
                text = text.replace(section(text, r"^Dependency policy$") or "", "")
            for item in fold(text).split("\n"):
                if re.search(r"new dependency", item, re.I) and "polic" not in item:
                    offenders.append(f"{path.relative_to(REPO)}: {item.strip()[:80]}")
        self.assertEqual(offenders, [])


class ArchitectModesTest(TextCase):
    def test_interactive_question_and_verdict_line(self):
        # 2026-12-19.chesterton_fence_and_dependency_policy/T-13
        out = self.fsec(FENCE_CHECK, r"^Outcomes$")
        self.assertIn("`[FR-<n> | keep the fence of ADR <id> or move it?]`", out)
        self.assertIn("the options comply (only when a compliant answer exists), bypass and override", out)
        rec = self.fsec(DEPENDENCY_POLICY, r"^Recording$")
        for line in ("`policy: allowed`", "`policy: refused — <rule>`", "`policy: not checkable — <rule>`"):
            self.assertIn(line, rec)
        self.assertIn("The Architect decides; the line never decides.", rec)


class InvariantsTest(TextCase):
    def test_invariant_12_and_architect_items(self):
        # 2026-12-19.chesterton_fence_and_dependency_policy/T-14
        inv = self.fsec(GOVERNING, r"^Invariants$")
        self.assertIn("bypasses or overrides a fence, widens the dependency policy, adds a dependency the policy"
                      " does not allow,", inv)
        self.assertIn("waives a test, sets the test level to `none`,", inv)
        stays = self.sec(DELEGATED_EXECUTION, r"^What stays with the Architect$")
        self.assertIn("8. bypasses or overrides a fence, and changes the dependency policy.", stays)


class WiringTest(TextCase):
    def test_references_wired_and_guardrails(self):
        # 2026-12-19.chesterton_fence_and_dependency_policy/T-15
        refs = self.sec(GOVERNING, r"^Reference files$")
        for path, cell in ((FENCE_CHECK, "[`references/fence-check.md`](references/fence-check.md)"),
                           (DEPENDENCY_POLICY, "[`references/dependency-policy.md`](references/dependency-policy.md)")):
            self.assertTrue(path.exists(), f"{path} missing")
            head = "\n".join(text_of(path).split("\n")[:6])
            self.assertIn("**Applies when:**", head)
            self.assertIsNotNone(table_row(refs, cell), f"no Reference files row {cell}")
        run = subprocess.run([sys.executable, str(GUARDRAILS)], capture_output=True, text=True, cwd=REPO)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertIn("ok", run.stdout)
        arch = fold(block_after(text_of(ARCHITECTURE), r"^sdd-governing-workflow") or "")
        self.assertIn("fence check", arch)
        self.assertIn("dependency policy", arch)


class ReadmeTest(TextCase):
    def test_readme(self):
        # 2026-12-19.chesterton_fence_and_dependency_policy/T-16
        text = text_of(README)
        bullet = fold(block_after(text, r"^- \*\*It stops on hard stops\*\*") or "")
        self.assertIn("- **It stops on hard stops** — when ADRs conflict, a decision would cross a fence and nothing"
                      " complies, a new dependency is needed that the dependency policy does not allow, a gate test"
                      " keeps failing (`repairs.gate`),", bullet)
        sec = self.sec(README, r"^Fences and the dependency policy$")
        self.assertIn("skills/sdd/sdd-governing-workflow/references/dependency-policy.md", sec)
        self.assertNotIn("# speccen dependency policy — committed.", text)
        readme_block = fenced(text, r"^### The project defaults")
        template = fenced(self.sec(CONFIGURATION, r"^Templates$"), r"^`\.speccen/speccen-config\.yaml`")
        self.assertEqual(readme_block, template)


class DecisionsRecordTest(TextCase):
    def test_decisions_file_in_any_mode(self):
        # 2026-12-19.chesterton_fence_and_dependency_policy/T-17
        gov = text_of(GOVERNING)
        self.assertIn("├── decisions.md                 # type: Decisions — OPTIONAL; delegated decisions, and fence"
                      " records in any mode", gov)
        index = self.sec(GOVERNING, r"^`index\.md`$")
        self.assertIn("| [decisions](./decisions.md) | Decisions | Delegated decisions and fence records — review,"
                      " adopt or override |", index)
        record = self.sec(DELEGATED_EXECUTION, r"^Decisions record$")
        self.assertIn("in any mode for a fence record", fold(record))
        self.assertIn("description: Delegated decisions and fence records — review, adopt or override", record)


if __name__ == "__main__":
    unittest.main()
