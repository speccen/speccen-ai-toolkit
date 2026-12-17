---
type: Reference
phase: "08 — Reference"
status: COMPLETE
description: Reduced Markdown projection of reference.html — test level none, the config value and version-5 upgrade, the register changes, one run, decisions with status, deviations, tests and known limits
---

# A fourth test level, tests none — Reference

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md) · [Intent specification](../phase-04-specification/specification.html)

---

> This is the reduced view. [reference.html](./reference.html) is the full, authoritative reference; it holds the six diagrams (the C4 descent L1 – L4 and two argument diagrams). Here each diagram is named, not drawn.

A bundle can now choose the test level `none`. At that level the bundle plans no required test. The Test Plan records the reason. The project's existing test suite still runs. Tests stay the default: nothing resolves to `none` unless the Architect sets it. A refactoring cannot use it.
- **40** — tests in tests/sdd-implementation pass (26 before, 14 new: T-1 – T-14)
- **14** — planned tests: 13 `proof-1`, 1 `logic`; register shows 0 divergences
- **4 → 0** — problems reported by `check_guardrails.py` (it failed on main before this change)
- **0** — mutant checks run: the bundle test level is `light`
- **6** — binding ADRs, all `PENDING` placeholders
- **19** — delegated decisions, all `DELEGATED`; 3 are `MATERIAL — unconfirmed`

Test level of this bundle: light. T-1, T-5 – T-7 failed first on assertions (`0743046`). T-2 – T-4 and T-8 – T-13 failed first on assertions (`7897bc8`). All passed after the change (`f2aebca`, `870d430`, `6be812a`, `b7f7e6a`). The base of the change is `aa4140f`. Every fact on this page was read in the code at `ecae44f` (branch `feat/tests-none-level`). The 40 tests and the guardrail check ran at that commit. The mode of the bundle is autonomous: the delegate took every decision shown here, and the Architect has not yet reviewed them.

Read from the top. Each section goes one level deeper. Stop at any level: the picture at that level is complete.

## 1 · Context — Where the change lives

L1 speccen is a set of Markdown skills and one standard-library Python script. The skills guide an AI session through phases. The script, `test_register.py`, checks the Test Plan against the test code. Before this change, the key `tests` had three values: `light`, `standard` and `full`. At all three, every requirement needed a Proof test. A small change could not use speccen without writing tests.

This change adds a fourth value, `none`. The Architect sets it. At `none` the Test Plan records why no test is needed, Phase 05 runs the project's existing suite, and the autonomous accept relies on cited evidence.

[Diagram 1 — see reference.html. C4 level 1: the Architect and the delegate use the speccen skill set; the skill set runs the project's existing test suite and reads the git repository; the new paths are highlighted.]

**L1.** Accent: new or changed. Grey: unchanged. Dashed boxes are outside the skill set. The existing suite is new on this path: before the change, no Phase 05 step ran it.

## 2 · Containers — The parts the change touched

L2 The change edits 14 product files, adds 1 test file, and extends 1 test file. It adds no new product file. The Phase 02 analysis found the rule "every requirement has a Proof test" in seven text sites and two script checks. The change lifts the rule at level `none` in the text and in the register. Three kinds of part carry the rule: skill text, one script, and two checks. Only the script, the text tests and the guardrail check run without a reader.

[Diagram 2 — see reference.html. C4 level 2: rules text, phases, script and checks, and docs; every part the change touched is highlighted, the unchanged parts are grey.]

**L2.** Fourteen product files changed. The unchanged parts are Phases 01 – 03 and 06, the CI workflows and the project's own config file.

## 3 · Components — Inside test_register.py

L3 The script reads three sources: the Test Plan, the test runs and the test code. It resolves the effective test level from four config files. It then lists divergences. Five places in the script changed. No function was added and no function was removed. The two commands `retire` and `verify` did not change: both already skip a plan row of class `none`.

[Diagram 3 — see reference.html. C4 level 3: components of test_register.py; Bundle.__init__, LEVELS, mutant_required and plan_divergences changed; the call path from main is accented.]

**L3.** Accent: changed code, and the call path that carries the level. `effective_level` has no changed line: it accepts `none` because it reads `LEVELS`. The module docstring (:17-21) also changed.
### Service contract and component API

This feature has **no service contract**. It is a set of Markdown skills and one command-line script. The script is not registered in a DI container and has no controller or external consumer. No business-facing interface exists, and this page does not invent one.

The script has a **component API**: a command line and four functions that the tests and the commands call. All of them live in `skills/sdd/sdd-implementation/scripts/test_register.py`. Exit code 0 means no divergence, 1 means a divergence, 2 means a usage or input error (:33).

| Command or function | Purpose | Behaviour at level `none` |
|---|---|---|
| `plan <bundle>` | Check the Test Plan alone (Phase 04). Writes nothing. | No `no proof` divergence. Reports `[plan \| none for refactoring]` when the first line says `kind refactoring`. |
| `sync <bundle> [--write] [--final]` | Check plan, markers and runs (Phase 05). `--write` regenerates `test-register.md`. `--final` also asks for every run the accept needs. | Checks each planned row by its class. Asks no mutant. Writes the line `Test level: none (…)` in the register. |
| `retire <bundle>` | List the Safety-net tests and their markers (used by `sdd-remove-bundle`). | Unchanged. Skips class `none`. |
| `verify <bundle>` | After removal: no Safety-net marker is left, and every other planned test still has its marker. | Unchanged. Skips class `none`. |
| `effective_level(bundle_dir, repo)` | Return the effective `tests` value and the file that set it. Order: `phases.implementation.tests`, then `tests`; bundle local, bundle, project local, project. Locks apply. A present but invalid value is `full`. Nothing set is `full`. | Returns `none` when a file sets it. Never returns `none` by default. |
| `Bundle.mutant_required(row)` | Whether the level asks a killed mutant of one plan row. | Returns `False` for every row (:284). |
| `plan_divergences(b)` | Return the plan-level divergences as text lines. | Replaces the per-requirement proof loop with the refactoring check (:330-337). |

## 4 · One run — One bundle at level none

L4 The diagram follows one autonomous bundle from the session start to the Phase 07 audit. The Architect chooses `none` at the Tests question. The Delegate then writes a test-free Test Plan, builds the change, runs the existing suite, runs the register and cites its evidence at the accept.

[Diagram 4 — see reference.html. C4 level 4: sequence of one bundle at level none from the session start through Phase 04, Phase 05 Step 4.5, sync --final, the autonomous accept and the Phase 07 audit.]

**L4.** Solid: calls. Dashed: returns. Accent: the parts this change added or changed (steps 1 – 3, 6, 7, 9 and 10). Steps 4 and 8 run the existing code with a new outcome at `none`. The Delegate never performs step 1 on its own: the Architect gives the answer. A refactoring at step 3 is a stop.

Step 4 and step 7 are real runs. The commands `plan` and `sync --final` return `ok` and exit 0 for a plan with one `none` row, kind `feature`, level `none`. Section 6 shows the other outcomes for the same plan.

## 5 · Configuration and upgrade — The config format and the version-5 upgrade

The key `tests` takes four values at the top level: `none`, `light`, `standard`, `full`. The per-phase key `phases.<phase>.tests` takes the same four, and also `inherit` (`configuration.md:22-23`). The defaults did not change: `standard` for a new project file, `full` when the key is absent, and `full` when the value is present but invalid. No default resolves to `none`.

The template version rose from 4 to 5. The Step 0 check at session start reads `version` from the project file. If the version is not 5, it runs the upgrade (`SKILL.md:276`).

| Level | Red-first and green | Mutant check | Source |
|---|---|---|---|
| `none` | only the rows the plan holds (none required) | none | `configuration.md:50` |
| `light` | every Proof and Regression test | none | unchanged |
| `standard` | every Proof and Regression test | Proof tests of a fast type | unchanged |
| `full` | every Proof and Regression test | every Proof test | unchanged |

```
- version: 4                   # the template version — speccen adds new keys at session start
+ version: 5                   # the template version — speccen adds new keys at session start
  ...
  # How deep Phase 05 tests (every first test is seen red at every level):
+ #   none      no new tests are required; the Test Plan says why; the existing suite still runs
  #   light     red-first and green for every Proof and Regression test; no mutant checks
  ...
  #   fixes       inherit · 1 – 10 — autonomous only: see the top-level fixes
+ #   tests       inherit · none · light · standard · full — see the top-level tests
```

**The template change.** Three lines change: the version, the `none` comment line and the per-phase legend line. The lines are in `configuration.md` (:82, :98, :109) and in the README copy (:291, :307, :318). The README copy must equal the template byte for byte (T-11). The upgrade of an existing file inserts only the `none` comment line and the version.
### The upgrade of an existing project file

An upgrade to version 5 inserts one comment line into the top-level `tests` block, directly above `# light`. It sets `version: 5`. It adds no key. It changes no value and no other line. The per-phase legend in an upgraded file keeps its old text (`config-upgrade.md:84-88`). An upgrade never sets `none`.

The upgrade rule also gained a general sentence: when an existing key gains a value, its `version` goes up by one, and the comment line for the value is inserted (`config-upgrade.md:95`). This repository's own project file is still at version 4. The next session start upgrades it (DD-17).

## 6 · The rule that moves — One plan, three outcomes

The whole change turns on one comparison. A Test Plan has one `none` row and no test for requirements R-1 and R-2. The register treats this plan in three ways. Only two fields differ between the runs: the level and the kind. The plan text stays the same.

[Diagram 5 — see reference.html. Argument diagram: the same test-free Test Plan gives exit 1 with two no-proof divergences at level light, exit 0 at level none for a feature, and exit 1 with one none-for-refactoring divergence at level none for a refactoring.]

**Argument.** The three outputs come from real runs of `sync --final` on a throwaway repository. In run A the plan fails at `light`, `standard` and `full`: T-14 asserts this for all three. In run B the same plan passes. Run C keeps a refactoring out. The check reads the kind from the first line of the Test Plan, and the first line is free text (see section 10).

7 · What changed, and why
## The decisions, the alternatives and the status

The bundle ran in `autonomous` mode. The Architect answered four questions before the bundle started (01/3 – 01/6, quoted below). The delegate took every other decision. **Every ADR below is a `PENDING` placeholder, and every delegated decision is `DELEGATED`.** The Architect has not reviewed any of them. Three decisions are marked `MATERIAL — unconfirmed`: the delegate took them under `stops: proceed`, and they await the review round.

**The Architect's answers (verbatim, 2026-12-17).** "1 yes, 2 agreed, 3 rely on the evidence, 4 only tests". They answer four questions: does the existing suite still run at `none` (yes), which kinds may use it (feature, fix, idea; not refactoring), what the autonomous accept relies on (evidence, not a forced stop), and whether `none` lightens more than tests (no). The three ADRs for answers 1 – 3 stay `PENDING` until the Architect decides them in the review round.
### The six binding ADRs

| ADR (all PENDING) | Proposed decision | Rejected alternative, and why | Verdict |
|---|---|---|---|
| `tests_level_none` DD-4 | `none` is a fourth value of `tests`, at the top level and per phase. Defaults unchanged. | A separate key such as `testing: off`. The key `tests` already has per-phase values, locks and a fail-safe. A new key would need all of them again. | design choice either shape would work |
| `none_lifts_not_forbids` DD-8 · MATERIAL — unconfirmed | At `none` the Proof rule lapses. A plan may still hold tests. They are checked by class, without a mutant. | Forbid planned tests. The Architect's words do not decide between the two. The delegate took the more reversible one: a ban can be added later; a lifted rule cannot be narrowed without breaking a plan. | design choice open to the Architect |
| `existing_suite_runs_at_none` Architect 01/3 | Phase 05 runs the existing suite when the project has one. It must pass. | Do not run it. The Architect answered "yes". No Phase 05 step ran the suite before, so this adds a step. | required by the Architect |
| `none_not_for_refactoring` Architect 01/4 | `none` is allowed for feature, fix and idea. A refactoring cannot use it. | Allow every kind. A refactoring needs its Safety-net tests; they are its point. | required by the Architect |
| `autonomous_accept_on_evidence_at_none` Architect 01/5 | The accept needs, per scenario, a passing planned test or a cited check. It also needs a clean build and the suite result. | A forced stop at every accept. The analysis leaned to it. The Architect chose evidence. | required by the Architect |
| `config_version_5_value_lines` DD-10 · MATERIAL — unconfirmed | The template goes to `version: 5`. An upgrade inserts the comment line of a new value and edits no other line. | No version bump. Then an existing project file never shows the value `none`. | design choice extends the upgrade rule from keys to values |

### The other delegated decisions

Each one has the status `DELEGATED`: unreviewed, not settled. Its basis is in `delegated-decisions.md`.

| Decision | Taken | Rejected alternative | Verdict |
|---|---|---|---|
| DD-1 Kind of request | feature | fix | scope |
| DD-2 Default | Tests stay the default. `none` is chosen on purpose. | No tests as the default | scope reads the Architect's words |
| DD-3 Target | The plugin source in this repository, from `aa4140f` | The installed plugin cache | scope |
| DD-5 Who sets `none` | Only the Architect. The delegate never sets or lowers to it. | — (existing rules decide) | required by Invariant 12 |
| DD-6 Guardrail lock MATERIAL — unconfirmed | Regenerate in full with `--update`. It also accepts 4 older ontology rewordings. | Edit the lock by hand for this feature only. CI would keep failing. | required for correctness the script offers only a full update |
| DD-7 CI job | No CI job for `tests/sdd-implementation` in this bundle | Add `.github/workflows/sdd-implementation.yml` | placement choice `.github/` belongs to the team leads |
| DD-9 Where the reason lives | A `none` row "none, because <reason>" and `level none` in the first line | An empty table, with the reason only in the first line | required for correctness an empty table is a register divergence |
| DD-11 "Not for refactoring" | Enforced in the text, in the register and at the session-start question | Text only | design choice the register part is partial (section 10) |
| DD-12 The existing suite | A new `## Existing suite` section. The register does not check it. | A `suite` check in the runs table, read by the register | design choice prose-enforced |
| DD-13 Accept evidence | Gate rows cite the evidence. The verifier checks the claims. | The build and the suite alone | required follows 01/5 |
| DD-14 Phase 07 and code review | No missing-test finding at `none`. A change larger than its reason is a finding. | No change to Phase 07 and code review | design choice |
| DD-15 Text requirements | Section-scoped text checks prove them | Whole-file string checks; no tests for text | design choice |
| DD-16 Close-out skill | Unchanged | Add a sentence about the `none` row | placement choice |
| DD-17 This repository's config | Stays at version 4; the next session start upgrades it | Edit it to version 5 in Phase 05 | placement choice |
| DD-18, DD-19 Deviations | Both approved (section 8) | DD-18: write text checks per plan phase. DD-19: leave `4`. | DD-19 required for correctness |

## 8 · Deviations — Two deviations and one record repair

| Item | What differed | Effect | Decision |
|---|---|---|---|
| Deviation 1 | The nine text checks (T-2 – T-4, T-8 – T-13) were written together in one commit (`7897bc8`), not one plan phase at a time. T-14 was written with T-1 and T-5 – T-7 (`0743046`). | Order only. Each text check was seen red before its text existed. T-14 needs no red-first run (`logic`, `after`). | DELEGATED DD-18, approved |
| Deviation 2 | The `version` key row of `configuration.md` said "the current version is `4`". The plan did not list it. It now says `5` (:15). | None on scenarios or scope. It makes R-8 hold in one more place. | DELEGATED DD-19, approved |
| Record repair `37ddb19` (close-out) | The class `NoneLevelTests` inherited `LevelTests`. unittest ran the 15 inherited cases twice. "Ran 55" in Phase 05 was 40 distinct tests (26 + 5 + 9). The class now reuses the fixture helpers without inheriting (`test_test_register.py:171-176`). | No assertion changed. 40 tests pass. The register still shows no divergence. It is a change to test code after the accept, recorded in Phase 06 for the review. | Not a deviation: a record correction, open for the Architect's review |

## 9 · Testing — Fourteen planned tests, forty tests in the suite

The Test Plan holds 14 tests: 13 `proof-1` and 1 `logic`. Five are unit tests of the register (`NoneLevelTests`). Nine read the skill text, one section at a time, and one of those nine also runs the guardrail check. The folder `tests/sdd-implementation` held 26 tests before and holds 40 now. Command: `python3 -I -m unittest discover -s tests/sdd-implementation`. The bundle level is `light`, so no test needed a mutant check.

| ID | Class · type | Traces to | What it proves | Location |
|---|---|---|---|---|
| T-1 | proof-1 · unit | R-1 | `tests: none` is read as `none`; `nonsense` stays `full` | `test_test_register.py:188` |
| T-2 | proof-1 · text | R-1 | Key rows in `configuration.md` and the governing key table list `none`; the fail-safe sentence stays | `test_skill_text.py:100` |
| T-3 | proof-1 · text | R-2 | The Tests question offers four options and leaves out `none` for a refactoring | `test_skill_text.py:119` |
| T-4 | proof-1 · text | R-3 | Phase 04 states the Test Plan at `none`, the stop for a refactoring, and the autonomous traceability check | `test_skill_text.py:132` |
| T-5 | proof-1 · unit | R-4 | A test-free plan at `none`, kind feature: exit 0, no `no proof` | `test_test_register.py:199` |
| T-6 | proof-1 · unit | R-4 | A refactoring at `none`: exit 1 with `[plan \| none for refactoring]`; not at `light` | `test_test_register.py:206` |
| T-7 | proof-1 · unit | R-4 | A planned test at `none` is still checked (`not seen red first`) and never asks a mutant | `test_test_register.py:216` |
| T-8 | proof-1 · text | R-5 | Step 4.5 follows Step 4.4 and states the suite run, the record and "no suite"; the mutant table and Quality Criteria agree | `test_skill_text.py:150` |
| T-9 | proof-1 · text | R-6 | The autonomous Step 7 accept at `none` rests on evidence | `test_skill_text.py:170` |
| T-10 | proof-1 · text | R-7 | Only the Architect sets `none`: three sites say so | `test_skill_text.py:180` |
| T-11 | proof-1 · text | R-8 | Template at version 5 with the `none` line; the README copy equals it; the upgrade text | `test_skill_text.py:193` |
| T-12 | proof-1 · text | R-9 | Phase 07 and `testing.missing-proof` at `none` | `test_skill_text.py:215` |
| T-13 | proof-1 · integration | R-10 | `check_guardrails.py` exits 0 and prints `ok` | `test_skill_text.py:228` |
| T-14 | logic · unit | R-4 | The same test-free plan still gives `no proof` at `light`, `standard` and `full` | `test_test_register.py:231` |

The text tests (T-2 – T-4, T-8 – T-12) prove that a sentence stands in a named section. They do not prove that a delegate follows the sentence. Section 10 shows which rules a script checks. The test-register file of the bundle lists the locations of the close-out run; the line numbers above are the current ones, after `37ddb19`.

## 10 · Known limits — What a script checks, and what a reader must check

Four of the ten rules that apply at `none` have a script check, and two of those four are partial. The other rules stand in text. A text test proves the sentence exists. The delegate and the verifier must follow it.

[Diagram 6 — see reference.html. Argument diagram: ten rules that apply at level none, and for each whether a script, a text test or only prose enforces it.]

**Legend.** Large filled dot: enforced here. Ring: enforced in part. Small grey dot: not enforced here. In rows 2 and 3 the script check is partial (see the limits below). In row 10 the guardrail check runs in CI on every change to the governing skill.

- **The register does not require a `none` row.** At `none`, a plan that holds only a `proof-1` row passes the register. Only an empty table fails (`[plan | no Test Plan table]`). A `none` row without "none, because" fails (`[T-1 | no reason]`). Both were run on a throwaway repository. The register also does not read `level none` from the first line.
- **The kind check needs the words `kind refactoring` in the first line.** The kind is free text. When the first line has no `kind`, `b.kind` is `None` and the refactoring check does not run (:209-210, :331). A run of `plan` on such a plan at `none` returned `ok`.
- **A check per scenario at `none` is prose-enforced.** The register does not read the check that a plan names for a scenario, and it does not read the evidence cited at the accept. The delegate gate and the verifier cover them.
- **The existing suite step is prose-enforced.** The register does not read `## Existing suite` (DD-12). The Phase 05 Quality Criteria and the autonomous gate cover it.
- **No CI job runs `tests/sdd-implementation`.** The 40 tests ran locally in Phase 05 and at `ecae44f`. Only `guardrails.yml` runs the guardrail check. The workflow files belong to the team leads (DD-7).
- **This repository's own config is still at version 4.** The next session start upgrades it (DD-17). The upgrade inserts the `none` line only.
- **The Architect has not reviewed the decisions.** The six ADRs are `PENDING`. DD-6, DD-8 and DD-10 are `MATERIAL — unconfirmed`. The graduation proposal G-1 – G-8 in Phase 06 awaits the review round.
- **The guardrail update accepted older changes.** The full `--update` locked 4 ontology rewordings from before this feature, and 6 older sentences that had never been locked (Phase 05).

## 11 · References — Source map and basis

| Source | What it holds |
|---|---|
| `skills/sdd/sdd-implementation/scripts/test_register.py` | `LEVELS` :52, `Bundle.kind` :209, `mutant_required` :280, `plan_divergences` :295 |
| `skills/sdd/sdd-governing-workflow/SKILL.md` | Step 0 :276, the Tests question :303-312, the key table :527, **Test level** :811-819, Invariants 10 (:943) and 12 (:956) |
| `skills/sdd/sdd-governing-workflow/references/configuration.md` | Keys :15-23, level table :50, Architect-only sentence :57, template :82-109 |
| `references/config-upgrade.md`, `references/autonomous-execution.md` | The version-5 upgrade :84-88 and the new-value rule :95; "What stays with the Architect" item 5 :40 |
| `skills/sdd/sdd-specification/SKILL.md` and `references/autonomous.md` | The **Level `none`** paragraph :291, class rule :323, Quality Criteria :621; the autonomous traceability check :19 |
| `skills/sdd/sdd-implementation/SKILL.md` and `references/autonomous.md` | Mutant table :264, Step 4.5 :323, Step 7 :411; the accept at `none` :30 |
| `skills/sdd/sdd-retrospective/SKILL.md`, `skills/code/code-review/references/domains/testing/CLASSES.md` | The reason audit :126; `testing.missing-proof` :7 |
| `README.md`, `ARCHITECTURE.md` | Template copy :291-318, accept sentence :254, test-level sentences :797; `tests` values :216 |
| `scripts/guardrails.lock`, `scripts/check_guardrails.py` | 247 locked sentences; the check prints `ok` |
| `tests/sdd-implementation/test_test_register.py`, `test_skill_text.py` | T-1 – T-14 |
| [specification.html](../phase-04-specification/specification.html) | The intent: requirements R-1 – R-10 and their scenarios |
| Bundle `2026-12-17.add_a_fourth_test_level_tests_none` | Phases 01 – 06, six ADRs, 19 delegated decisions, the test register, the brief in `files/brief-tests-none.md` |
| Durable store `.speccen/` | The feature node, graduated specification and register (Phase 06). It holds no standing decision on the test level (Phase 03, K-11). |
