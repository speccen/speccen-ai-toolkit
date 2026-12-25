---
type: Summary
phase: "02 — Code Analysis"
status: COMPLETE
phase_file: ./phase.md
description: The facts exist for the most part; calls through lazy fields and through other classes are missed
---

# Phase 02 Summary — Code Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** the scanner, the path module, the model, the view and the three write checks were read; the scan ran on a real codebase, outside the repository.

**Outcome:** most facts exist; the model drops conditions and checks without a rule; two writing styles hide calls → [full detail](./phase.md#outcome)

**Open items carried forward:** O-2 to O-7 (Phase 03) → [detail](./phase.md#open-items)

**Evolution-gap doc:** not generated — no structural evolution-blocker found

**Delegated decisions:** none in this phase

## Delegate gate check

Self-check: done — 0 corrections.

| # | Item | Result | Evidence | Verified |
|---|---|---|---|---|
| 1 | Extensions table complete | pass | no extensions folder | n/a — bundle-internal |
| 2 | Architecture, behaviour, ASCII diagram, known issues | pass | phase.md#code-analysis; K-1 to K-4 | confirmed (run 1) |
| 3 | Conventions scanned; test conventions recorded | pass | phase.md#conventions | n/a — bundle-internal |
| 4 | Performance and similar components | pass | phase.md | n/a — bundle-internal |
| 5 | Evolution gap determined | pass | not generated: no indicator fires | n/a — bundle-internal |
| 6 | No blocking open question | pass | O-2 to O-7 are decisions for Phase 03 | n/a — bundle-internal |
| noticed-1 | a `reject` rule gives at most one exit step for each overload | not relevant, because the diagram gets its stops from the exits and not from the rules | O-5 | — |
| noticed-2 | the whole call through a lazy field is missing, not only its receiver | not relevant, because P02-1 says the same | P02-1 | — |

**Claims**

- K-1 (row 2) · an exit gets a step only through a `reject` rule with an `exit_line` · read `steps_of` in `skills/arch/arch-ontology-components-behaviour/scripts/behaviour_model.py` · the only place that makes a step with `exit` → confirmed (run 1)
- K-2 (row 2) · a call or step in the model has no key for its condition · read the same function · the dictionaries `step` and `own` → confirmed (run 1)
- K-3 (row 2) · the call pattern needs a bracket directly after the member of the field, so `_engine.Value.Import(…)` gives no site for `Import` · read `INVOKE` in `skills/arch/arch-ontology-components-domain/scripts/scan_domain.py` · one receiver, one member, then `(` → confirmed (run 1)
- K-4 (row 2) · three commands stop with code 4 when an output has a configuration value · `grep -rn "would contain a configuration value" skills/arch` · three files, one line each → confirmed (run 1)
