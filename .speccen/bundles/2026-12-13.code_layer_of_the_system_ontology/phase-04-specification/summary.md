---
type: Summary
phase: "04 — Specification"
status: COMPLETE
phase_file: ./phase.md
description: Seven-phase plan for arch-ontology-code; fourteen requirements; fifteen tests at level light; specification and intent seeds frozen
---

# Phase 04 Summary — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** interview 04/1 – 04/4 (DD-20 – DD-23); Implementation Plan in seven phases
(seams and fixture, shared index, scanner and taxonomy, model and pages, view, skill and docs and
sample, validation); Test Plan T-1 – T-15; requirements R-1 – R-14; specification and two intent seeds.

**Outcome:** a standard-library scanner and model builder with a JSON taxonomy (IDesign default),
a shared layer-aware ontology index, per-component pages and a self-contained `view.html` →
[full detail](./phase.md#implementation-plan)

**Specification (the complete, assembled spec — intent + requirements/scenarios):**
- [specification.html](./specification.html) — full, authoritative (reduced view: [specification.md](./specification.md))

**Stakeholder seeds (intent — expansion seeds, not for verbatim external sharing):**
- Executive → [doc-executive.md](./doc-executive.md)
- Business → [doc-business.md](./doc-business.md)

**ADRs raised in this phase:** none → [table](./phase.md#adrs-raised)

**Delegated decisions:** 4 in this phase ([DD-20 – DD-23](../delegated-decisions.md#dd-20)), all local.

**Open items carried forward:** the nine binding placeholders to the review round → [detail](./phase.md#open-items)

## Delegate gate check

Self-check: done — 3 corrections (plan 4.1 role-provenance rule rewritten as one rule; 04/4 question made one decision; the forbidden-call example changed from Manager → ResourceAccess — allowed under IDesign — to an upward Engine → Manager call, in the plan, T-8, R-4 and the specification)

| item | result | evidence | verified |
|---|---|---|---|
| 1. Extensions | pass | none exist | n/a — bundle-internal |
| 2. Proposed changes list every file | pass | create 12 groups, modify 9 | confirmed (run 1) |
| 3. Target flow linked to Phase 02 | pass | [target flow](./phase.md#target-flow) | n/a — bundle-internal |
| 4. Strategy evaluation | pass | three strategies; DD-7 | n/a — bundle-internal |
| 5. Phases numbered and sequenced | pass | Phases 1 – 7 | n/a — bundle-internal |
| 6. Items specific and traceable | pass | each names a file, symbol or rule | confirmed (run 1) |
| 7. Build and Validate per phase | pass | 1.4, 2.3, 3.3, 4.4, 5.2, 6.4, 7.1 | n/a — bundle-internal |
| 8. Why with a source per phase | pass | Phases 1 – 7 cite DDs, the evolution gap, log.md | n/a — bundle-internal |
| 9. Risks | pass | 5 risks incl. secrets and prompt injection | n/a — bundle-internal |
| 10. Test Plan table, behaviours, Not covered | pass | [Test Plan](./phase.md#test-plan), [Not covered](./phase.md#not-covered) | n/a — bundle-internal |
| 11. Classes | pass | R-1 – R-14 each have a proof-1 row (T-12 → R-8, R-9; T-14 → R-13, R-14); T-15 logic | n/a — bundle-internal |
| 12. Seams first | pass | plan 1.2 `[seam]` × 3 | n/a — bundle-internal |
| 13. `test_register.py plan` exits 0 | pass | `ok` | n/a — bundle-internal |
| 14. Seeds, `expandable: true`, STE | pass | [doc-executive.md](./doc-executive.md), [doc-business.md](./doc-business.md) | n/a — bundle-internal |
| 15. No TCO | pass | Scope Note | n/a — bundle-internal |
| 16. Deviations protocol | pass | stated | n/a — bundle-internal |
| 17. Specification assembled, requirements WHEN–THEN | pass | [specification.html](./specification.html), [specification.md](./specification.md); R-7 leak, R-8 stale, R-5 unmatched | n/a — bundle-internal |
| 18. Diagrams render | pass | Quick Look render: three SVGs draw (layers, chain, provenance) | n/a — bundle-internal |
| 19. Binding decisions of this phase | pass | none (DD-20 – DD-23 local) | n/a — bundle-internal |
| 20. Summary and index | pass | this file; [index](../index.md) | n/a — bundle-internal |
| noticed-1 | K-3 checked only that the line exists, not that it is in Step 3 | corrected — `SKILL.md:120–127` is "## Step 3 — Report" and its store-line paragraph | K-3 | — |

**Traceability**

| Source | Scenario | Tests |
|---|---|---|
| log.md "taxonomy is important … not the only taxonomy supported" (DD-2, DD-12) | R-1 | T-3, T-4 |
| DD-7 scanner | R-2 | T-5, T-15 |
| log.md "components managing the business capabilities and operations" (DD-12 `owns_operations`) | R-3 | T-7 |
| log.md "engines to acctually execute the work" (DD-18) | R-4 | T-8 |
| log.md "resource access components to find and retrieve stored data" (DD-13) | R-5 | T-6, T-9 |
| log.md "and call external API's" (DD-14) | R-6 | T-10 |
| DD-10 | R-7 | T-11 |
| log.md "inferred and certified" (DD-6, DD-15) | R-8 | T-12 |
| DD-16 | R-9 | T-12 |
| log.md "this ontology should also be vieuwable" (DD-19) | R-10 | T-13 |
| DD-8 | R-11 | T-1 |
| DD-9 | R-12 | T-2 |
| Phase 02 file listings | R-13 | T-14 |
| DD-17 | R-14 | T-14 |

Claims
- K-1 (row 6) · `build_index`, `INDEX_INTRO`, `regenerate` calls it → confirmed
- K-2 (row 6) · `write_outputs` writes the index via `build_index` (`inspect_datastore.py:692`) → confirmed
- K-3 (row 6) · data-store Step 3 store line (`SKILL.md:127`) → confirmed
- K-4 (row 2) · governing "## System Ontology" heading (`SKILL.md:860`) → confirmed
- K-5 (row 2) · CI `node --check` step and `examples/data-store-ontology/**` path → confirmed
- K-6 (row 2) · `ARCHITECTURE.md:353` data-store row → confirmed
- K-7 (row 6) · sample: 24 tables in `billing`, `booking`, `core`, `events` → confirmed
- K-8 (row 6) · viewer path constant `VIEWER = pathlib.Path(__file__).resolve().parent.parent / "viewer"` → slip; citation corrected

