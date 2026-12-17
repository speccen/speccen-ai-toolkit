---
type: Summary
phase: "04 — Specification"
status: COMPLETE
phase_file: ./phase.md
description: Five implementation phases, ten requirements, fourteen planned tests at level light; plan and Test Plan approved under delegation
---

# Phase 04 Summary — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** Implementation Plan in five phases with the planned text in an appendix; Test
Plan of 14 rows (13 `proof-1`, 1 `logic`); specification assembled; two intent seeds; interview
round 04/1 – 04/3.

**Outcome:** one approach, fixed by the Phase 03 decisions — `none` as a fourth value of `tests`;
the register first, then the skills, docs and lock → [full detail](./phase.md#implementation-plan)

**Specification (the complete, assembled spec — intent + requirements/scenarios):**
- [specification.html](./specification.html) — full, authoritative (reduced view: [specification.md](./specification.md))

**Stakeholder seeds (intent — expansion seeds, not for verbatim external sharing):**
- Executive → [doc-executive.md](./doc-executive.md)
- Business → [doc-business.md](./doc-business.md)

**ADRs raised in this phase:** none → [table](./phase.md#adrs-raised)

**Open items carried forward:** the review round (six placeholders, DD-6, DD-8, DD-10); a CI job
recommendation → [detail](./phase.md#open-items)

**Delegated decisions:** 3 in this phase — [DD-15 – DD-17](../delegated-decisions.md#dd-15), all `not material`, `local`.

**Extensions applied:** none

<a id="delegate-gate-check"></a>
## Delegate gate check

Self-check: done — 0 corrections; verifier slips K-1 and K-11 corrected in the plan

**Traceability check**

| Source | Scenario(s) | Test Plan rows |
|---|---|---|
| log 10:30 "this should be an option, but the default one offcourse" | R-1 both scenarios; R-2 "four options" | T-1, T-2, T-3 |
| log 10:30 "no need to generate tests" | R-3 "the plan's form"; R-4 "a test-free plan passes" | T-4, T-5 |
| log 10:37 "1 yes" (01/3) — ADR `existing_suite_runs_at_none` | R-5 "the suite is recorded" | T-8 |
| log 10:37 "2 agreed" (01/4) — ADR `none_not_for_refactoring` | R-2 "no `none` for a refactoring"; R-3 "a refactoring is refused"; R-4 "a refactoring fails" | T-3, T-4, T-6 |
| log 10:37 "3 rely on the evidence" (01/5) — ADR `autonomous_accept_on_evidence_at_none` | R-6 | T-9 |
| log 10:37 "4 only tests" (01/6) | scope: no requirement outside tests | — (scope rule; no scenario needed) |
| ADR `tests_level_none` | R-1, R-2 | T-1, T-2, T-3 |
| ADR `none_lifts_not_forbids` | R-4 "a planned test is still checked" | T-7 |
| ADR `config_version_5_value_lines` | R-8 both scenarios | T-11 |
| DD-5 (only the Architect sets `none`) | R-7 | T-10 |
| DD-14 (Phase 07, code review) | R-9 | T-12 |
| DD-6 (guardrail lock) | R-10 | T-13 |
| other levels unchanged (DD-4: defaults unchanged) | R-4 "the other levels keep the rule" | T-14 (logic) |

Every requirement R-1 – R-10 has a `proof-1` row; no `proof-2`/`proof-3` row; no `safety-net` row;
every implementation phase's **Why** cites a source; no requirement lacks a source.

| # | Item | Result | Evidence | Verified |
|---|---|---|---|---|
| 1 | Extensions table complete | pass | [phase.md#extensions](./phase.md#extensions) | n/a — bundle-internal |
| 2 | Proposed changes summary lists all files with change type | pass | → Proposed Changes Summary, 16 files | confirmed (run 1) |
| 3 | Target-state flow as ASCII, linked to Phase 02 | pass | → Target-State Execution Flow | n/a — bundle-internal |
| 4 | Strategy evaluation if several approaches | n/a | one approach, fixed by Phase 03 | n/a — bundle-internal |
| 5 | Phases numbered and sequenced | pass | Phases 1–5 | n/a — bundle-internal |
| 6 | Checklist items specific and traceable | pass | each item names a file and the exact text, or an appendix text | confirmed (run 1) |
| 7 | Each phase ends with Build and Validate | pass | 1.3, 2.6, 3.8, 4.4, 5.1 | n/a — bundle-internal |
| 8 | Each phase states a Why with a source | pass | Phases 1–5 | n/a — bundle-internal |
| 9 | Risk table populated | pass | → Risk Mitigation, 5 rows | n/a — bundle-internal |
| 10 | Test Plan table, behaviours, Not covered, coverage intent | pass | [phase.md#test-plan](./phase.md#test-plan), [#not-covered](./phase.md#not-covered) | n/a — bundle-internal |
| 11 | Classes: every R has `proof-*`; witnesses; retire; `proof-3` only on request | pass | traceability above | n/a — bundle-internal |
| 12 | Seams for the `first` tests | n/a | the tests call the CLI and read files; no seam is needed (no code under test is absent: the text and the script exist and fail on assertions) | n/a — bundle-internal |
| 13 | `test_register.py plan` exits 0 | pass | run at 10:51: `ok`, exit 0 | n/a — bundle-internal |
| 14 | Intent seeds written, `expandable: true`, STE | pass | [doc-executive.md](./doc-executive.md), [doc-business.md](./doc-business.md) | n/a — bundle-internal |
| 15 | Executive seed keeps TCO out | pass | → Scope Note | n/a — bundle-internal |
| 16 | Deviations protocol stated | pass | [phase.md](./phase.md) → Deviations Protocol | n/a — bundle-internal |
| 17 | `specification.html` assembled, `specification.md` projection | pass | both files; the HTML is generated from the Markdown projection | n/a — bundle-internal |
| 18 | Requirements & acceptance scenarios incl. error/edge | pass | R-1 invalid value; R-3, R-4 refactoring; R-4 other levels | n/a — bundle-internal |
| 19 | Diagrams verified to render | pass | the SVG parses as XML; a headless Chrome screenshot shows the five boxes and lines | n/a — bundle-internal |
| 20 | Binding decisions of this phase have ADRs | n/a | none binding (04/1 – 04/3 local) | n/a — bundle-internal |
| 21 | Summary links plan, spec, seeds | pass | this file | n/a — bundle-internal |
| 22 | `index.md` lists every file | pass | [index.md](../index.md) → Phase 04 | n/a — bundle-internal |
| 23 | `autonomous`: gate check written | pass | this section | n/a — bundle-internal |
| noticed-1 | K-1's second occurrence does not exist | corrected: plan step 1.2 now changes the module docstring only | [phase.md#implementation-plan](./phase.md#implementation-plan) 1.2 | — |

Claims

- K-1 (rows 2, 6) · `test_register.py` has `LEVELS` (:50), `effective_level`, `mutant_required`, `plan_divergences`, `render`, and the phrase "light, standard or full" in the module docstring (:17) → slip (the phrase is in the module docstring only), plan step 1.2 corrected
- K-2 (rows 2, 6) · `SKILL.md`: "If its `version` is the current one (`4`), do nothing."; "every requirement has a Proof test"; "waives a test," → confirmed
- K-3 (rows 2, 6) · `configuration.md`: bundle template line `tests: standard              # chosen at session start — light · standard · full`; legend `#   tests       inherit · light · standard · full — see the top-level tests` → confirmed
- K-4 (rows 2, 6) · `autonomous-execution.md` item 5 "waives a planned test (Invariant 10);" → confirmed
- K-5 (rows 2, 6) · `sdd-specification/SKILL.md`: "Every requirement `R-<n>` of the specification has at least one `proof-*` row." and "every requirement `R-<n>` has a `proof-*` row" → confirmed
- K-6 (rows 2, 6) · `sdd-specification/references/autonomous.md`: "A requirement with no `proof-*` row fails;" → confirmed
- K-7 (rows 2, 6) · `sdd-implementation/SKILL.md`: heading `#### 4.4 — The test runs and the register`; the mutant table header `| Level | Mutant check required for |`; Step 7 "**and the Phase 04 Test Plan's tests are written** … (or explicitly waived)" → confirmed
- K-8 (rows 2, 6) · `sdd-implementation/references/autonomous.md`: "has a passing planned test" followed by "(cite the test);" → confirmed
- K-9 (rows 2, 6) · `sdd-retrospective/SKILL.md`: a Test adequacy bullet ending "Profile) without a stated reason." → confirmed
- K-10 (rows 2, 6) · `testing/CLASSES.md:7` the `testing.missing-proof` row → confirmed
- K-11 (rows 2, 6) · `README.md`: "Phase 05 accepts only if every scenario has a passing test" and "(`tests`: `light`, `standard` or `full`," → slip (`:253-254`), plan step 4.2 corrected
- K-12 (rows 2, 6) · `ARCHITECTURE.md`: "(`tests`: `light`, `standard`, `full`)" → confirmed
- K-13 (row 6) · `tests/sdd-implementation/test_test_register.py` has `class LevelTests` with `def make(` → confirmed
