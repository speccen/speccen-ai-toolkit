---
type: Doc
audience: technical
expandable: true
status: COMPLETE
description: Shared link helpers, state changes on behaviour steps, rewritten behaviour view and pages, domain anchors and back-links
---

# behaviour-ontology-navigation — Technical Documentation (seed)

## Files Created
| File | Description |
|---|---|
| `skills/arch/ontology_links.py` | Shared link helpers: `anchor`, `href` (percent-encoded), `view_targets` (only views that exist), `store_tables` (tables the data store holds) |
| `tests/arch-ontology/test_ontology_navigation.py` | T-1 … T-13 of this bundle |
| `tests/arch-ontology/fixtures/navigation/behaviour_before.json` | Safety-net snapshot of the fixture's behaviour rules and steps (T-1) |
| `tests/arch-ontology/fixtures/navigation/domain_before.json` | Safety-net snapshot of the fixture's domain rules (T-2) |

## Files Modified
| File | Changes |
|---|---|
| `skills/arch/arch-ontology-components-behaviour/scripts/behaviour_model.py` | `state_changes` on steps from domain transitions and reactions; explanation names state changes; pages link component, entity and anchor targets; `pages(model, targets=None)` |
| `skills/arch/arch-ontology-components-behaviour/scripts/render_behaviour_view.py` | Rewritten: operation index, legend and colour per kind, cards with links, state changes, entry checks, folded sources and defaults, rule rows with `r=` anchors and back-links |
| `skills/arch/arch-ontology-components-behaviour/scripts/inspect_behaviour.py` | `write_layer` passes view targets and the data store's tables |
| `skills/arch/arch-ontology-components-domain/scripts/render_domain_view.py` | Entities section (`e=`), `r=` anchors, Operations column linked to behaviour or components; `render(model, targets=None)` |
| `skills/arch/arch-ontology-components-domain/scripts/domain_model.py` | Entity pages: `<a id="r=…">` before each rule; operations link to behaviour pages when that layer exists |
| `skills/arch/arch-ontology-components-domain/scripts/inspect_domain.py` | `write_layer` passes view targets |
| `skills/arch/arch-ontology-components-behaviour/SKILL.md` | Links, state changes, run order note; layout lines |
| `skills/arch/arch-ontology-components-domain/SKILL.md` | Anchors, back-links, run order note; layout line |
| `skills/arch/rule-model.md` | Anchor paragraph (`r=`, `e=`) |
| `examples/components-behaviour-ontology/make_sample.py` | Writes the domain layer again after the behaviour layer |
| `examples/components-behaviour-ontology/ontology/**` | Regenerated |
| `examples/components-domain-ontology/ontology/**` | Regenerated |
| `tests/arch-ontology/test_domain_ontology.py` | One row selector follows the new `id` attribute |

## Files Deleted
| File | Reason |
|---|---|
| — | None |

## Data Stores Changed
| Data store | Tables | Ontology |
|---|---|---|
| — | — | None. `behaviour.json` gets one additive key (`state_changes` on steps). |

## Deviations from Plan
- [Deviation 1](../phase-05-implementation/phase.md#deviations) — a table links only when the data store holds it (T-11 found `core.Speakers`).
- [Deviation 2](../phase-05-implementation/phase.md#deviations) — T-4 and T-7 strengthened with their contrasting cases after a red-first pass; two selectors follow the new markup.

## Learnings & Pitfalls (this feature)
- A chain can name a table that the data store does not hold. A link checker over the generated sample finds such links. A unit test of one card does not.
- A test that checks only an absence passes before the behaviour exists. Pair it with the presence case.
- The domain view is written before the behaviour view. Its back-links appear only when the domain skill runs again.
- `qlmanage` renders in the system appearance only. Light mode was not checked by eye.

## Results (if measured)
| Metric | Before | After | Improvement |
|---|---|---|---|
| Links in the sample behaviour view | 5 (own sections) | 268; with the domain view, 318 links, all resolved by T-11 | navigable |
| Element anchors in the sample domain view | 0 | one per rule and per entity | linkable |
| Operations with no visible behaviour (sample) | 2 (`BookingManager.Cancel`, `EventManager.Publish`) | 0 — both show their state change | explained |
| Tests in `tests/arch-ontology` | 138 | 151 | +13 |
