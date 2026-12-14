---
type: Doc
audience: technical
expandable: true
status: COMPLETE
description: Taxonomy role styles, an additive role_styles key, ClientApi and Generic roles, and a coloured component view with blue table boxes, legend and minimap
---

# Design language for the component ontology view — Technical Documentation (seed)

## Files Created
| File | Description |
|---|---|
| `tests/arch-ontology/fixtures/components/layout_snapshot.json` | The sizes and positions of the fixture layout at three levels, taken from the unchanged code. Safety-net T-1 compares with it. |

## Files Modified
| File | Changes |
|---|---|
| `skills/arch/arch-ontology-components/scripts/component_model.py` | `STYLE_KEYS`, `HEX`. `load_taxonomy` validates an optional role `style` (only `fill`, exactly `#RRGGBB`, `fullmatch`). `build` writes `role_styles`. |
| `skills/arch/arch-ontology-components/taxonomies/idesign.json` | New role `ClientApi` (first; `Controller`, `Endpoint`). New role `Generic` (last; no rule). `Client` keeps `Function` and `Clients/`. A fill on all seven roles. `may_call` allows `Generic`. |
| `skills/arch/arch-ontology-components/viewer/layout.js` | `DATA_FILL`, `ink` (WCAG contrast: black or white), `look`, `legend`. |
| `skills/arch/arch-ontology-components/viewer/draw.js` | `render(…, data)`. Groups with a fill set `--role-fill` and `--role-ink`; tables keep their `rect`. |
| `skills/arch/arch-ontology-components/viewer/minimap.js` | `draw(…, looks)` fills each rectangle. The selected box keeps the accent colour. |
| `skills/arch/arch-ontology-components/viewer/app.js` | Computes the looks per rebuild. Builds the Roles legend with DOM nodes. |
| `skills/arch/arch-ontology-components/viewer/index.html` | A Roles block (`#role-legend`) above the line legend. |
| `skills/arch/arch-ontology-components/viewer/viewer.css` | Rules for `.node.styled`, `.node.table rect` (data colour), `.swatch`. |
| `skills/arch/arch-ontology-components/SKILL.md` | Describes the role colours in the view, tables as boxes in `#4472C4`, `role_styles`, the taxonomy `style` and the default colours and roles. |
| `README.md` | The components row says "in the role colours". |
| `tests/arch-ontology/test_components_ontology.py` | T-1 – T-10, the helpers `layout_of` and `run_dom`. Lines 92 and 260 expect the new role list (DD-19). |
| `examples/components-ontology/ontology/components/harbour_events/` (`components.json`, `summary.md`, `view.html`, `components/BookingsController.md`, `components/EventsController.md`) | Rebuilt with `make_sample.py`. The controllers are now ClientApi. |

## Files Deleted
| File | Reason |
|---|---|
| — | None. |

## Data Stores Changed
| Data store | Tables | Ontology |
|---|---|---|
| — | — | None. |

## Deviations from Plan
- [Deviation 1](../phase-05-implementation/phase.md#deviations) — the committed sample was stale between the seams and plan step 5.2. Approved: plan step 5.2 rebuilds the sample.
- [Deviation 2](../phase-05-implementation/phase.md#deviations) — `Draw.render` takes the model as a sixth argument. The selected minimap box keeps the accent colour. Approved as an implementation detail.
- [Deviation 3](../phase-05-implementation/phase.md#deviations) — `HEX.fullmatch` replaces `^…$`, because `$` accepts a trailing newline. Approved as a stricter form of DD-13.

## Learnings & Pitfalls (this feature)
- The committed components sample inlines the viewer and uses the default taxonomy. Every viewer or taxonomy change makes the sample stale until `make_sample.py` runs.
- In Python, `$` matches before a final newline. Validate a value with `fullmatch`, not with `^…$` and `match`.
- A fake DOM (plain objects with `setAttribute`, `appendChild` and `style`) lets `node` test `draw.js` and `minimap.js` with no browser.
- The order of the taxonomy roles is the order of classification and also the order of the columns. ClientApi must come before Client, because the sample's controllers are in `Clients/`.

## Results (if measured)
| Metric | Before | After | Improvement |
|---|---|---|---|
| arch-ontology tests | 83 | 93 | +10 (T-1 – T-10) |
| Default roles | 5 | 7 | ClientApi, Generic |
| Styled roles in the sample view | 0 | 7 + tables | every box shows its role colour |
| Layout (T-1) | snapshot | equal | unchanged |
