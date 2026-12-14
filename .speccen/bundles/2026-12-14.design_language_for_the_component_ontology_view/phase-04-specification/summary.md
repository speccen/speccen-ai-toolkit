---
type: Summary
phase: "04 — Specification"
status: COMPLETE
phase_file: ./phase.md
description: Five-phase plan, 9 requirements, 10 tests at level light; specification assembled and rendered; intent seeds frozen
---

# Phase 04 Summary — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** interview 04/1 – 04/6 answered under delegation (DD-15 – DD-20). The plan has five implementation phases, the Test Plan has 10 rows, and there are 9 requirements with scenarios. The specification is assembled and rendered headless, and both intent seeds are written.

**Outcome:** validated role styles in the taxonomy feed an additive `role_styles` key. Pure functions in `layout.js` turn them into coloured boxes, cylinder tables, a Roles legend and a coloured minimap → [full detail](./phase.md#implementation-plan)

**Specification (the complete, assembled spec — intent + requirements/scenarios):**
- [specification.html](./specification.html) — full, authoritative (reduced view: [specification.md](./specification.md))

**Stakeholder seeds (intent — expansion seeds, not for verbatim external sharing):**
- Executive → [doc-executive.md](./doc-executive.md)
- Business → [doc-business.md](./doc-business.md)

**ADRs raised in this phase:** none → [table](./phase.md#adrs-raised)

**Open items carried forward:** the four `MATERIAL — unconfirmed` decisions (DD-9 – DD-12) and seven binding placeholder ADRs → review round → [detail](./phase.md#open-items)

**Delegated decisions:** 6 in this phase ([DD-15 – DD-20](../delegated-decisions.md#dd-15)), total 20.

<a id="delegate-gate-check"></a>
## Delegate gate check

Verifier run 1: 12 confirmed, 0 slip, 0 wrong.

Self-check: done — 3 corrections (ClientApi `owns_operations` set to false with its source; "6 styled roles present" → "the 7 styled roles"; "8 fills" → "7 role fills").

| Item | Result | Evidence | Verified |
|---|---|---|---|
| Extensions in the table | pass | no `.speccen/extensions/`; [Extensions](./phase.md#extensions) | n/a — bundle-internal |
| Proposed changes list every file with its change type | pass | Proposed Changes Summary (12 rows; data stores: none) | confirmed (run 1) |
| Target-state ASCII flow, linked to Phase 02 | pass | Target-State Execution Flow + link `../phase-02-code-analysis/phase.md#code-analysis` | n/a — bundle-internal |
| Strategy evaluation | pass | custom properties vs per-role CSS classes | n/a — bundle-internal |
| Phases numbered and sequenced | pass | Phases 1–5 | n/a — bundle-internal |
| Checklist items specific and traceable | pass | each item names a file, function or line; anchors checked by the verifier | confirmed (run 1) |
| Each phase ends with Build and Validate | pass | 1.4, 2.2, 3.3, 4.4, 5.3 | n/a — bundle-internal |
| Every phase has a Why with a source | pass | Phase 1 DD-14; Phase 2 DD-13, DD-9, DD-8; Phase 3 DD-4, DD-10, DD-11, DD-15; Phase 4 log.md 14:02/14:03, DD-12, DD-16 – DD-18; Phase 5 Phase 02 Test conventions, P02-7 | n/a — bundle-internal |
| Risk mitigation populated | pass | 6 rows | n/a — bundle-internal |
| Test Plan exact table, behaviours, Not covered, coverage intent | pass | [test-plan](./phase.md#test-plan), [not-covered](./phase.md#not-covered) | n/a — bundle-internal |
| Classes: every R has proof; safety-net has Retire when; no proof-2/3 | pass | R-1 – R-9 ↔ T-2 – T-10; T-1 Retire when "merged to main" | n/a — bundle-internal |
| Seams as `[seam]` items in the first phase | pass | 1.2 (two `[seam]` items) | n/a — bundle-internal |
| `test_register.py plan` exits 0 | pass | run at 14:21: output `ok`, exit 0 | n/a — bundle-internal |
| Intent seeds written, `expandable: true`, STE, no TCO | pass | `doc-executive.md`, `doc-business.md` | n/a — bundle-internal |
| Deviations protocol stated | pass | Deviations Protocol | n/a — bundle-internal |
| specification.html assembled, STE, layered; .md extracted | pass | L1 pipeline, L2 file table, L3 colours; `specification.md` has 9 `Requirement R-` headings | n/a — bundle-internal |
| Requirements & scenarios cover errors and edges | pass | R-1 wrong forms and markup; R-2, R-4, R-6 no-style edges; R-4 unclassified | n/a — bundle-internal |
| Specification diagrams render | pass | headless Chrome screenshot (scratchpad `spec.png`): both SVG figures drawn | n/a — bundle-internal |
| Binding decisions of this phase have ADRs | pass | none binding (04/1 – 04/6 all local); [adrs-raised](./phase.md#adrs-raised) one `none` row | n/a — bundle-internal |
| Summary links plan, spec, seeds | pass | this file | n/a — bundle-internal |
| index.md lists every file | pass | regenerated after this file | n/a — bundle-internal |
| noticed-1 | `make_sample.build(out)` takes an output path (`make_sample.py:38`) | not relevant: the plan runs the script as a whole (5.2); the tests already call `build(tmp)` | verifier run 1 | — |
| noticed-2 | `Odd` is in `fixtures/components/src/Data/Entities.cs:40`, file-scoped namespace `Fixture.Data` | not relevant: it confirms the full name `Fixture.Data.Odd` that T-4 uses | verifier run 1 | — |

### Traceability

| Source | Scenario(s) | Tests |
|---|---|---|
| log.md 14:02 — "specifically for the components a typical color coding is used, could be seen as some kind of design language" | R-4 Styled role, Dark fill; R-6 Default taxonomy | T-5, T-7, T-9 |
| log.md 14:03 — the legend image (eight items, colours, Schema cylinder) | R-3 all; R-5 Any taxonomy | T-4, T-6 |
| DD-4 / ADR `legend_items_in_the_design_language` | R-3, R-5 | T-4, T-6 |
| DD-7 / ADR `style_is_optional` | R-2 No styles; R-4 No style; R-6 No styles | T-3, T-5, T-7 |
| DD-8 / ADR `format_changes_stay_additive` | R-2 Additive | T-3 |
| DD-9 / ADR `role_style_in_taxonomy` | R-1 A valid style loads; R-2 Default taxonomy | T-2, T-3 |
| DD-10 / ADR `client_api_role` | R-3 Controllers are Client APIs, Functions stay Client | T-4, T-10 |
| DD-11 / ADR `generic_role` | R-3 Generic by classification | T-4 |
| DD-12 | R-5 | T-6 |
| DD-13 / ADR `style_values_validated` | R-1 A wrong style stops the run, Markup cannot pass; R-8 | T-2, T-9 |
| DD-16 | R-4 Dark fill | T-5 |
| DD-17 | R-6 | T-7, T-9 |
| DD-18 | R-7 | T-8 |
| Phase 02 P02-7 (sample), DD-19 | R-9 | T-10 |
| standing `view_logic_tested_with_node` | R-4 – R-7 (pure functions run in `node`) | T-5 – T-8 |
| plan Phase 4 (layout unchanged) | — (Safety-net) | T-1 |

Every requirement has a `proof-1` row. There is no `proof-2` or `proof-3` row. The `safety-net` row T-1 has a Retire when condition. No specification item lacks a source.

Claims

- K-1 (row 6) · Client `owns_operations` false · `idesign.json:17` → confirmed
- K-2 (row 6) · old role list pinned · `test_components_ontology.py:92`, `:260` → confirmed
- K-3 (row 6) · `Minimap.draw(pos, sizes, bounds, sel)` · `minimap.js:8` → confirmed
- K-4 (row 6) · `mini.draw(...)` in `remark` · `app.js:116` → confirmed
- K-5 (row 6) · line legend block · `index.html:31-32` → confirmed
- K-6 (row 6) · `import re` in `component_model.py` → confirmed
- K-7 (row 6) · `"may_call"` entry in `build`'s dict · `component_model.py:578` → confirmed
- K-8 (row 6) · `rect`, texts at y 19 and 35 · `draw.js:29-31` → confirmed
- K-9 (row 6) · `Layout` exports · `layout.js:53` → confirmed
- K-10 (row 6) · `Fixture.Data.Odd` in the fixture → confirmed
- K-11 (row 6) · node harness uses core, model, layout only · test line 431 → confirmed
- K-12 (row 2) · `make_sample.py` has `build(` → confirmed
