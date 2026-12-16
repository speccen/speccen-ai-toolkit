---
type: Summary
phase: "04 — Specification"
status: COMPLETE
phase_file: ./phase.md
description: Five-phase plan — method_chains, pure pane / trace / consumer functions in layout.js, app.js wiring, docs and sample; 5 requirements, 5 proof-1 tests at level light
---

# Phase 04 Summary — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** One delegate interview round (04/1 – 04/5 → DD-12 – DD-16); an Implementation Plan in five phases; a Test Plan of five `proof-1` rows (kind feature, level light); the assembled specification; two intent seeds.

**Outcome:** `component_model.py` writes `method_chains`; pure `Model.chainOf`, `Layout.contractList`, `Layout.paneHtml`, `Layout.consumers` carry the logic; `app.js` wires the pane, the trace and the consumer highlight → [full detail](./phase.md#implementation-plan)

**Specification (the complete, assembled spec — intent + requirements/scenarios):**
- [specification.html](./specification.html) — full, authoritative (reduced view: [specification.md](./specification.md))

**Stakeholder seeds (intent — expansion seeds, not for verbatim external sharing):**
- Executive → [doc-executive.md](./doc-executive.md)
- Business → [doc-business.md](./doc-business.md)

**ADRs raised in this phase:** none → [table](./phase.md#adrs-raised)

**Open items carried forward:** → [detail](./phase.md#open-items)

| # | Item | Settles in |
|---|---|---|
| DD-6 | [DD-6 \| A click highlights only the consumers of the clicked component] — MATERIAL — unconfirmed | review round |
| DD-7 | [DD-7 \| Consumers are the direct callers, not every component upstream] — MATERIAL — unconfirmed | review round |
| DD-12 | [DD-12 \| The pane shows every component's methods expanded, each component collapsible] — MATERIAL — unconfirmed | review round |
| R-W | [R-W \| The app.js wiring has no automated test] — manual headless check in plan 4.3 | Phase 05 |

**Delegated decisions:** 5 new (DD-12 – DD-16), 16 in total → [delegated-decisions.md](../delegated-decisions.md)

<a id="delegate-gate-check"></a>
## Delegate gate check

Self-check: done — 1 correction (the specification's consumer diagram used `PricingEngine`, which calls nothing in the sample; it now uses `SeatingEngine`, which calls `EventAccess` and is called by `BookingManager`).

The delegate approves the Implementation Plan and the Test Plan below (decided under delegation, autonomous; basis: the traceability table, Phases 01 – 03, the standing ADRs). A passed gate test is the go for Phase 05 and freezes the specification and the intent seeds.

| Item | Result | Evidence | Verified |
|---|---|---|---|
| 1 · Extensions table complete | pass | [Extensions](./phase.md#extensions) | n/a — bundle-internal |
| 2 · Proposed changes list every file with its change | pass | [Proposed Changes Summary](./phase.md#implementation-plan) — 10 rows | confirmed (run 1) |
| 3 · Target-state flow as ASCII, linked to Phase 02 | pass | [Target-State Execution Flow](./phase.md#implementation-plan) | n/a — bundle-internal |
| 4 · Strategy evaluation | pass | `<details>` vs custom collapse | n/a — bundle-internal |
| 5 · Phases numbered and in order | pass | Phases 1 – 5 | n/a — bundle-internal |
| 6 · Checklist items specific and traceable | pass | each item names a file and function | confirmed (run 1) |
| 7 · Each phase ends with Build and Validate | pass | 1.3, 2.2, 3.3, 4.3, 5.3 | n/a — bundle-internal |
| 8 · Each phase states a sourced Why | pass | Phases 1 – 5 cite DDs, standing ADRs, lessons or log.md 07:18 | n/a — bundle-internal |
| 9 · Risk table | pass | [Risk Mitigation](./phase.md#implementation-plan) — 6 rows | n/a — bundle-internal |
| 10 · Test Plan table, behaviours, Not covered, coverage intent | pass | [Test Plan](./phase.md#test-plan), [Not covered](./phase.md#not-covered) | n/a — bundle-internal |
| 11 · One class per row; every R has a proof row; no proof-2/3, no safety-net | pass | T-1 – T-5 `proof-1`, R-1 – R-5 | n/a — bundle-internal |
| 12 · Seams in the first phase | pass | plan 1.1: three `[seam]` items | confirmed (run 1) |
| 13 · `test_register.py plan` exits 0 | pass | run 2026-12-16, exit 0 | confirmed (run 1) — main session |
| 14 · Seeds written, `expandable: true` | pass | [doc-executive](./doc-executive.md), [doc-business](./doc-business.md) | n/a — bundle-internal |
| 15 · Seeds in STE style | pass | short active sentences, one term per thing | n/a — bundle-internal |
| 16 · No TCO figures | pass | doc-executive Scope Note | n/a — bundle-internal |
| 17 · Deviations protocol stated | pass | [Deviations Protocol](./phase.md#implementation-plan) | n/a — bundle-internal |
| 18 · Specification assembled; Markdown projection | pass | [specification.html](./specification.html), [specification.md](./specification.md) | n/a — bundle-internal |
| 19 · Requirements & scenarios with edges and errors | pass | R-1 – R-5: overloads, empty chain, cycle, fallback, unknown key, escaping, no consumer | confirmed (run 1) |
| 20 · Diagrams render | pass | both inline SVGs parse as XML (`xml.dom.minidom`); the ASCII flow is plain text | n/a — bundle-internal |
| 21 · Binding decisions of this phase have ADRs | pass | none binding — [ADRs raised](./phase.md#adrs-raised) | n/a — bundle-internal |
| 22 · Summary links plan, spec, seeds | pass | this file | n/a — bundle-internal |
| 23 · `index.md` lists every file | pass | [index](../index.md) | n/a — bundle-internal |
| noticed-1 | data links carry a `methods` list, calls `from` / `to` | not relevant, because the plan and the scenarios use `methods`, `from` and `to` | plan 3.2 | — |
| noticed-2 | `chains` has no entry for `PricingEngine.Price`, so `marks` gives nothing today | not relevant, because that is today's behaviour that R-3 changes; with no `method_chains` it is the expected fallback result (R-3: An older file) | [R-3](./specification.md) | — |

**Traceability**

| Source | Scenario(s) | Test(s) |
|---|---|---|
| log.md 07:18 "list the service contracts of every component" | R-2: The full list, A search | T-2 |
| log.md 07:18 "drop the Operations section" | R-2: The full list ("no section is called Operations") | T-2 |
| log.md 07:18 "option B" | R-1: Every method of the fixture has a chain, Edges of the walk | T-1 |
| log.md 07:18 "highlights the components relating to it, consuming it" | R-4: The consumers of an Engine, More than one consumer, No consumer | T-4 |
| ADR `2026-12-16.chain_for_every_contract_method` (placeholder) | R-1, R-3: A trace from an Engine method | T-1, T-3 |
| ADR `2026-12-16.method_chains_key` (placeholder) | R-1: chains does not change; R-3: An older file | T-1, T-3 |
| Standing `additive_components_format`, `format_changes_stay_additive` | R-1: chains does not change | T-1 |
| Standing `contract_method_record` (overloads separate) | R-1 (one key), R-2 (two rows, one key) | T-1, T-2 |
| Standing `view_logic_tested_with_node` | R-2 – R-4 are pure functions run by node | T-2 – T-4 |
| Standing `taxonomy_pluggable` | R-2 groups by `data.roles` (unclassified last) | T-2 |
| 03-A1 (fallback) | R-3: An older file | T-3 |
| Lesson `viewer_or_taxonomy_change_makes_the_sample_stale` | R-5: The sample | T-5 |

Every requirement, decision and ADR above has a scenario, and every scenario has a test. No specification item lacks a source.

Claims

- K-1 (row 2) · `"chains": chains` in `build`'s return · `grep -n` → confirmed (run 1)
- K-2 (row 6) · `Layout.marks` reads `data.chains[op]` · `layout.js:47–52` → confirmed (run 1)
- K-3 (row 6) · search rule at `app.js:237` → confirmed (run 1)
- K-4 (row 6) · `list()` binds four selectors · `app.js:247–250` → confirmed (run 1)
- K-5 (row 6) · `reset()` at `app.js:120` → confirmed (run 1)
- K-6 (row 6) · `index.html:28` aria-label, `:42` legend → confirmed (run 1)
- K-7 (row 6) · `render_view.py` docstring → confirmed (run 1)
- K-8 (row 19) · fixture contract facts (18 entries, 17 names, ShowcaseEngine 7, MarkerEngine 0, Odd unclassified) → confirmed (run 1)
- K-9 (row 19) · fixture consumers → confirmed (run 1)
- K-10 (row 19) · operations ⊂ contract → confirmed (run 1)
- K-11 (row 19) · sample 37 names; SeatingEngine.Assign calls; PricingEngine calls nothing → confirmed (run 1)
- K-12 (row 19) · `VenueAccess.Get` tables → confirmed (run 1)
- K-13 (rows 2, 12) · 93 tests pass → confirmed (run 1)
