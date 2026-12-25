---
type: Summary
phase: "04 — Specification"
status: COMPLETE
phase_file: ./phase.md
description: Four-phase plan, 8 requirements, 8 proof-1 tests at level standard; no new placeholder
---

# Phase 04 Summary — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** an implementation plan with four phases, eight requirements and eight tests.

**Outcome:** a flow for each method, joined to rules, drawn as SVG in Python → [full detail](./phase.md#implementation-plan)

**Specification:** [specification.html](./specification.html) — full (reduced view: [specification.md](./specification.md))

**Stakeholder seeds:** [doc-executive.md](./doc-executive.md) · [doc-business.md](./doc-business.md)

**ADRs raised in this phase:** none → [table](./phase.md#adrs-raised)

**Open items carried forward:** none beyond DD-3 to DD-5 → [detail](./phase.md#open-items)

## Delegate gate check

Self-check: done — 1 correction: the plan names three earlier tests that expect a refusal, not five. The delegate approves the Implementation Plan and the Test Plan; basis: the brief, the confirmed scope in log.md and DD-1 to DD-8.

| # | Item | Result | Evidence | Verified |
|---|---|---|---|---|
| 1 | Extensions table complete | pass | no extensions folder | n/a — bundle-internal |
| 2 | Changes, flow, phases with a Why, risks | pass | phase.md#implementation-plan; K-6 | confirmed (run 1) |
| 3 | Test Plan in the exact table; each requirement has a proof; each test names its bug | pass | `test_register.py plan`; K-7 | confirmed (run 1) |
| 4 | No open claim: each requirement names its closed list | pass | R-1 to R-8; Not covered | n/a — bundle-internal |
| 5 | Fences: no scenario crosses one without a recorded choice | pass | R-1: FR-1; R-5: FR-5, FR-6; R-7: FR-2 | n/a — bundle-internal |
| 6 | Specification and seeds written | pass | this folder | n/a — bundle-internal |

**Traceability**

| Requirement | Scenarios | Tests |
|---|---|---|
| [R-1 \| A diagram for each operation] | 3 scenarios | T-1 |
| [R-2 \| Conditions and repetition] | 3 scenarios | T-2 |
| [R-3 \| Stops] | 3 scenarios | T-3 |
| [R-4 \| Problems and rules] | 2 scenarios | T-4 |
| [R-5 \| Calls without a call record] | 3 scenarios | T-5 |
| [R-6 \| Large and circular operations] | 2 scenarios | T-6 |
| [R-7 \| Configuration values are left out] | 2 scenarios | T-7 |
| [R-8 \| Examples, stable ids and line endings] | 3 scenarios | T-8 |

Sources: R-1, R-2, R-3: brief 1 · R-4: brief 2 · R-5: DD-4 · R-6: DD-7 · R-7: brief 3, DD-5 · R-8: brief 4 and Limits, DD-8.

**Claims**

- K-6 (row 2) · `Body.path` takes the offsets of exits that are stated elsewhere and leaves them out · read `path` in `skills/arch/csharp_path.py` · parameter `covered` → confirmed (run 1)
- K-7 (row 3) · three tests expect code 4 for a text in the C# source that equals a configuration value: one in `test_behaviour_ontology.py`, two in `test_rule_dsl.py` · read them · code 4 → confirmed (run 1)

## Retrospective repair 1

Seven scenarios and T-9 to T-13 added → [plan](./phase.md#not-covered). Gate check of the addition: each new scenario has a planned test; no scenario is weaker; DD-9 to DD-12 have a basis and a reach; no fence is crossed.

## Retrospective repair 2

Two scenarios in R-1, T-14 and T-15 added → [plan](./phase.md#not-covered). Gate check of the addition: each new scenario has a planned test; no scenario is weaker; DD-13 and DD-14 have a basis and a reach; no fence is crossed.

## Retrospective repair 3

Three scenarios, T-16 and T-17 added → [plan](./phase.md#not-covered). Gate check of the addition: each new scenario has a planned test; no scenario is weaker; DD-15 to DD-17 have a basis and a reach; no fence is crossed.
