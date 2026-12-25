---
type: Summary
phase: "05 — Implementation"
status: COMPLETE
phase_file: ./phase.md
description: Both kinds of rule are built; 9 planned tests green, each seen red first; one local deviation
---

# Phase 05 Summary — Implementation

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---


**Work completed:** scanner facts, rules, texts, pages, sample and documents.

**Outcome:** the behaviour layer finds both kinds → [full detail](./phase.md#implementation-summary)

**Tests:** 11 planned (9 proof-1, 2 regression), 11 green, none waived → [test-register.md](../test-register.md)

**Deviations:** 1, decided by the delegate → [detail](./phase.md#deviations)

**ADRs raised in this phase:** none → [detail](./phase.md#adrs-raised)

**Open items carried forward:** 2 → [detail](./phase.md#open-items)

## Delegate gate check

Self-check: done — 0 corrections.

| # | Item | Result | Evidence | Verified |
|---|---|---|---|---|
| 1 | Extensions; conventions re-read | pass | phase.md | n/a — bundle-internal |
| 2 | Each scenario has a passing planned test | pass | R-1 to R-9 with T-1 to T-9; I-1 | confirmed (run 1) |
| 3 | Delivered behaviour matches the plan | pass | I-2, I-3, I-4 | confirmed (run 1) |
| 4 | Deviation has a decision, a reach and a Why | pass | phase.md#deviations | n/a — bundle-internal |
| 5 | No assertion or scenario weakened | pass | Deviation 1; I-5 | confirmed (run 1) |
| 6 | `test_register.py sync --final` at level standard | pass | `ok` | n/a — self-check |
| 7 | Suites | pass | no failure that the unchanged code does not have | n/a — self-check |
| 8 | No new dependency; no waiver | pass | I-6 | confirmed (run 1) |

**Claims**

- I-1 (row 2) · the nine planned tests pass · `python -I -m unittest discover -s tests/arch-ontology -p test_failure_and_permission.py` · 9 tests, OK → confirmed (run 1)
- I-2 (row 3) · the sample has an ignored fault with the text `ignore` · rule `failure:CateringManager.Repeat->CateringAccess.Save@fault` in `examples/components-behaviour-ontology/ontology/behaviour/harbour_events/behaviour.json` · `does` is `ignore` → confirmed (run 1)
- I-3 (row 3) · that file lists `CateringManager.Repeat` as an operation without an authorization attribute · its `needs_attention` · one line with "3 of 4" → confirmed (run 1)
- I-4 (row 3) · `scan_domain.py` and `scan_csharp.py` did not change · `git diff --stat eb8aab5 -- skills/arch/arch-ontology-components-domain skills/arch/arch-ontology-components/scripts` · no output → confirmed (run 1)
- I-5 (row 5) · the changed assertion about `this.` demands the call in the text · `git diff eb8aab5 -- tests/arch-ontology/test_rule_dsl.py` · `assertIn("call OrderAccess.Cancel", …)` → confirmed (run 1)
- I-6 (row 8) · the changed scripts import the standard library only · `git diff eb8aab5 -- skills | grep '^+import\|^+from'` · no output → confirmed (run 1)
