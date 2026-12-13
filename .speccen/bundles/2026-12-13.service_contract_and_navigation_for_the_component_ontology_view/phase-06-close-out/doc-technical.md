---
type: Doc
audience: technical
expandable: true
status: COMPLETE
description: Scanner reads interface members and full parameters; the model records a service contract and signatures under format /1; pages and a restructured components viewer show them with three detail levels and a minimap
---

# service contract and navigation for the component ontology view — Technical Documentation (seed)

## Files Created
| File | Description |
|---|---|
| `skills/arch/arch-ontology-components/viewer/core.js` | Helpers: escape, SVG builder, clamp, `localStorage` per codebase. |
| `skills/arch/arch-ontology-components/viewer/layout.js` | Pure layout: box rows and sizes per level, positions, cut text, trace marks. No DOM. Tested in Node. |
| `skills/arch/arch-ontology-components/viewer/minimap.js` | Overview map. Adapted from the data-store viewer. |
| `tests/arch-ontology/fixtures/components/src/Engines/ShowcaseEngine.cs` | Edge cases: `params`, `out`, `ref`, default, tuple, generic method, overloads, base interface, `IDisposable`. |
| `tests/arch-ontology/fixtures/components/src/Engines/LooseEngine.cs` | A component with no interface. |
| `tests/arch-ontology/fixtures/components/src/Engines/MarkerEngine.cs` | A component with an empty interface. |

## Files Modified
| File | Changes |
|---|---|
| `skills/arch/arch-ontology-components/scripts/scan_csharp.py` | Records bodyless interface and abstract members. `params()` gives `modifier`, `default`, `nullable`, and keeps `[]` and tuples. Method `generics`. |
| `skills/arch/arch-ontology-components/scripts/component_model.py` | `signature()`, `contract()`, `contract_link()`. `contract` per component; `signature` and `contract` on operations; `signature` on calls; `counts.contract_methods`. Service contract section on component pages; Contract column in the summary. |
| `skills/arch/arch-ontology-components/scripts/render_view.py` | Inlines six modules: core, model, layout, draw, minimap, app. |
| `skills/arch/arch-ontology-components/viewer/index.html` | Level buttons, sidebar toggle, zoom percentage, minimap host. |
| `skills/arch/arch-ontology-components/viewer/draw.js` | Content-sized boxes with method rows and tooltips; name-only label below zoom 0.45. |
| `skills/arch/arch-ontology-components/viewer/app.js` | One state object; levels; zoom and pan; minimap; keys; sidebar; theme; contract and signatures in the panels; trace marks method rows. |
| `skills/arch/arch-ontology-components/viewer/viewer.css` | Styles for the new controls, rows and minimap. |
| `skills/arch/arch-ontology-components/SKILL.md` | Describes the contract, the signature object, the levels and the minimap. |
| `skills/sdd/sdd-governing-workflow/references/system-ontology.md` | A component page holds its service contract. |
| `README.md` | The components row names the contract, the levels and the minimap. |
| `tests/arch-ontology/test_components_ontology.py` | `ContractTests`: T-1 – T-11. |
| `examples/components-ontology/ontology/components/harbour_events/**` | Regenerated sample: 37 contract methods. |

## Files Deleted
| File | Reason |
|---|---|
| — | None. |

## Data Stores Changed
- None.

## Deviations from Plan
- [Deviation 1](../phase-05-implementation/phase.md#deviations): the view seam made the committed sample stale until plan Phase 6. Approved under delegation (DD-22). No scenario changed.

## Learnings & Pitfalls (this feature)
- The first components bundle shipped with all 14 sample interfaces empty. Nobody saw it, because the view showed only Manager operations. Check the sample for empty collections.
- A seam in an HTML template changes the rendered sample at once. The sample check then stays red until the sample is regenerated.
- Read parameter text from the comment-free source, but split it on the string-blanked text. Otherwise a comma inside a default string splits the parameter.
- Operations already had a `returns` list. A new `returns` key would change its meaning, so the signature is one nested object.
- The headless render found that a level change must refit the view. Unit tests did not find it.

## Results (if measured)
| Metric | Before | After | Improvement |
|---|---|---|---|
| Interface methods recorded (sample) | 0 | 37 contract methods | all 14 interfaces read |
| `BookingManager.Cancel` in the view | "takes none · returns none" | `Task Cancel(long bookingId)` | full signature |
| Tests in `tests/arch-ontology` | 72 | 83 | +11 Proof tests |
| Detail levels in the components view | 1 | 3 | Names, Contract, Signatures |
