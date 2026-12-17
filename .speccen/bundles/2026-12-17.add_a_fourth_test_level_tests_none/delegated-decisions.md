---
type: DelegatedDecisions
description: Decisions taken under delegation in autonomous mode — review, adopt or override
---

# add a fourth test level tests none — Delegated Decisions

[Index](./index.md) · [State](./STATE.md) · [Log](./log.md)

---

<a id="dd-1"></a>
## DD-1 — Kind of request: feature

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-17 09:42 UTC |
| **Question** | Is the kind of this request feature? |
| **Interview question** | [`01/1`](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): feature. |
| **Basis** | Session-start arguments "Work kind: feature" ([log.md](./log.md), 10:38). |
| **Alternatives** | fix — the request removes a limit that blocks small work |
| **Materiality** | not material |
| **Reach** | local — sets no rule beyond this bundle |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-2"></a>
## DD-2 — Tests stay the default; no tests is opt-in

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-17 09:42 UTC |
| **Question** | Do tests stay the default, with no tests as an opt-in? The Architect wrote "this should be an option, but the default one offcourse", which can be read either way. |
| **Interview question** | [`01/2`](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): tests stay the default; the no-tests level is chosen only on purpose. |
| **Basis** | The pre-bundle analysis stated this reading ([files/brief-tests-none.md](./files/brief-tests-none.md) §2, "Reading of the request"); the Architect answered its questions without correcting it ([log.md](./log.md), 10:37) and said "yes, go ahead" (10:39). |
| **Alternatives** | no tests as the default |
| **Materiality** | not material — the Architect's answers already rest on this reading |
| **Reach** | local — the defaults of the `tests` key do not change, so no new rule binds later code |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-3"></a>
## DD-3 — Target: the plugin source in this repository

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-17 09:42 UTC |
| **Question** | Is the text to change the plugin source in this repository at `aa4140f` (26.1216.1)? |
| **Interview question** | [`01/7`](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): the plugin source in this repository, from `aa4140f`. |
| **Basis** | The analysis read this repository ([files/brief-tests-none.md](./files/brief-tests-none.md) §2); the Architect started the bundle here ([log.md](./log.md), 10:39). |
| **Alternatives** | the installed plugin cache |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-4"></a>
## DD-4 — The no-tests level is a fourth value `none` of `tests`

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-17 09:47 UTC |
| **Question** | Is the no-tests option a fourth value `none` of the `tests` key (top level and per phase), offered as a fourth option of the session-start Tests question, with the defaults unchanged? |
| **Interview question** | [`03/1`](./phase-03-compliance-review/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): `tests: none` at the top level and per phase; a fourth option `none` in the Tests question; defaults `standard` (new project) and `full` (absent, invalid) unchanged. |
| **Basis** | The bundle name the Architect chose: "add a fourth test level tests none" (log 10:38); the Architect's "this should be an option, but the default one offcourse" (log 10:30) with DD-2; the `tests` key's existing structure (configuration.md → Keys). |
| **Alternatives** | a separate key (`testing: off`) |
| **Materiality** | not material — the basis decides it |
| **Reach** | binding (B-1) — every config file and the register accept the value |
| **ADR** | [2026-12-17.tests_level_none](./adrs/2026-12-17.tests_level_none.md) |
| **Status** | DELEGATED |

<a id="dd-5"></a>
## DD-5 — Only the Architect sets `none`

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-17 09:47 UTC |
| **Question** | Is `none` set only by the Architect — the session-start answer or a config file — and never chosen or lowered to by the delegate? |
| **Interview question** | [`03/2`](./phase-03-compliance-review/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): Only the Architect sets `none`. The delegate never chooses it, never lowers a bundle to it; lowering to it after Phase 04 is a deviation, as for any lowering. |
| **Basis** | "changes the mode or the config files" stays with the Architect (autonomous-execution.md → What stays with the Architect, item 3); "Never lower the test level" (sdd-implementation/references/autonomous.md:23); "Lowering it after Phase 04 is a deviation" (configuration.md). |
| **Alternatives** | — |
| **Materiality** | not material — existing rules decide it |
| **Reach** | local — follows the existing rules on config ownership and lowering |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-6"></a>
## DD-6 — Regenerate the guardrail lock in full

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-17 09:47 UTC |
| **Question** | Is the guardrail lock regenerated in full with `--update`, which also accepts the four pre-existing ontology rewordings? |
| **Interview question** | [`03/3`](./phase-03-compliance-review/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): Regenerate in full. Each of the four failing sentences is a rewording that keeps its rule and widens it to codebases; the CORE one stays in SKILL.md (Phase 03 compliance, guardrail diff). |
| **Basis** | `check_guardrails.py` only offers a full `--update` (`scripts/check_guardrails.py:17-18`); `guardrails.yml` runs the check on every change to the governing skill, so the PR fails without it; the old/new sentence pairs in [phase.md#compliance](./phase-03-compliance-review/phase.md#compliance). |
| **Alternatives** | edit the lock by hand for this feature's sentences only, leaving CI failing |
| **Materiality** | MATERIAL — unconfirmed |
| **Reach** | local — accepts rewordings already merged; sets no new rule |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-7"></a>
## DD-7 — No CI job for `tests/sdd-implementation` in this bundle

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-17 09:47 UTC |
| **Question** | Is a CI job for `tests/sdd-implementation` left out of this bundle? |
| **Interview question** | [`03/4`](./phase-03-compliance-review/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): Left out. The tests run locally in Phase 05; the gap is named in the close-out as a recommendation. |
| **Basis** | Scope "4 only tests" (log 10:37) is about the level; DD-3 (target); `.github/` is owned by `@speccen/team-leads` (`.github/CODEOWNERS`). |
| **Alternatives** | add `.github/workflows/sdd-implementation.yml` |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-8"></a>
## DD-8 — `none` lifts the Proof obligation; it does not forbid planned tests

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-17 09:47 UTC |
| **Question** | At `none`, does the rule "every requirement has a Proof test" lapse, while any test the plan still holds is written and checked by its class rules? |
| **Interview question** | [`03/5`](./phase-03-compliance-review/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): Yes: at `none` the per-requirement Proof rule does not apply; planned rows stay allowed and are checked as usual, with no mutant check. |
| **Basis** | The analysis proposed it (files/brief-tests-none.md §2); the Architect's "no need to generate tests" (log 10:30) and "4 only tests" (log 10:37) do not decide between lifting and forbidding. Taken as the more reversible answer: forbidding can be added later, lifting cannot be narrowed without breaking a plan. |
| **Alternatives** | `none` forbids planned tests |
| **Materiality** | MATERIAL — unconfirmed |
| **Reach** | binding (B-1) — sets what every Test Plan at `none` may hold |
| **ADR** | [2026-12-17.none_lifts_not_forbids](./adrs/2026-12-17.none_lifts_not_forbids.md) |
| **Status** | DELEGATED |

<a id="dd-9"></a>
## DD-9 — The reason is a `none` row and the Test Plan's first line

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-17 09:47 UTC |
| **Question** | At `none`, is the reason recorded as a `none` row "none, because <reason>" covering the change, with the first line stating `level none`? |
| **Interview question** | [`03/6`](./phase-03-compliance-review/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): Yes. The Test Plan keeps its table; at `none` it holds at least one `none` row whose What must be true is "none, because <reason>"; the first line reads `Test Plan — kind <kind>, profile none, level none.` The register's existing checks (table present, `none, because` prefix) enforce it. |
| **Basis** | "None, because …" is a valid, approved outcome … it must be recorded with its reason, never silently omitted" (sdd-specification/SKILL.md:329-330); the register's `no reason` check (test_register.py:316-317) and its empty-table check (:293-294). |
| **Alternatives** | an empty table with the reason only in the first line |
| **Materiality** | not material — the convention decides it |
| **Reach** | local — follows the existing `none` row convention |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-10"></a>
## DD-10 — Template version 5 and the value comment line

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-17 09:47 UTC |
| **Question** | Does the template go to `version: 5`, with the upgrade inserting the `none` comment line into the top-level `tests` block and editing no existing line? |
| **Interview question** | [`03/7`](./phase-03-compliance-review/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): Yes; and the upgrade rule says that a new value, like a new key, raises the version and inserts its comment line. |
| **Basis** | config-upgrade.md:15-31 (insert, never change a comment); "When the template gains a key, its `version` goes up by one" (config-upgrade.md, last paragraph); lesson `2026-11-05.readme_restates_config_template` (README copy changes too). |
| **Alternatives** | no version bump — existing files never show `none` |
| **Materiality** | MATERIAL — unconfirmed |
| **Reach** | binding (B-6) — extends the upgrade convention to values |
| **ADR** | [2026-12-17.config_version_5_value_lines](./adrs/2026-12-17.config_version_5_value_lines.md) |
| **Status** | DELEGATED |

<a id="dd-11"></a>
## DD-11 — "Not for refactoring" is enforced in the text and by the register

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-17 09:47 UTC |
| **Question** | Is the kind restriction enforced in the skills' text and by `test_register.py` (a divergence when the level is `none` and the Test Plan's first line says `kind refactoring`), and is `none` not offered at session start when the Work kind answer is `refactoring`? |
| **Interview question** | [`03/8`](./phase-03-compliance-review/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): Yes to all three. Phase 04 treats a refactoring at `none` as a stop (only the Architect changes the level or the kind). |
| **Basis** | ADR placeholder 2026-12-17.none_not_for_refactoring (Architect 01/4); the first line `Test Plan — kind <kind>, …` (sdd-specification/SKILL.md:270-274) is the one place the kind is written next to the plan. |
| **Alternatives** | text only |
| **Materiality** | not material |
| **Reach** | local — implements the rule of 01/4 |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-12"></a>
## DD-12 — How the existing suite is run and recorded

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-17 09:47 UTC |
| **Question** | At `none`, does Phase 05 run the project's existing suite (the command from the Phase 02 test conventions) after the last plan phase, record it under a new `## Existing suite` section of its phase.md, and record "no suite" with the Phase 02 evidence when the project has none? |
| **Interview question** | [`03/9`](./phase-03-compliance-review/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): Yes. The section holds the command, the commit, the result and the evidence. The register does not check it; the Phase 05 Quality Criteria and the autonomous gate do. The step applies at `none` only. |
| **Basis** | ADR placeholder 2026-12-17.existing_suite_runs_at_none (Architect 01/3); scope "4 only tests" — other levels do not change (log 10:37). |
| **Alternatives** | a `suite` check in the runs table, read by the register |
| **Materiality** | not material |
| **Reach** | local — implements 01/3 |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-13"></a>
## DD-13 — What evidence the autonomous accept needs at `none`

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-17 09:47 UTC |
| **Question** | At `none`, does the autonomous accept require, per acceptance scenario, a passing planned test or a cited check that its THEN holds (a command and its output, or a `file:line`), plus a clean build and the existing-suite result? |
| **Interview question** | [`03/10`](./phase-03-compliance-review/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): Yes. The gate rows cite them; the verifier's claims cover them like any code claim. |
| **Basis** | ADR placeholder 2026-12-17.autonomous_accept_on_evidence_at_none (Architect 01/5); the gate-test claim rules (autonomous-execution.md → Gate test). |
| **Alternatives** | the build and suite alone |
| **Materiality** | not material |
| **Reach** | local — implements 01/5 |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-14"></a>
## DD-14 — Phase 07 and the code-review Testing domain at `none`

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-17 09:47 UTC |
| **Question** | At `none`, is a requirement without a Proof test no longer a finding in Phase 07 and in `testing.missing-proof`, while Phase 07 checks the recorded reason against the delivered change? |
| **Interview question** | [`03/11`](./phase-03-compliance-review/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): Yes. Phase 07 reports a change larger than its reason claims as a finding; a planned row is still audited by its class. |
| **Basis** | ADR placeholders 2026-12-17.none_lifts_not_forbids and 2026-12-17.tests_level_none; DD-9 (the reason); the Testing domain's rule that required behaviour comes from a source (testing/DOMAIN.md:15-19). |
| **Alternatives** | no change to Phase 07 and code review |
| **Materiality** | not material |
| **Reach** | local — follows from 03/5 and 03/6 |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-15"></a>
## DD-15 — Skill-text requirements are proven by section-scoped text checks

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-17 09:55 UTC |
| **Question** | Are the skill-text requirements proven by `unittest` text checks in a new `tests/sdd-implementation/test_skill_text.py`, class `proof-1`, each reading only the section its row names? |
| **Interview question** | [`04/1`](./phase-04-specification/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): Yes. |
| **Basis** | The `code_review_rigor` precedent (`tests/code-review/test_skill_text.py`); lessons `2026-11-11.text_checks_read_their_place`, `2026-11-16.run_error_checks_on_planned_text`. |
| **Alternatives** | whole-file string checks; no tests for text |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-16"></a>
## DD-16 — The close-out skill stays unchanged

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-17 09:55 UTC |
| **Question** | Does the close-out skill stay unchanged, because it already graduates whatever register exists? |
| **Interview question** | [`04/2`](./phase-04-specification/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): Yes. |
| **Basis** | `sdd-close-out/SKILL.md:302-312` copies every row of the register; scope "4 only tests" (log 10:37). |
| **Alternatives** | add a sentence about the `none` row |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-17"></a>
## DD-17 — This repository's project config stays at version 4

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-17 09:55 UTC |
| **Question** | Is this repository's own `.speccen/speccen-config.yaml` left at `version: 4`, for the next session start to upgrade? |
| **Interview question** | [`04/3`](./phase-04-specification/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): Yes. |
| **Basis** | Governing skill → Configuration → Reading and ownership: the project file changes only by the Architect or the Step 0 upgrade. |
| **Alternatives** | edit it to version 5 in Phase 05 |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-18"></a>
## DD-18 — Deviation 1 — the text checks were written in one commit

|     | Info |
| --- | --- |
| **Phase** | IMPLEMENTATION PHASE |
| **When** | 2026-12-17 09:58 UTC |
| **Question** | Is it acceptable that the nine text checks were written together before any text changed, and T-14 before the register changed? |
| **Interview question** | — (Phase 05 deviation) |
| **Decision** | Decided under delegation (autonomous): APPROVED — order only; each test was seen red before its behaviour (T-14 needs no red-first run). |
| **Basis** | The Test Plan's When column (first; T-14 after) and the Phase 05 rule "Every Proof and Regression test is seen red before the behaviour exists" (governing skill → Tests), which still holds. |
| **Alternatives** | write the text checks per plan phase |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-19"></a>
## DD-19 — Deviation 2 — the `version` key row says `5`

|     | Info |
| --- | --- |
| **Phase** | IMPLEMENTATION PHASE |
| **When** | 2026-12-17 09:58 UTC |
| **Question** | Is the `version` key row of `configuration.md` changed from `4` to `5`, a site the plan did not list? |
| **Interview question** | — (Phase 05 deviation) |
| **Decision** | Decided under delegation (autonomous): APPROVED — it keeps R-8 consistent. |
| **Basis** | R-8 (template `version: 5`); ADR placeholder `2026-12-17.config_version_5_value_lines`. |
| **Alternatives** | leave `4` (a contradiction) |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | DELEGATED |
