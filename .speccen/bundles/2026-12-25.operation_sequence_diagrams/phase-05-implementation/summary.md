---
type: Summary
phase: "05 — Implementation"
status: COMPLETE
phase_file: ./phase.md
description: The diagrams are built; 17 planned tests green, each seen red first; four local deviations
---

<a id="phase-top"></a>
# Operation sequence diagrams — Phase 05 Summary — Implementation

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** flow facts, model, drawing, configuration values, line endings, example and documents.

**Outcome:** a generated sequence diagram for each operation, compared with the mock-up → [full detail](./phase.md#implementation-summary)

**Tests:** 17 planned, 17 green, none waived → [test-register.md](../test-register.md)

**Deviations:** 4, decided by the delegate → [detail](./phase.md#deviations)

**ADRs raised in this phase:** none → [detail](./phase.md#adrs-raised)

**Open items carried forward:** 2 → [detail](./phase.md#open-items)

## Delegate gate check

Self-check: done — 0 corrections.

| # | Item | Result | Evidence | Verified |
|---|---|---|---|---|
| 1 | Extensions; conventions re-read | pass | phase.md | n/a — bundle-internal |
| 2 | Each scenario has a passing planned test | pass | R-1 to R-8 with T-1 to T-8; I-1 | confirmed by the verifier |
| 3 | Delivered behaviour matches the plan | pass | I-2, I-3, I-4 | confirmed by the verifier |
| 4 | Each deviation has a decision, a reach and a Why | pass | phase.md#deviations | n/a — bundle-internal |
| 5 | No assertion or scenario weakened | pass | Deviations 3 and 4; I-5 | confirmed by the verifier |
| 6 | Fences: `scan_csharp.py` did not change; FR-1 is the recorded choice of the Architect | pass | I-6 | confirmed by the verifier |
| 7 | `test_register.py sync --final` at level standard | pass | `ok` | n/a — self-check |
| 8 | Suites | pass | no failure that the unchanged code does not have | n/a — self-check |
| 9 | No new dependency; no waiver | pass | I-7 | confirmed by the verifier |

**Claims**

- I-1 (row 2) · the eight planned tests pass · `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py` · 8 tests, OK
- I-2 (row 3) · each operation with steps has a diagram in the committed example · `<figure class="seq"` in `examples/components-behaviour-ontology/ontology/behaviour/harbour_events/view.html` · one for each operation of `behaviour.json` whose flow has steps
- I-3 (row 3) · the diagram of `CateringManager.RepeatForSeason` has the kinds call, stop, other, own and event, a loop, and an ignored fault in class `problem` · the same file · present
- I-4 (row 3) · the page has no script · `<script` in the same file · no match
- I-5 (row 5) · five earlier tests now demand code 0, no value in any file, and the fixed word · `git diff a8fd4fb -- tests/arch-ontology/test_rule_dsl.py tests/arch-ontology/test_behaviour_ontology.py tests/arch-ontology/test_domain_ontology.py` · as said
- I-6 (row 6) · `scan_csharp.py` did not change · `git diff --stat a8fd4fb -- skills/arch/arch-ontology-components/scripts/scan_csharp.py` · no output
- I-7 (row 9) · the new and changed scripts import the standard library or their own files only · `git diff a8fd4fb -- skills | grep '^+import\|^+from'` · standard library modules only

## Retrospective repair 1

T-9 to T-13 were red before the repair and are green after it (commits f9d921f and 0b364c1); T-1 to T-8 stay green, and no assertion of them changed. No new deviation. Gate check: pass; `test_register.py sync --final` is `ok`.

## Retrospective repair 2

T-14 and T-15 were red before the repair and are green after it (commit 572987c); T-1 to T-13 stay green, and no assertion of them changed. No new deviation. Gate check: pass; `test_register.py sync --final` is `ok`.

## Retrospective repair 3

T-16 and T-17 were red on the code before the repair and are green after it (commit d4aa670); T-1 to T-15 stay green, and no assertion of them changed. No new deviation. Gate check: pass; `test_register.py sync --final` is `ok`.
