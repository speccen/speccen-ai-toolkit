---
type: Summary
phase: "04 — Specification"
status: COMPLETE
phase_file: ./phase.md
description: Five-phase plan, 8 requirements, 8 proof-1 tests at level standard; no new placeholder
---

# Phase 04 Summary — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** an implementation plan with five phases, eight requirements and eight tests.

**Outcome:** a shared proof module, a script that checks and writes, and the layer in the shared pages → [full detail](./phase.md#implementation-plan)

**Specification:** [specification.html](./specification.html) — full (reduced view: [specification.md](./specification.md))

**Stakeholder seeds:** [doc-executive.md](./doc-executive.md) · [doc-business.md](./doc-business.md)

**ADRs raised in this phase:** none → [table](./phase.md#adrs-raised)

**Open items carried forward:** none beyond DD-4 → [detail](./phase.md#open-items)

## Delegate gate check

Self-check: done — 1 correction: [DD-8](../decisions.md#dd-8) said that the other views do not link to the new view, but the brief asks for the layer in the view links. The delegate approves the Implementation Plan and the Test Plan; basis: the brief and DD-1 to DD-9.

| # | Item | Result | Evidence | Verified |
|---|---|---|---|---|
| 1 | Extensions table complete | pass | no extensions folder | n/a — bundle-internal |
| 2 | Changes, flow, phases with a Why, risks | pass | phase.md#implementation-plan; K-9 to K-11 | confirmed (run 1) |
| 3 | Test Plan in the exact table; each requirement has a proof; each test names its bug | pass | `test_register.py plan` | n/a — bundle-internal |
| 4 | No open claim: each requirement names its closed list | pass | R-1 to R-8; Not covered | n/a — bundle-internal |
| 5 | Fences: no scenario crosses one without a recorded choice | pass | R-3: FR-1, FR-3; R-5: FR-2; R-6: FR-5 | n/a — bundle-internal |
| 6 | Specification and seeds written | pass | this folder | n/a — bundle-internal |

**Traceability**

| Requirement | Scenarios | Tests |
|---|---|---|
| [R-1 \| A proof finds its line] | 7 scenarios | T-1 |
| [R-2 \| The input file is checked] | 5 scenarios | T-2 |
| [R-3 \| Pages with links to the source] | 4 scenarios | T-3 |
| [R-4 \| An update without a person] | 2 scenarios | T-4 |
| [R-5 \| No configuration value] | 2 scenarios | T-5 |
| [R-6 \| One of the layers] | 4 scenarios | T-6 |
| [R-7 \| On the start page] | 3 scenarios | T-7 |
| [R-8 \| The skill and the example] | 3 scenarios | T-8 |

Sources: R-1: brief 2, decisions 4, 6, 7, DD-4 · R-2: decisions 2, 3, acceptance criteria · R-3: decisions 1, 5, 10, DD-3, DD-6 · R-4: the specification, "The proof" · R-5: decision 8, DD-9 · R-6: brief 3, decision 2, DD-8 · R-7: brief 3, decision 11, DD-5 · R-8: brief 1 and 4, DD-7.

**Claims**

- K-9 (row 2) · the domain and behaviour views name their other layers in a fixed list, so a new key of `view_targets` alone changes no output · read the views and `ontology_links.py` · yes → confirmed (run 1)
- K-10 (row 2) · the sample writes the domain layer again after the behaviour layer, so views can link a later layer · read `make_sample.py` · yes → confirmed (run 1)
- K-11 (row 2) · each layer is one dict in `LAYERS`; `search_data` keeps one of two items with the same kind, name and codebase · read it · yes → slip: it keeps the one with the highest `depth`; the plan does not depend on it
