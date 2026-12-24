---
type: Summary
phase: "05 — Implementation"
status: COMPLETE
phase_file: ./phase.md
description: The rule DSL column is built; 20 tests green, each seen red first and each mutant killed; one local deviation
---

# Phase 05 Summary — Implementation

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** the checker, the writer, the five new kinds, the two columns in both views, the DSL blocks on the pages, the reference and the new samples.

**Outcome:** each rule of both layers has a DSL text that the checker accepts, or a sentence that says why it has none → [full detail](./phase.md#implementation-summary)

**Tests:** 20 planned, 20 green (19 proof-1, 1 proof-2), none waived; each was red first, and each has a killed mutant → [test-register.md](../test-register.md)

**Deviations:** 1, decided by the delegate → [detail](./phase.md#deviations)

**ADRs raised in this phase:** none → [detail](./phase.md#adrs-raised)

**Open items carried forward:** 3 → [detail](./phase.md#open-items)

## Delegate gate check

Self-check: done — 1 corrections.

| # | Item | Result | Evidence | Verified |
|---|---|---|---|---|
| 1 | Extensions | pass | no `.speccen/extensions/implementation/` | n/a — self-check |
| 2 | Conventions re-read | pass | [phase.md](./phase.md) | n/a — bundle-internal |
| 3 | All plan items ticked | pass | [plan](../phase-04-specification/phase.md#implementation-plan) | n/a — bundle-internal |
| 4 | Deviation has a decision, a reach and a Why | pass | [Deviation 1](./phase.md#deviations), DD-17 | n/a — bundle-internal |
| 5 | The delivered behaviour matches the plan | pass | commits 2f9bb67 to 90e6e91 | confirmed (run 1) |
| 6 | Each plan phase ended with a validation | pass | [summary table](./phase.md#implementation-summary) | n/a — bundle-internal |
| 7 | Planned tests written and passing | pass | [test runs](./phase.md#test-runs) | confirmed (run 1) |
| 8 | No assertion, class, scenario or requirement weakened | pass | T-12 is stricter; only the planned edit in `test_ontology_navigation.py` | confirmed (run 1) |
| 9 | Each `first` test red for the right reason; each mutant killed | pass | 24 mutants for 20 tests, all killed | n/a — self-check |
| 10 | Each scenario has a passing planned test | pass | R-1 T-1; R-2 T-2; R-3 T-3, T-4; R-4 T-5, T-6, T-7; R-5 T-8, T-9; R-6 T-10 to T-13; R-7 T-14; R-8 T-15, T-16; R-9 T-17; R-10 T-18; R-11 T-19; R-12 T-20 | confirmed (run 1) |
| 11 | `test_register.py sync --final` at level full | pass | `ok`, exit 0, 0 divergences | n/a — self-check |
| 12 | No new dependency | pass | standard library only | confirmed (run 1) |
| 13 | No waiver | pass | none | n/a — bundle-internal |
| 14 | All suites and the guardrail check | pass | no unexpected failure; exception stated in [test runs](./phase.md#test-runs) | n/a — self-check |
| 15 | Fences | pass | FR-17 to FR-19; none crossed | n/a — bundle-internal |
| 16 | State and index | pass | updated with this commit | n/a — bundle-internal |

**Claims**

- I-1 (row 5) · 3 families with 7, 8 and 2 kinds · read `rule_model.py` · yes → confirmed (run 1)
- I-2 (row 7) · 20 markers, T-1 to T-20 · grep · 20 → confirmed (run 1)
- I-3 (row 10) · `test_no_wrong_text` passes · single run · OK → confirmed (run 1)
- I-4 (row 10) · `test_random_conditions` passes · single run · OK → confirmed (run 1)
- I-5 (row 10) · `test_samples_show_the_dsl` passes · single run · OK → confirmed (run 1)
- I-6 (row 10) · `test_documents` passes · single run · OK → confirmed (run 1)
- I-7 (row 10) · `test_older_model` passes · single run · OK → confirmed (run 1)
- I-8 (row 12) · the two modules import only the standard library · grep · yes → confirmed (run 1)
- I-9 (row 10) · 0 wrong texts in the samples; 23 of 23 and 15 of 17 rules with a text · `rule_dsl.py <file>` · yes → confirmed (run 1)
- I-10 (row 5) · only `rule_dsl_text.py` makes the two keys (`text` and `merge`); both layers store the result on each record · grep · yes → slip, corrected: `merge` was not named (run 1)
- I-11 (row 5) · no script in the two views · grep · none → confirmed (run 1)
- I-12 (row 8) · only the planned test files changed · `git diff --stat` · yes → confirmed (run 1)
- I-13 (row 5) · the data-store and components samples did not change · `git diff --stat` · none → confirmed (run 1)
