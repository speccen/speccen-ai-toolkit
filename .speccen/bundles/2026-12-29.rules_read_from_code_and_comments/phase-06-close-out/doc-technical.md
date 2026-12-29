---
type: Doc
audience: technical
expandable: true
status: COMPLETE
description: A new layer with one shared module, two scripts and a skill; seven known limits
---

# Rules read from code and comments — Technical Documentation (seed)

## Files Created
| File | Description |
|---|---|
| `skills/arch/proof.py` | A proof: a file and a text in it. Finds the line at each build. Knows nothing about rules, so later skills can use it |
| `skills/arch/arch-ontology-rules-reading/SKILL.md` | The method for the agent: subjects, reading, the file format, the strict second check, the report, issues only after a go |
| `skills/arch/arch-ontology-rules-reading/scripts/build_rules.py` | Checks `rules.txt` and writes the layer and the index |
| `skills/arch/arch-ontology-rules-reading/scripts/render_rules.py` | `rules.md` and `view.html` |
| `tests/arch-ontology/test_rules_reading.py` | T-1 to T-8 |
| `examples/components-behaviour-ontology/rules.txt` | What an agent writes, for the invented application |
| `examples/components-behaviour-ontology/ontology/rules/harbour_events/` | The built layer of the example (`rules.txt`, `rules.json`, `rules.md`, `view.html`) |

## Files Modified
| File | Changes |
|---|---|
| `skills/arch/ontology_index.py`, `skills/arch/ontology_links.py` | One more layer; the anchor key `d=` for a difference |
| `skills/arch/arch-ontology-components-domain/scripts/render_domain_view.py`, `skills/arch/arch-ontology-components-behaviour/scripts/render_behaviour_view.py` | The name "Rules" under "Other layers" |
| `skills/arch/render_start_page.py`, `skills/arch/start-page/start.js`, `skills/arch/start-page/start.css` | The layer, an id in a search item, the list of differences with a filter |
| `skills/arch/rule-model.md` | The new layer does not use the shared rule record |
| `skills/sdd/sdd-governing-workflow/SKILL.md`, `references/system-ontology.md`, `references/durable-store.md` | How a phase reads the layer |
| `scripts/guardrails.lock` | Generated again after the change of these texts |
| `README.md`, `ARCHITECTURE.md`, `examples/README.md` | The layer is described where the others are |
| `.github/workflows/arch-ontology.yml` | The tests also run after a change in the combined example |
| `examples/components-ontology/src/Access/BookingAccess.cs` | One wrong comment, on purpose, at the end of an existing line |
| `examples/components-behaviour-ontology/make_sample.py`, `examples/components-behaviour-ontology/ontology/index.md`, the domain and behaviour `view.html` | The example with five layers |
| `tests/arch-ontology/test_ontology_navigation.py` | Five views; a link into the source has an existing line |

## Files Deleted
| File | Reason |
|---|---|
| — | None |

## Data Stores Changed
None.

## Deviations from Plan
- [Deviation 1](../phase-05-implementation/phase.md#deviations): a test of another layer changed, because the example has one more view.

## Learnings & Pitfalls (this feature)
- A proof with a text finds its line after most changes. It does not see each change of the meaning. End the text after a number: `MaxSeats = 5;`.
- The script does not find a configuration value with fewer than 8 characters, or with only letters. The agent is the only check for these.
- `#L12` in a link works on GitHub and not on each other git website. The pages also show `path:line` as text.

## Results (if measured)
| Metric | Before | After | Improvement |
|---|---|---|---|
| Build time with about 28,000 files and 500 rules | no such layer | 1 to 4.4 seconds (Phase 07) | — |
