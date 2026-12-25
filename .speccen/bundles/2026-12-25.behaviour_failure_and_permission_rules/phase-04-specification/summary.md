---
type: Summary
phase: "04 — Specification"
status: COMPLETE
phase_file: ./phase.md
description: Four-phase plan, 9 requirements, 9 proof-1 tests at level standard; no new placeholder
---

# Phase 04 Summary — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---


**Work completed:** an implementation plan with four phases, nine requirements and nine tests.

**Outcome:** facts in the scanner, rules in the model, texts in the shared writer → [full detail](./phase.md#implementation-plan)

**Specification:** [specification.html](./specification.html) — full (reduced view: [specification.md](./specification.md))

**Stakeholder seeds:** [doc-executive.md](./doc-executive.md) · [doc-business.md](./doc-business.md)

**ADRs raised in this phase:** none → [table](./phase.md#adrs-raised)

**Open items carried forward:** none beyond DD-2 to DD-4 → [detail](./phase.md#open-items)

## Delegate gate check

Self-check: done — 0 corrections. The delegate approves the Implementation Plan and the Test Plan; basis: the brief and DD-1 to DD-6.

| # | Item | Result | Evidence | Verified |
|---|---|---|---|---|
| 1 | Extensions table complete | pass | no extensions folder | n/a — bundle-internal |
| 2 | Changes, flow, phases with a Why, risks | pass | phase.md#implementation-plan; K-7 | confirmed (run 1) |
| 3 | Test Plan in the exact table; each requirement has a proof; each test names its bug | pass | `test_register.py plan` | n/a — bundle-internal |
| 4 | No open claim: each requirement names its closed list | pass | R-1 to R-9; Not covered | n/a — bundle-internal |
| 5 | Specification and seeds written | pass | this folder | n/a — bundle-internal |

**Traceability**

| Requirement | Scenarios | Tests |
|---|---|---|
| [R-1 \| An ignored fault is a rule and is listed] | 2 scenarios | T-1 |
| [R-2 \| A returned or translated fault is a rule] | 2 scenarios | T-2 |
| [R-3 \| A handled exception is a rule] | 3 scenarios | T-3 |
| [R-4 \| An authorization attribute is a permission rule] | 3 scenarios | T-4 |
| [R-5 \| A missing authorization is listed] | 2 scenarios | T-5 |
| [R-6 \| An uncertain use is named, not judged] | 1 scenario | T-6 |
| [R-7 \| Calls written with `this.` count] | 1 scenario | T-7 |
| [R-8 \| The pages show the two kinds] | 1 scenario | T-8 |
| [R-9 \| The sample shows each case and nothing else changes] | 1 scenario | T-9 |

Sources: R-1, R-2: brief 1 and 5 · R-3: brief 2 · R-4: brief 3 · R-5: brief 4 · R-6: brief, Limits · R-7: DD-5 · R-8: brief 6 · R-9: brief 7 and Limits.

**Claims**

- K-7 (row 2) · the DSL writer already has a form for both kinds · `grep -nE '^def _(failure|permission)' skills/arch/rule_dsl_text.py` · two lines → confirmed (run 1)
