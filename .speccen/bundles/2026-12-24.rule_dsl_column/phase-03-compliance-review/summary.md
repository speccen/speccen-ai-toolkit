---
type: Summary
phase: "03 — Compliance & Review"
status: COMPLETE
phase_file: ./phase.md
description: Ten decisions answered (seven binding, as placeholders); twelve standing decisions complied with, none crossed; ready for the specification
---

# Phase 03 Summary — Compliance & Review

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** ten questions answered in two rounds; the change was checked against twelve standing decisions.

**Outcome:** Definition of Ready met → [full detail](./phase.md#compliance)

**ADRs in scope:** 19 (7 bundle placeholders, 12 standing) → [table](./phase.md#adrs)
**Binding ADRs:** 7 raised in this phase, 7 pending → [table](./phase.md#adrs)
**Open items carried forward:** none → [detail](./phase.md#open-items)

## Delegate gate check

Self-check: done — 0 corrections.

| # | Item | Result | Evidence | Verified |
|---|---|---|---|---|
| 1 | Extensions | pass | no `.speccen/extensions/compliance-review/` | n/a — self-check |
| 2 | ADR table complete; conclusions rest on checked code facts | pass | [phase.md](./phase.md#adrs) | confirmed (run 1) |
| 3 | Open questions resolved | pass | O-3 to O-7 → [interview](./phase.md#interview) | n/a — bundle-internal |
| 4 | Every binding decision has its placeholder | pass | DD-3 to DD-9, seven files in `adrs/` | n/a — bundle-internal |
| 5 | Every fence touched has a record; none crossed | pass | [FR-1 to FR-12](../decisions.md#fr-1) | n/a — bundle-internal |
| 6 | No blocking placeholder | pass | all `PENDING` files have `reach: binding` | n/a — bundle-internal |
| 7 | Definition of Ready evaluated | pass | [outcome](./phase.md#outcome) | n/a — bundle-internal |
| 8 | Prototypes | pass | none; `prototypes: 0` | n/a — self-check |
| 9 | Summary written, index current | pass | this file | n/a — bundle-internal |

**Claims**

- L-1 (row 1) · the dependency policy has no active rule · `grep -vE '^\s*(#|$)' .speccen/dependency-policy.yaml` · only `version: 1` → confirmed (run 1)
- L-2 (row 2) · the example code passes the result of a method call on a field as an argument · `grep -rn '_clock.Now()' examples/components-ontology/src` · an argument of another call → confirmed (run 1), `EventManager.cs:24`
- L-3 (row 2) · no script outside the tests calls `validate()` · `grep -rnE '\.validate\(' skills/arch --include=*.py` · no output → confirmed (run 1)
- L-4 (row 2) · a gate id is built from caller, callee and condition · read `behaviour_model.py`, the call `add("gate", …)` · caller, callee, condition → confirmed (run 1), `behaviour_model.py:303`
- L-5 (row 2) · a check constraint with one column gives no invariant rule · read `domain_model.py`, the loop over `checks` · `len(named) < 2: continue` → confirmed (run 1), `domain_model.py:399`
