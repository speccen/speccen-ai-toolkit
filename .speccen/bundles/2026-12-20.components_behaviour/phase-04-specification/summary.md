---
type: Summary
phase: "04 — Specification"
status: COMPLETE
phase_file: ./phase.md
description: Seven plan phases; 16 requirements, each with a proof-1 test at level light; specification and intent seeds assembled; go for Phase 05 by the delegate's gate test
---

# Phase 04 Summary — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** interview round 04/1–04/4 (DD-15 … DD-18, all local); Implementation Plan in seven phases; Test Plan (T-1 … T-16 proof-1, T-17 none); specification assembled; intent seeds written.

**Outcome:** a new skill `arch-ontology-components-behaviour` on the existing scanners, reading the components and domain layers → [full detail](./phase.md#implementation-plan)

**Specification (the complete, assembled spec — intent + requirements/scenarios):**
- [specification.html](./specification.html) — full, authoritative (reduced view: [specification.md](./specification.md))

**Stakeholder seeds (intent — expansion seeds, not for verbatim external sharing):**
- Executive → [doc-executive.md](./doc-executive.md)
- Business → [doc-business.md](./doc-business.md)

**ADRs raised in this phase:** none → [table](./phase.md#adrs-raised)

**Open items carried forward:** none that blocks Phase 05; eight binding placeholders and three MATERIAL — unconfirmed decisions (DD-10, DD-12, DD-13) wait for the review round → [detail](./phase.md#open-items)

<a id="delegate-gate-check"></a>
## Delegate gate check

Self-check: done — 3 corrections (fixture typed locals and the `Fulfil` method so the domain layer resolves its state rules; the specification page's dark-mode contrast; DD timestamps)

The delegate approves the Implementation Plan and the Test Plan (decision under delegation, autonomous; basis: Phases 01–03, the ADR placeholders' proposals and log.md 08:17).

| Item | Result | Evidence | Verified |
|---|---|---|---|
| Extensions | pass | no `.speccen/extensions/`; single row | n/a — bundle-internal |
| Proposed changes summary | pass | [Proposed Changes Summary](./phase.md#implementation-plan) — created, modified, deleted (none), data stores (none) | confirmed (run 1) |
| Target-state ASCII flow, linked to Phase 02 | pass | Target-State Execution Flow, link to `../phase-02-code-analysis/phase.md#behaviour` | n/a — bundle-internal |
| Strategy evaluation | pass | one selected, one rejected (out of scope) | n/a — bundle-internal |
| Phases numbered and sequenced | pass | Phases 1–7 | n/a — bundle-internal |
| Checklist items specific and traceable | pass | items name files, functions and fixture lines; anchors in existing code | confirmed (run 1) |
| Build and Validate per phase | pass | 1.4, 2.3, 3.5, 4.6, 5.4, 6.4, Phase 7 | n/a — bundle-internal |
| Every phase states a Why with a source | pass | each Why cites the governing skill, Phase 02, DDs, standing decisions or log.md 08:17 | n/a — bundle-internal |
| Risk mitigation | pass | six rows | confirmed (run 1) |
| Test Plan table, behaviours, Not covered, coverage intent | pass | [Test Plan](./phase.md#test-plan), [Not covered](./phase.md#not-covered) | n/a — bundle-internal |
| Classes and witnesses | pass | 16 proof-1 rows, one `none` row with its reason; no proof-2/3; no safety-net | n/a — bundle-internal |
| Seams in plan Phase 1 | pass | 1.2: five `[seam]` items | n/a — bundle-internal |
| `test_register.py plan` exits 0 | pass | run 08:33: output `ok`, exit 0 | n/a — bundle-internal |
| Intent seeds written, `expandable: true`, STE | pass | `doc-executive.md`, `doc-business.md` | n/a — bundle-internal |
| Executive seed keeps TCO out | pass | Scope Note | n/a — bundle-internal |
| Deviations protocol stated | pass | Deviations Protocol | n/a — bundle-internal |
| Specification assembled (HTML + MD) | pass | `specification.html` from `specification.md` and the plan's flow | n/a — bundle-internal |
| Requirements & scenarios incl. error and edges | pass | R-1 … R-16; failure scenarios in R-2, R-6, R-7, R-8, R-12 | n/a — bundle-internal |
| Diagrams render | pass | SVG parsed as XML; page rendered with `qlmanage` and inspected (dark mode); tag balance checked | n/a — bundle-internal |
| Binding decisions of this phase | pass | none: DD-15 … DD-18 local (reach tests B-1 … B-6 run; none holds) | n/a — bundle-internal |
| Summary links | pass | this file | n/a — bundle-internal |
| index.md current | pass | regenerated with this summary | n/a — bundle-internal |

**Traceability check**

| Source | Scenario(s) | Test(s) |
|---|---|---|
| log.md 08:10 — the behaviour skill (integration rules, five kinds; Phase 01) | R-4, R-5, R-6, R-7, R-8 | T-4, T-5, T-6, T-7, T-8 |
| log.md 08:17 — explain the behaviour | R-11 | T-11 |
| log.md 08:17 — the business rules triggering the behaviour | R-4 … R-8, R-11 | T-4 … T-8, T-11 |
| log.md 08:17 — the conditions and constraints | R-6, R-10, R-11 | T-6, T-10, T-11 |
| log.md 08:17 — invariants in play | R-9, R-10 | T-9, T-10 |
| ADR `rules_anchored_on_operations_and_call_edges` (DD-1) | R-3, R-4 | T-3, T-4 |
| ADR `integration_rules_link_domain_rules_by_id` (DD-2) | R-9 | T-9 |
| ADR `request_validation_is_reject` (DD-3) | R-6 | T-6 |
| DD-4 (components required, domain optional) | R-2 | T-2 |
| DD-5, DD-16 (readers) | R-13, R-15 | T-13, T-15 |
| ADR `operation_page_explains_behaviour` (DD-6) | R-11 | T-11 |
| DD-7 (every call site) | R-3 | T-3 |
| ADR `call_element_type` (DD-8) | R-1 | T-1 |
| ADR `behaviour_layer_layout` (DD-9) | R-11, R-12, R-13 | T-11, T-12, T-13 |
| DD-10 (new readers) | R-6, R-7 | T-6, T-7 |
| DD-11 (derive one level) | R-8 | T-8 |
| ADR `integration_rule_ids` (DD-12) | R-4 … R-8 | T-4 … T-8 |
| ADR `rules_in_play` (DD-13) | R-10 | T-10 |
| DD-14 (handler chains) | R-7 | T-7 |
| DD-15 (sample) | R-16 | T-16 |
| DD-17 (needs attention) | R-2, R-6, R-7 | T-2, T-6, T-7 |
| DD-18 (view) | R-14 | T-14 |
| standing `configuration_values_never_recorded` | R-12 | T-12 |
| standing `certification_file` | R-12 | T-12 |
| standing `generated_ste_explanation` | R-11 | T-11 |

Every requirement has a proof-1 row; every scenario has a test; no specification item lacks a source.

Claims

- K-1 (row Checklist items) · `scan_domain._load_csharp` loads `scan_csharp.py` by path · `sed -n 54,59p` · present → confirmed (run 1)
- K-2 (row Checklist items) · `_guards`, `_invocations`, `_locals`, `_parts`, `scan` with `events` · `grep -n` · present → confirmed (run 1)
- K-3 (row Checklist items) · `component_model._resolve`, `_effective_calls` · `grep -n` · present → confirmed (run 1)
- K-4 (row Checklist items) · `ontology_index.build_index`, `store_line`, `_domain_section` · `grep -n "^def "` · present → confirmed (run 1)
- K-5 (row Checklist items) · `render_domain_view.STYLE` · `sed -n 17,22p` · present → confirmed (run 1)
- K-6 (row Proposed changes) · "later arch-ontology-components-behaviour" wording · `grep -n later` · in `rule_model.py:4` → confirmed (run 1); the plan named `rule-model.md` too, which has no such wording — plan corrected to `rule_model.py` only (record repair, no change of conclusion)
- K-7 (row Proposed changes) · domain `SKILL.md` says "planned `arch-ontology-components-behaviour`" · `grep -n planned` · line 20 → confirmed (run 1)
- K-8 (row Proposed changes) · the four reader files name the domain layer · `grep -ln` · all four → confirmed (run 1)
- K-9 (row Proposed changes) · `BookingManager.Book` exists in the sample · `grep -n Book` · lines 9, 32 → confirmed (run 1)
- K-10 (row Proposed changes) · both `make_sample.py` exist · `ls` · both → confirmed (run 1)
- K-11 (row Checklist items) · `write_layer` deletes stale pages · `sed -n 80,86p inspect_domain.py` · lines 82-84 → confirmed (run 1)
- K-12 (row Risk mitigation) · `check_guardrails.py --update` · `grep -n` · present → confirmed (run 1)
- noticed-1 | "In K-8, the RECON.md reference is at line 40, not 39." | not relevant, because the plan cites RECON.md step 3, not a line | K-8 | —
