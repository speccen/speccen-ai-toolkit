---
type: Phase
phase: "05 — Implementation"
status: COMPLETE
description: Implementation of the service contract, signatures, pages and the restructured components viewer
---

<a id="phase-top"></a>
# service contract and navigation for the component ontology view — Implementation

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied |
|---|---|---|
| none | — | `.speccen/extensions/` does not exist |

## Project Conventions Re-Confirmation (Phase 05)

No `.claude/` folder and no `CLAUDE.md`. `.github/SECURITY.md` re-read: names from a scanned
codebase stay text in the view (prompt-injection scope). `.github/workflows/arch-ontology.yml`:
`python -I -m unittest discover -s tests/arch-ontology` and `node --check` on both viewers' modules.
Standing decisions: no new dependency, standard library only, deterministic output, provenance on
every fact.

Plan confirmed by the delegate — 2026-12-13. Base: `0c0153b` (code unchanged since `95614a0`);
baseline suite: 72 tests OK.

<a id="implementation-summary"></a>
## Implementation Summary

| Plan phase | Commit | What was done |
|---|---|---|
| 1 Fixture, seams, failing tests | `e7bbd31` | `ShowcaseEngine.cs`, `LooseEngine.cs`, `MarkerEngine.cs`; model and viewer seams; T-1 – T-11 written by the test writer unit and seen red on assertions |
| 2 Scanner | `d3311c6` | bodyless interface and abstract members; `params()` with modifier, default, nullable, arrays and tuples (string contents read from the comment-free text); method generics |
| 3 Contract and signatures | `d3311c6` | `signature()`, `contract()`, `contract_link()` in `component_model.build`; `contract` per component, `signature`/`contract` on operations, `signature` on calls, `counts.contract_methods` |
| 4 Pages | `d3311c6` | `## Service contract` on each component page, `- Signature:` / `- Contract:` per operation, `Contract` column in `summary.md` |
| 5 Viewer | `d3311c6` | new `core.js`, `layout.js` (pure), `minimap.js`; `draw.js` and `app.js` rewritten on one state object; level toggle stored per codebase (default Contract), refit on level change; minimap, zoom percentage, double-click zoom, `+`/`-`/`0`, sidebar toggle, remembered theme, names only below zoom 0.45; contract and signatures in the panels; trace marks reached method rows |
| 6 Documents and sample | `d3311c6` | `SKILL.md`, `README.md`, `references/system-ontology.md`; sample regenerated (37 contract methods) |
| 7 Validation | `d3311c6` | 83 tests OK; `node --check` on both viewers; headless Chrome render of the sample at Names, Contract and Signatures with `#o=BookingManager.Book`: no script error, minimap 34 boxes, 13 method rows marked at the detailed levels |

<a id="deviations"></a>
## Deviations

### Deviation 1 — 2026-12-13

|     | Info |
| --- | --- |
| **Plan item** | 1.4 "the earlier tests pass, T-1 – T-10 fail on assertions, T-11 fails or is skipped only for a missing `node`" |
| **What happened** | The `index.html` seam changes the rendered page, so the earlier sample check `DocumentTests.test_documents_and_sample` (code-layer T-14) is red until the sample is regenerated in plan Phase 6. The item also names T-11 where it means T-9 and T-10 (the Node tests); T-11 fails on an assertion. |
| **Why of the phase** | Holds — the Proof tests exist and fail before the behaviour. |
| **Changes a scenario, contract or scope?** | No. |
| **Decision** | APPROVED (delegated) — the earlier sample check stays red until plan Phase 6 regenerates the sample, then must pass; the 1.4 wording is read as "T-9 and T-10 skip only without `node`". [DD-22](../delegated-decisions.md#dd-22) |

<a id="adrs-raised"></a>
## ADRs raised in this phase

| ADR | Status | Reach | Decision |
|---|---|---|---|
| — | — | — | none |

<a id="test-runs"></a>
## Test runs

| ID | Check | Result | Commit | Evidence |
|---|---|---|---|---|
| T-1 | red-first | red | e7bbd31 | assertion: `[] != ['Book', 'Cancel']` (IBookingManager has no methods) |
| T-2 | red-first | red | e7bbd31 | assertion: `params string[] tags` → type `params string`, no modifier |
| T-3 | red-first | red | e7bbd31 | assertion: BookingManager contract `[]` |
| T-4 | red-first | red | e7bbd31 | assertion: Cancel signature text `None` |
| T-5 | red-first | red | e7bbd31 | assertion: operation `signature` `None` |
| T-6 | red-first | red | e7bbd31 | assertion: `0 not greater than 0` contract methods |
| T-7 | red-first | red | e7bbd31 | assertion: no `## Service contract` in BookingManager.md |
| T-8 | red-first | red | e7bbd31 | assertion: no `Task Cancel(int bookingId)` in the embedded contract |
| T-9 | red-first | red | e7bbd31 | assertion (node): `(None, None) != (210, 46)` at Names |
| T-10 | red-first | red | e7bbd31 | assertion (node): marks.methods `[]` |
| T-11 | red-first | red | e7bbd31 | assertion: SKILL.md has no "service contract" |
| T-1 | green | pass | d3311c6 | `ContractTests.test_interface_members_are_scanned` ok; full suite 83 tests OK |
| T-2 | green | pass | d3311c6 | `ContractTests.test_parameters_are_parsed_in_full` ok; full suite 83 tests OK |
| T-3 | green | pass | d3311c6 | `ContractTests.test_contract_rule` ok; full suite 83 tests OK |
| T-4 | green | pass | d3311c6 | `ContractTests.test_signature_record` ok; full suite 83 tests OK |
| T-5 | green | pass | d3311c6 | `ContractTests.test_operations_and_calls_carry_the_signature` ok; full suite 83 tests OK |
| T-6 | green | pass | d3311c6 | `ContractTests.test_format_change_is_additive` ok; full suite 83 tests OK |
| T-7 | green | pass | d3311c6 | `ContractTests.test_pages_show_the_contract` ok; full suite 83 tests OK |
| T-8 | green | pass | d3311c6 | `ContractTests.test_view_page` ok; full suite 83 tests OK |
| T-9 | green | pass | d3311c6 | `ContractTests.test_layout_sizes_per_level` ok; full suite 83 tests OK |
| T-10 | green | pass | d3311c6 | `ContractTests.test_trace_marks_and_minimap_bounds` ok; full suite 83 tests OK |
| T-11 | green | pass | d3311c6 | `ContractTests.test_documents_and_sample` ok; full suite 83 tests OK |

<a id="open-items"></a>
## Open Items

None.

<a id="outcome"></a>
## Outcome

Every plan item done; T-1 – T-11 seen red at `e7bbd31` and green at `d3311c6`; the register shows no divergence at level light. One deviation, approved under delegation (DD-22).
