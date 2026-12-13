---
type: Summary
phase: "04 — Specification"
status: COMPLETE
phase_file: ./phase.md
description: Five-phase plan for a peer module ossie_export.py; nine requirements; ten Proof and Logic tests at level light; specification and intent seeds frozen
---

# Phase 04 Summary — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** interview 04/1 – 04/3 (DD-18 – DD-20); Implementation Plan in five phases
(seams and failing tests, the exporter, wiring, documents and sample, validation); Test Plan
T-1 – T-11; nine requirements R-1 – R-9; specification and two intent seeds.

**Outcome:** a peer projection module `ossie_export.py`, written by every writer inside the leak
check, proved by standard-library tests against a vendored, pinned Ossie schema and one recorded
official-validator run → [full detail](./phase.md#implementation-plan)

**Specification (the complete, assembled spec — intent + requirements/scenarios):**
- [specification.html](./specification.html) — full, authoritative (reduced view: [specification.md](./specification.md))

**Stakeholder seeds (intent — expansion seeds, not for verbatim external sharing):**
- Executive → [doc-executive.md](./doc-executive.md)
- Business → [doc-business.md](./doc-business.md)

**ADRs raised in this phase:** none → [table](./phase.md#adrs-raised)

**Delegated decisions:** 3 in this phase ([DD-18 – DD-20](../delegated-decisions.md#dd-18)), all local and not material.

**Open items carried forward:** O-4 (sample regenerated, plan 4.2); five binding placeholders to the review round → [detail](./phase.md#open-items)

## Delegate gate check

Self-check: done — 3 corrections (plan 2.2 `datatype` rule rewritten to one clear rule; T-1, T-2, T-6 wording made checkable; plan 1.3 lists the annotation keywords the checker skips, from noticed-1)

| item | result | evidence | verified |
|---|---|---|---|
| 1. Extensions | pass | [Extensions](./phase.md#extensions) — none exist | n/a — bundle-internal |
| 2. Proposed changes list every file | pass | [Proposed Changes Summary](./phase.md#implementation-plan) — create 5, modify 8, delete none | confirmed (run 1) |
| 3. Target-state flow, linked to Phase 02 | pass | [Target-State Execution Flow](./phase.md#target-flow) | confirmed (run 1) |
| 4. Strategy evaluation | pass | one approach; no alternative viable (DD-15, DD-17) | n/a — bundle-internal |
| 5. Phases numbered and sequenced | pass | Phases 1 – 5 | n/a — bundle-internal |
| 6. Checklist items specific and traceable | pass | each names a file, symbol or command | confirmed (run 1) |
| 7. Each phase ends with Build and Validate | pass | 1.4, 2.6, 3.3, 4.3, 5.1 | n/a — bundle-internal |
| 8. Every phase has a Why with a source | pass | Phases 1 – 5 cite the Tests section, DDs, Phase 02 findings | n/a — bundle-internal |
| 9. Risk table | pass | 5 risks | n/a — bundle-internal |
| 10. Test Plan table, behaviours, Not covered, coverage intent | pass | [Test Plan](./phase.md#test-plan), [Not covered](./phase.md#not-covered) | n/a — bundle-internal |
| 11. Classes: every R has proof; witnesses; retire conditions | pass | R-1 – R-9 → T-1 – T-9 (proof-1); no proof-2/3, no safety-net | n/a — bundle-internal |
| 12. Seams in the first phase | pass | plan 1.2 `[seam]` | n/a — bundle-internal |
| 13. `test_register.py plan` exits 0 | pass | output `ok`, exit 0 | n/a — bundle-internal |
| 14. Seeds written, `expandable: true` | pass | [doc-executive.md](./doc-executive.md), [doc-business.md](./doc-business.md) | n/a — bundle-internal |
| 15. Seeds in STE style | pass | short active sentences; terms `ossie.json`, `schema.json`, "map" used throughout | n/a — bundle-internal |
| 16. No TCO figures | pass | Scope Note | n/a — bundle-internal |
| 17. Deviations protocol | pass | [phase.md](./phase.md#implementation-plan) → Deviations Protocol | n/a — bundle-internal |
| 18. Specification assembled | pass | [specification.html](./specification.html), [specification.md](./specification.md) — requirements and tests projected from `phase.md` | n/a — bundle-internal |
| 19. Requirements with WHEN–THEN, incl. error and edge | pass | R-1 – R-9; R-5 dangling FK, R-7 leak, R-8 empty | n/a — bundle-internal |
| 20. Diagrams render | pass | rendered with Quick Look: L1, L2 (an arrow rerouted off a label) and the argument diagram draw | n/a — bundle-internal |
| 21. Binding decisions of this phase have ADRs | pass | none binding (DD-18 – DD-20 local) | n/a — bundle-internal |
| 22. Summary links plan, spec, seeds | pass | this file | n/a — bundle-internal |
| 23. `index.md` current | pass | [index](../index.md) | n/a — bundle-internal |
| noticed-1 | the K-8 command also counted property and definition names; the schema's real keywords include `$id`, `$schema`, `title`, `description`, `examples` | corrected — plan 1.3 skips those annotations; the other keywords are in the checker list | K-8 | — |

**Traceability**

| Source | Scenario | Tests |
|---|---|---|
| log.md "add the ossie export via the speccen workflow" | R-1 a run writes the file | T-1 |
| ADR 2026-12-13.schema_json_stays_source (DD-2) | R-1 (`schema.json` unchanged) | T-1 |
| ADR 2026-12-13.ossie_version_0_3_0_dev0 (DD-6) | R-2 schema and references | T-2 |
| ADR 2026-12-13.ossie_file_json_next_to_schema (DD-7) | R-1, R-7 | T-1, T-7 |
| ADR 2026-12-13.ossie_names (DD-8) | R-6 case repeats; R-3 | T-6, T-3 |
| ADR 2026-12-13.ossie_validation_without_dependency (DD-15) | R-2 | T-2 (+ plan 5.1 validator run) |
| DD-3 facts only; DD-12 – DD-14, DD-16 | R-4, R-5 | T-4, T-5 |
| DD-10 type map | R-3 | T-3, T-10 |
| DD-11 views | R-3, R-4 | T-3, T-4 |
| DD-17 every writer; DD-18 empty | R-1, R-8 | T-1, T-8 |
| Phase 02 file listings | R-9 | T-9 |

Every requirement has a scenario and a `proof-1` row; every specification item cites Phase 01, a Phase 03 decision or an ADR.

Claims
- K-1 (row 6) · `load_sibling`, `write_outputs`, `files = {`, `return folder` · grep → confirmed (654, 664, 670, 688)
- K-2 (row 6) · `snake`, `_store_intro`, `INDEX_INTRO`, `build_index`, `regenerate` · grep → confirmed
- K-3 (row 6) · `make_sample.build` calls `files.regenerate` · grep → confirmed (171)
- K-4 (row 6) · SKILL.md headings and regenerate note · grep → confirmed (131, 137, 170)
- K-5 (row 6) · `system-ontology.md` tree has `view.html` · grep → confirmed (25)
- K-6 (row 2) · README files name `schema.json` · grep → confirmed
- K-7 (row 6) · `unittest` and `load()` helper · grep → confirmed
- K-8 (row 6) · schema keywords within the checker set · python → confirmed (see noticed-1)
- K-9 (row 10) · DataType and Cardinality enums · python → slip — Cardinality order `ManyToOne, OneToOne, OneToMany`; corrected nowhere needed (the plan names no order)

