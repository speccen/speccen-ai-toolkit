---
type: Summary
phase: "04 — Specification"
status: COMPLETE
phase_file: ./phase.md
description: Six-phase plan, 12 requirements with 22 scenarios, 20 tests at level full; two binding placeholders raised
---

# Phase 04 Summary — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** the Implementation Plan in six phases, the Test Plan with 20 tests, the specification with 12 requirements, and two stakeholder seeds.

**Outcome:** two parsers write CEL from C# and SQL, one checker accepts or refuses every text, and a rule without a certain text says why → [full detail](./phase.md#implementation-plan)

**Specification (the complete, assembled spec — intent + requirements/scenarios):**
- [specification.html](./specification.html) — full, authoritative (reduced view: [specification.md](./specification.md))

**Stakeholder seeds (intent — expansion seeds, not for verbatim external sharing):**
- Executive → [doc-executive.md](./doc-executive.md)
- Business → [doc-business.md](./doc-business.md)

**ADRs raised in this phase:** 2 binding placeholders, pending → [table](./phase.md#adrs-raised)

**Open items carried forward:** the text is as complete as the facts of the scanners → [detail](./phase.md#open-items)

## Delegate gate check

Self-check: done — 0 corrections.

| # | Item | Result | Evidence | Verified |
|---|---|---|---|---|
| 1 | Extensions | pass | no `.speccen/extensions/specification/` | n/a — self-check |
| 2 | Changes summary with the kind of each change | pass | [phase.md](./phase.md#implementation-plan) | n/a — bundle-internal |
| 3 | Target flow as a diagram, linked to Phase 02 | pass | [phase.md](./phase.md#implementation-plan) | n/a — bundle-internal |
| 4 | Strategy evaluation | pass | three strategies, one selected | n/a — bundle-internal |
| 5 | Phases numbered, in order, each with a Why and a source, each ends with Build and Validate | pass | Phases 1 to 6 | n/a — bundle-internal |
| 6 | Checklist items are specific; the code they change is as described | pass | plan anchors M-1 to M-8 | confirmed (run 1) |
| 7 | Risk table | pass | five risks | n/a — bundle-internal |
| 8 | Test Plan, behaviours, Not covered, coverage intent | pass | [test plan](./phase.md#test-plan) | n/a — bundle-internal |
| 9 | Classes, witness, Proof for each requirement | pass | R-1 to R-12 have a proof-1 row; T-13 (proof-2) has the witness T-10; no proof-3, no safety-net | n/a — bundle-internal |
| 10 | Seams | pass | plan 1.1, two `[seam]` items | n/a — bundle-internal |
| 11 | `test_register.py plan` | pass | `ok`, exit 0 | n/a — self-check |
| 12 | Seeds in STE, no cost | pass | two `doc-*.md` | n/a — bundle-internal |
| 13 | Deviations protocol | pass | stated | n/a — bundle-internal |
| 14 | Specification with requirements and scenarios; the diagram renders | pass | picture of `specification.html` in a browser looked at | n/a — self-check |
| 15 | Binding decisions have their placeholder | pass | DD-13, DD-14 | n/a — bundle-internal |
| 16 | Fence records | pass | FR-13 to FR-16; none crossed | n/a — bundle-internal |
| 17 | Reach of each decision | pass | DD-13 to DD-16 | n/a — bundle-internal |
| 18 | Summary and index | pass | this file | n/a — bundle-internal |
| noticed-1 | the last `else` of a longer chain names only the first condition | covered by plan 4.1 (`earlier`) | DD-13 | — |
| noticed-2 | an empty case label has white space in its span | covered by plan 4.1: the text is stripped | DD-13 | — |

**Claims**

- M-1 (row 6) · the three new files do not exist · `ls` · none → confirmed (run 1)
- M-2 (row 6) · 2 families with 7 and 5 kinds · read `rule_model.py` · yes → confirmed (run 1)
- M-3 (row 6) · `_guards` does not mark an `else if` · read `scan_domain.py` · no mark → confirmed (run 1)
- M-4 (row 6) · `_tries` drops the catch filter · read `scan_behaviour.py` · not recorded → confirmed (run 1)
- M-5 (row 6) · a gate in an `else if` names only its own condition · read `behaviour_model.py` · yes → confirmed (run 1)
- M-6 (row 6) · each case label is a branch · read `_chains` · yes → confirmed (run 1)
- M-7 (row 6) · `render` and `pages` take `targets` · grep · four matches → confirmed (run 1)
- M-8 (row 6) · `strip_state` drops a key before the snapshot test · grep · yes → confirmed (run 1)

### Traceability

| Source | Requirement | Scenarios | Tests |
|---|---|---|---|
| brief 1: five kinds, ids, STE templates; ADR five_new_rule_kinds | R-1, R-2 | ids; one sentence for each fact | T-1, T-2 |
| brief 3: grammar and checker; ADRs own_cel_checker, grammar_details_of_the_rule_dsl, statements_for_state_kinds | R-3 | CEL verdicts; statements | T-3, T-4 |
| brief 2: conversion; ADR conversion_never_guesses | R-4, R-5 | known and unknown forms; request checks | T-5, T-6, T-7, T-8, T-9 |
| ADR missing_values_in_the_dsl | R-4, R-5 | request checks; missing values | T-7, T-8 |
| brief 2: `dsl` or a reason; ADRs dsl_or_dsl_gap, rule_dsl_modules | R-6, R-10 | state kinds; integration kinds; any condition; older model | T-10, T-11, T-13, T-18 |
| ADR facts_that_keep_a_text_exact | R-6 | no wrong text | T-12 |
| brief 1 and 2 | R-7 | each form | T-14 |
| brief 4: rule card, pages | R-8, R-9 | both views; narrow screen; pages | T-15, T-16, T-17 |
| brief 5: example pages | R-11 | the samples | T-19 |
| brief 6: documentation | R-12 | one source | T-20 |

Every requirement and every ADR has a scenario, and every scenario has a test.

<a id="retrospective-repair-1"></a>
## Retrospective repair 1

**Work completed:** decisions DD-18 to DD-25, fence records FR-20 to FR-22, six new scenarios, T-21 to T-25 → [plan](./phase.md#retrospective-repair-1)

| # | Item | Result | Evidence | Verified |
|---|---|---|---|---|
| 1 | One decision for each finding that started the repair | pass | DD-18 (F-1.1) to DD-24 (F-1.7) | n/a — bundle-internal |
| 2 | Nothing removed or weakened | pass | the changes of `specification.md` and of the Test Plan only add lines | n/a — self-check |
| 3 | Each new scenario has a test | pass | "path to a statement" T-21; "any method body" T-23; "a second catch" and "checks in a block" T-22; "two definitions" and "words without parentheses" T-24 | n/a — bundle-internal |
| 4 | Fences | pass | FR-20 to FR-22; none crossed | n/a — bundle-internal |
| 5 | No new dependency | pass | the plan has none | n/a — bundle-internal |
| 6 | Markdown and HTML hold the same scenarios | pass | both written from one list | n/a — self-check |

<a id="retrospective-repair-2"></a>
## Retrospective repair 2

**Work completed:** decisions DD-27 to DD-32, fence records FR-23 to FR-25, three new scenarios, T-26 to T-30 → [plan](./phase.md#retrospective-repair-2)

| # | Item | Result | Evidence | Verified |
|---|---|---|---|---|
| 1 | One decision for each finding that started the repair | pass | DD-27 (F-2.1) to DD-31 (F-2.5) | n/a — bundle-internal |
| 2 | Nothing removed or weakened | pass | the changes of `specification.md` and of the Test Plan only add lines | n/a — self-check |
| 3 | Each new scenario has a test | pass | "a value from a call" T-26; "an event after a state change" T-29; "code that the text cannot show" T-27 and T-30 | n/a — bundle-internal |
| 4 | Fences | pass | FR-23 to FR-25; none crossed | n/a — bundle-internal |
| 5 | No new dependency | pass | the plan has none | n/a — bundle-internal |
| 6 | Markdown and HTML hold the same scenarios | pass | both written from one list | n/a — self-check |

<a id="retrospective-repair-3"></a>
## Retrospective repair 3

**Work completed:** decisions DD-34 to DD-39, fence records FR-28 to FR-31, three new scenarios, T-33 to T-37 → [plan](./phase.md#retrospective-repair-3)

| # | Item | Result | Evidence | Verified |
|---|---|---|---|---|
| 1 | The repair is above the budget, with the Architect's go | pass | [log](../log.md) | n/a — bundle-internal |
| 2 | One decision for each finding from F-3.1 to F-3.9; F-3.10 is the new tests | pass | DD-34 to DD-39 | n/a — bundle-internal |
| 3 | Nothing removed or weakened | pass | the changes of `specification.md` and of the Test Plan only add lines | n/a — self-check |
| 4 | Each new scenario has a test | pass | "a condition inside an expression" T-33, T-34; "white space in a text" T-35; "a long comment" T-37 | n/a — bundle-internal |
| 5 | Fences | pass | FR-28 to FR-31; none crossed | n/a — bundle-internal |
| 6 | No new dependency | pass | the plan has none | n/a — bundle-internal |
| 7 | Markdown and HTML hold the same scenarios | pass | both written from one list | n/a — self-check |

<a id="retrospective-repair-4"></a>
## Retrospective repair 4

**Work completed:** decisions DD-41 to DD-44, fence records FR-34 and FR-35, two new scenarios, T-38 to T-41 → [plan](./phase.md#retrospective-repair-4)

| # | Item | Result | Evidence | Verified |
|---|---|---|---|---|
| 1 | The repair is above the budget, with the Architect's go | pass | [log](../log.md) | n/a — bundle-internal |
| 2 | One decision for each finding from F-4.1 to F-4.3; F-4.4 is the new tests | pass | DD-41 to DD-44 | n/a — bundle-internal |
| 3 | Nothing removed or weakened | pass | the changes of `specification.md` and of the Test Plan only add lines | n/a — self-check |
| 4 | Each new scenario has a test | pass | "a list from an earlier statement" T-38; "a save hook for some rows" T-39 | n/a — bundle-internal |
| 5 | Fences | pass | FR-34 and FR-35; none crossed | n/a — bundle-internal |
| 6 | No new dependency | pass | the plan has none | n/a — bundle-internal |
| 7 | Markdown and HTML hold the same scenarios | pass | both written from one list | n/a — self-check |

<a id="retrospective-repair-5"></a>
## Retrospective repair 5

**Work completed:** decisions DD-45 to DD-47, fence records FR-36 and FR-37, three new scenarios, T-42 to T-44 → [plan](./phase.md#retrospective-repair-5)

| # | Item | Result | Evidence | Verified |
|---|---|---|---|---|
| 1 | The repair is above the budget, with the Architect's go | pass | [log](../log.md) | n/a — bundle-internal |
| 2 | Each finding from F-5.1 to F-5.5 has a decision or an input in the plan; F-5.6 is noticed | pass | DD-45 to DD-47, DD-41 | n/a — bundle-internal |
| 3 | Nothing removed or weakened | pass | the changes of `specification.md` and of the Test Plan only add lines | n/a — self-check |
| 4 | Each new scenario has a test | pass | T-42, T-43 and T-44 | n/a — bundle-internal |
| 5 | Fences | pass | FR-36 and FR-37; none crossed | n/a — bundle-internal |
| 6 | No new dependency | pass | the plan has none | n/a — bundle-internal |
| 7 | Markdown and HTML hold the same scenarios | pass | both written from one list | n/a — self-check |

<a id="retrospective-repair-6"></a>
## Retrospective repair 6

**Work completed:** decision DD-49, fence records FR-38 and FR-39, one new scenario, T-46 → [plan](./phase.md#retrospective-repair-6)

| # | Item | Result | Evidence | Verified |
|---|---|---|---|---|
| 1 | The repair is above the budget, with the Architect's go | pass | [log](../log.md) | n/a — bundle-internal |
| 2 | F-6.1 and F-6.4 are in the plan; F-6.2 and F-6.3 are out of scope, F-6.5 is noticed | pass | DD-49 | n/a — bundle-internal |
| 3 | Nothing removed or weakened | pass | the changes of `specification.md` and of the Test Plan only add lines | n/a — self-check |
| 4 | Each new scenario has a test | pass | T-46 | n/a — bundle-internal |
| 5 | Fences | pass | FR-38 and FR-39; none crossed | n/a — bundle-internal |
| 6 | No new dependency | pass | the plan has none | n/a — bundle-internal |
| 7 | Markdown and HTML hold the same scenarios | pass | both written from one list | n/a — self-check |

<a id="retrospective-repair-7"></a>
## Retrospective repair 7

**Work completed:** fence records FR-40 to FR-43, four new scenarios, T-47 to T-50 → [plan](./phase.md#retrospective-repair-7)

| # | Item | Result | Evidence | Verified |
|---|---|---|---|---|
| 1 | The Architect chose the repair | pass | [log](../log.md), question R/1 | n/a — bundle-internal |
| 2 | F-7.1 to F-7.7 are in the plan | pass | the file table | n/a — bundle-internal |
| 3 | Nothing removed or weakened | pass | the changes of the requirements and of the Test Plan only add lines | n/a — self-check |
| 4 | Each new scenario has a test | pass | T-47 to T-50 | n/a — bundle-internal |
| 5 | Fences | pass | FR-40 to FR-43; none crossed | n/a — bundle-internal |
| 6 | No new dependency | pass | the plan has none | n/a — bundle-internal |
| 7 | Markdown and HTML hold the same scenarios | pass | both written from one list | n/a — self-check |

<a id="retrospective-repair-8"></a>
## Retrospective repair 8

**Work completed:** fence records FR-44 to FR-47, three new scenarios, T-51 to T-54 → [plan](./phase.md#retrospective-repair-8)

| # | Item | Result | Evidence | Verified |
|---|---|---|---|---|
| 1 | The Architect chose the repair | pass | [log](../log.md), question R/7 | n/a — bundle-internal |
| 2 | F-8.1 to F-8.5 and F-8.7 are in the plan | pass | the file table | n/a — bundle-internal |
| 3 | Nothing removed or weakened | pass | the changes of the requirements and of the Test Plan only add lines | n/a — self-check |
| 4 | Each new scenario has a test | pass | T-51 to T-53; T-54 proves a limit of the time | n/a — bundle-internal |
| 5 | Fences | pass | FR-44 to FR-47; none crossed | n/a — bundle-internal |
| 6 | No new dependency | pass | the plan has none | n/a — bundle-internal |
| 7 | Markdown and HTML hold the same scenarios | pass | both written from one list | n/a — self-check |
