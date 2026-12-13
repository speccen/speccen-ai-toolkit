---
type: Doc
audience: technical
expandable: true
status: COMPLETE
description: New skill arch-ontology-components (C# text scanner, pluggable taxonomy, components, operations, chains, models, data and API links with provenance, view) and a shared layer-aware ontology index
---

# code layer of the system ontology — Technical Documentation (seed)

## Files Created
| File | Description |
|---|---|
| `skills/arch/ontology_index.py` | The ontology index for every layer: `build_index`, `store_line`; both `arch-ontology-*` skills load it by path |
| `skills/arch/arch-ontology-components/SKILL.md` | The skill: rules, steps (run, classify the unresolved, report), layout, what is recorded, taxonomy file |
| `skills/arch/arch-ontology-components/taxonomies/idesign.json` | Default taxonomy: Client, Manager, Engine, ResourceAccess, Utility; `model_roles` Entity, Enumeration, Request, Response, Contract |
| `skills/arch/arch-ontology-components/scripts/scan_csharp.py` | C# text scanner: types, methods, return types, properties, attributes, records, enums, XML summaries, DI, EF Core mappings, `HttpClient`, AutoMapper maps, configuration keys |
| `skills/arch/arch-ontology-components/scripts/component_model.py` | Taxonomy loading and classification; components, operations, calls, chains, models, data, API, model and column links; provenance and certification; markdown pages |
| `skills/arch/arch-ontology-components/scripts/inspect_components.py` | CLI: scan, build, leak check, write the layer and the index (exit 0, 2, 4) |
| `skills/arch/arch-ontology-components/scripts/render_view.py`, `viewer/` (`index.html`, `viewer.css`, `model.js`, `draw.js`, `app.js`) | Self-contained `view.html`: role columns, tables, APIs; trace an operation; model panel; `#c=`, `#o=`, `#m=` links |
| `tests/arch-ontology/test_components_ontology.py` | T-1 – T-22 |
| `tests/arch-ontology/fixtures/components/` | Small C# fixture and its `schema.json` |
| `examples/components-ontology/` | Invented IDesign codebase (`src/`), `make_sample.py`, generated `ontology/` with both layers (17 components, 9 operations, 25 models) |

## Files Modified
| File | Changes |
|---|---|
| `skills/arch/arch-ontology-data-store/scripts/ontology_files.py` | `build_index` delegates to `ontology_index.py`; its own intro removed |
| `skills/arch/arch-ontology-data-store/SKILL.md` | Step 3: the store line comes from `ontology_index.py` |
| `skills/sdd/sdd-governing-workflow/SKILL.md` | System Ontology: two layers |
| `skills/sdd/sdd-governing-workflow/references/system-ontology.md` | Components layer: tree, provenance, reading order, limits, citing, staleness |
| `skills/sdd/sdd-governing-workflow/references/durable-store.md` | Store line counts data stores and codebases |
| `README.md`, `ARCHITECTURE.md`, `examples/README.md` | The new skill, the shared index, the sample |
| `.github/workflows/arch-ontology.yml` | Path `examples/components-ontology/**`; `node --check` on the new viewer |
| `examples/data-store-ontology/ontology/index.md` | Regenerated with the shared index |
| `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json` | Version bump by CI after the merge (26.1213.3), not by this work |

## Files Deleted
| File | Reason |
|---|---|
| — | None. |

## Data Stores Changed
- None.

## Deviations from Plan
- [Deviation 1](../phase-05-implementation/phase.md#deviations) — the Architect renamed the layer to *components*.
- [Deviation 2](../phase-05-implementation/phase.md#deviations) — the sample builds both layers, so table links resolve.
- [Deviation 3](../phase-05-implementation/phase.md#deviations) — four defects the sample exposed: calls on a `DbContext`, public methods after attributes, links to unmatched tables, the leak check on the database name.
- [Deviation 4](../phase-05-implementation/phase.md#deviations) — a component is a class with behaviour; data types are model candidates.
- [Deviation 5](../phase-05-implementation/phase.md#deviations) — models that share a short name use their full names (O-12).
- Amendment 1 (models) was a scope change by the Architect, specified in Phase 04 and built in Phase 05.

## Learnings & Pitfalls (this feature)
- The sample found four defects that the fixture tests did not find. Build a realistic sample with the skill's own code early.
- Recording the review found a decided rule (DD-29) that the code did not follow. Compare a decision's text with the build before you scribe it.
- A leak check can block a fact that another layer declares (the database name). Exclude only that part; keep the rest.
- Text scanning needs patterns that stay on one line where C# allows line breaks (attributes before a method).
- Quick Look does not run JavaScript. Use headless Chrome to check a view.

## Results (if measured)
| Metric | Before | After | Improvement |
|---|---|---|---|
| Ontology layers | 1 (data stores) | 2 (data stores, components) | +1 |
| Tests in `tests/arch-ontology` | 50 | 72 | +22 |
| Sample codebase mapped | — | 17 components, 9 operations, 25 models, 15 data links, 2 API links | new |
