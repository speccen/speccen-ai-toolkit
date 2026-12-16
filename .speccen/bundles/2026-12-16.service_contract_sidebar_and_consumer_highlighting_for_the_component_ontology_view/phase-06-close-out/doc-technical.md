---
type: Doc
audience: technical
expandable: true
status: COMPLETE
description: components.json gets method_chains; the viewer lists every contract, traces any method and marks a component's consumers; 5 new Proof tests
---

# Service contract sidebar and consumer highlighting for the component ontology view — Technical Documentation (seed)

## Files Created
| File | Description |
|---|---|
| — | None. |

## Files Modified
| File | Changes |
|---|---|
| `skills/arch/arch-ontology-components/scripts/component_model.py` | New helper `_chain()` holds the walk that `build()` had inline. `chains` uses it and does not change. New key `method_chains`: one chain per contract method and operation of every component, sorted by key. |
| `skills/arch/arch-ontology-components/scripts/render_view.py` | Docstring: the sidebar, a trace for any method, the consumer highlight. |
| `skills/arch/arch-ontology-components/viewer/model.js` | New `chainOf(data, key)`: reads `method_chains`, else `chains`. `trace` uses it. |
| `skills/arch/arch-ontology-components/viewer/layout.js` | `marks` uses `chainOf`. New pure functions `consumers`, `contractList`, `paneHtml`. |
| `skills/arch/arch-ontology-components/viewer/app.js` | The sidebar comes from `paneHtml`; the Operations section is gone. `trace` takes any method. `showComponent` marks the consumers and their edges. `remark` marks every overload row. |
| `skills/arch/arch-ontology-components/viewer/viewer.css` | Styles for component groups, method rows, matches and empty contracts. |
| `skills/arch/arch-ontology-components/viewer/index.html` | Side pane label, search label, legend text. |
| `skills/arch/arch-ontology-components/SKILL.md` | Documents the sidebar, the consumer highlight, `#o=` for any method, and `method_chains`. |
| `tests/arch-ontology/test_components_ontology.py` | New class `ContractSidebarTests`: T-1 – T-5. |
| `examples/components-ontology/ontology/components/harbour_events/components.json` | Regenerated: adds `method_chains` (37 keys). |
| `examples/components-ontology/ontology/components/harbour_events/view.html` | Regenerated with the new viewer. |

## Files Deleted
| File | Reason |
|---|---|
| — | None. |

## Data Stores Changed
- None. The change alters no database. The sample components ontology is regenerated (`make_sample.py`).

## Deviations from Plan
- [Deviation 1](../phase-05-implementation/phase.md#deviations): three stale-sample tests failed after the seams, not two. Approved (delegated): the sample rebuild in plan 5.2 fixes all three.
- [Deviation 2](../phase-05-implementation/phase.md#deviations): the first code used other `contractList` field names and a sans-serif row font. Approved (delegated): the code now follows the plan.

## Learnings & Pitfalls (this feature)
- A new key keeps the meaning of an old key. `chains` stays per operation; `method_chains` holds every method. The viewer falls back to `chains` for older files.
- Calls are recorded per method name. Two overloads therefore share one chain and one key.
- A click on a `<summary>` link with `preventDefault` does not open or close the group. The marker area opens and closes it.
- Count page elements inside their container. The inlined viewer source holds the same markup as template strings.
- Log times must come from the clock. Estimated times ran ahead of the commits in this run (see log.md 07:36).
- Count the tests that read the sample before the plan says how many fail after a viewer change.

## Results (if measured)
| Metric | Before | After | Improvement |
|---|---|---|---|
| Methods traceable in the sample | 9 operations | 37 methods | all contract methods |
| Components with methods in the sidebar | Managers only (operations) | 17 of 17 components listed, 37 method rows | every component |
| Tests in `tests/arch-ontology` | 93 | 98 | +5 Proof tests |
