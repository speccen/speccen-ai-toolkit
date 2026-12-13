---
type: Summary
phase: "04 — Specification"
status: COMPLETE
phase_file: ./phase.md
description: Plan of seven phases — fixture and failing tests, scanner, contract and signatures, pages, the restructured viewer with levels and minimap, documents and sample, validation; eleven requirements, eleven Proof tests at level light
---

# Phase 04 Summary — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** interview 04/1 – 04/4 (DD-18 – DD-21); Implementation Plan of seven phases;
Test Plan of eleven rows; specification assembled; two intent seeds.

**Outcome:** extend scanner and model in place, nest the signature in one object under format `/1`,
and rebuild the components viewer on the benchmark's state-and-sizes pattern with a pure,
Node-tested layout module → [full detail](./phase.md#implementation-plan)

**Specification (the complete, assembled spec — intent + requirements/scenarios):**
- [specification.html](./specification.html) — full, authoritative (reduced view: [specification.md](./specification.md))

**Stakeholder seeds (intent — expansion seeds, not for verbatim external sharing):**
- Executive → [doc-executive.md](./doc-executive.md)
- Business → [doc-business.md](./doc-business.md)

**ADRs raised in this phase:** 1, pending — `view_logic_tested_with_node` → [table](./phase.md#adrs-raised)

**Delegated decisions:** 4 ([DD-18 – DD-21](../delegated-decisions.md#dd-18)); none material.

**Open items carried forward:** the four binding placeholders, for the review round → [detail](./phase.md#open-items)

## Delegate gate check

Self-check: done — 2 corrections (R-11 / T-11: `HarbourDbContext` has no public method, so its contract is empty, not "inferred"; the L3 diagram now uses the sample's `Task Cancel(long bookingId)` and `Book(BookRequest request)`)

Plan and Test Plan approved under delegation (autonomous): basis — the Phase 03 decisions and ADR placeholders, log.md; no test waived.

| item | result | evidence | verified |
|---|---|---|---|
| Extensions | pass | [Extensions](./phase.md#extensions) — none exist | n/a — bundle-internal |
| Proposed changes summary | pass | [Proposed Changes Summary](./phase.md#implementation-plan) | confirmed (run 1) |
| Target-state ASCII flow, linked to Phase 02 | pass | [Target-State Execution Flow](./phase.md#target-flow) | n/a — bundle-internal |
| Strategy evaluation | pass | "Phase 03 decided the approach" | n/a — bundle-internal |
| Phases numbered and sequenced | pass | Phases 1 – 7 | n/a — bundle-internal |
| Checklist items specific and traceable | pass | each item names a file, function or element | confirmed (run 1) |
| Build and Validate per phase | pass | 1.4, 2.3, 3.4, 4.3, 5.3, 6.3, 7.1 | n/a — bundle-internal |
| Why with a source per phase | pass | each phase's **Why** cites Phase 02/03, a DD or log.md | n/a — bundle-internal |
| Risk mitigation | pass | Risk Mitigation table | n/a — bundle-internal |
| Test Plan table, behaviours, not covered, coverage | pass | [Test Plan](./phase.md#test-plan), [Not covered](./phase.md#not-covered) | n/a — bundle-internal |
| Classes; every R has proof; no proof-2/3; no safety-net | pass | T-1 – T-11 all `proof-1`; R-1 – R-11 each traced | n/a — bundle-internal |
| Seams in plan Phase 1 | pass | 1.2 `[seam]` items | confirmed (run 1) |
| `test_register.py plan` exits 0 | pass | run: `ok`, exit 0 | n/a — bundle-internal |
| Seeds written, STE, no TCO figures | pass | [doc-executive.md](./doc-executive.md), [doc-business.md](./doc-business.md) | n/a — bundle-internal |
| Deviations protocol | pass | Deviations Protocol | n/a — bundle-internal |
| Specification assembled with requirements | pass | [specification.html](./specification.html), [specification.md](./specification.md) | n/a — bundle-internal |
| Diagrams render | pass | headless Chrome screenshot: the three SVGs draw | n/a — bundle-internal |
| Binding decisions have ADRs listed | pass | DD-21 → `view_logic_tested_with_node` in [ADRs raised](./phase.md#adrs-raised) | n/a — bundle-internal |
| Summary and index | pass | this file; [index](../index.md) | n/a — bundle-internal |

| noticed-1 | The K-8 pattern covers `IShowcaseEngine` and `IMarkerEngine` through their contained names | not relevant — the count of 0 covers them, as the verifier states | run 1 report | — |

**Claims**

- K-1 (row Checklist items) · `_members(src, body_start, body_end, type_name)` at `scan_csharp.py:232`, called from `scan()` → slip — call at :504
- K-2 (row Checklist items) · `params()` strips `\[[^\]]*\]` (`scan_csharp.py:190-199`) → confirmed (run 1)
- K-3 (row Checklist items) · `build(...)` at `component_model.py:190`; operations at :253 → confirmed (run 1)
- K-4 (row Checklist items) · `summary_page` :559, `component_page` :653 → confirmed (run 1)
- K-5 (row Seams) · components `index.html` has no minimap, level, pct or side-toggle element → confirmed (run 1)
- K-6 (row Proposed changes) · `make_sample.py` says to rerun after a viewer change → confirmed (run 1)
- K-7 (row Proposed changes) · `system-ontology.md` describes `components/<Name>.md` → confirmed (run 1)
- K-8 (row Seams) · no fixture type named like the new fixture types → confirmed (run 1)
- K-9 (row Proposed changes) · README has the `arch-ontology-components/` row → confirmed (run 1)
- K-10 (row Proposed changes) · `SKILL.md` describes `view.html` → confirmed (run 1)

### Traceability

| Source | Scenario(s) | Tests |
|---|---|---|
| log.md "public service contract methods with their parameters and also the return type" | R-1, R-2, R-4 | T-1, T-2, T-4 |
| log.md "at least the service contract public method should be registered in the models" | R-3, R-5, R-6 | T-3, T-5, T-6 |
| log.md "and visible in the HTML representation" | R-7, R-10 | T-7, T-8, T-10 |
| log.md "toggle level of details" + "Names / Contract / Signatures" | R-8 | T-8, T-9 |
| log.md "the mini-navigation-canvas" + "benchmark" | R-9 | T-8, T-10 |
| ADR `service_contract_for_every_component` (DD-3, DD-7) | R-3 | T-3 |
| ADR `contract_method_record` (DD-4, DD-12, DD-13) | R-4, R-5 | T-4, T-5 |
| ADR `additive_components_format` (DD-8) | R-6 | T-6 |
| ADR `view_logic_tested_with_node` (DD-21) | R-8, R-9, R-10 | T-9, T-10 |
| Phase 01 scope "Tests and the regenerated example" | R-11 | T-11 |
| Standing ADRs `provenance_on_every_link`, `code_layer_stdlib_scanner` | R-3 (provenance), R-1 (text scan) | T-3, T-1 |

Every scenario has a test; every requirement has a `proof-1` row; no scenario lacks a source.
