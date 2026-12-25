---
type: Doc
audience: technical
expandable: true
status: COMPLETE
description: Failure and permission rules in the behaviour layer — scanner facts, rules, texts, pages
---


# Behaviour failure and permission rules — Technical Documentation (seed)

## Files Created
| File | Description |
|---|---|
| `tests/arch-ontology/test_failure_and_permission.py` | The 11 planned tests. |
| `tests/arch-ontology/fixtures/failure-permission/sample-before.json` | The earlier rules of the sample. A test compares them. |
| `examples/components-ontology/src/` (`Contracts/CateringContracts.cs`, `Access/CateringAccess.cs`, `Managers/CateringManager.cs`) | An invented component that shows each case. |

## Files Modified
| File | Changes |
|---|---|
| `…-behaviour/scripts/scan_behaviour.py` | Calls with `this.`. The use of a result. The content of a `catch` block. The authorization attributes. |
| `…-behaviour/scripts/behaviour_model.py` | The two kinds of rule and three kinds of lines under "Needs attention". |
| `…-behaviour/scripts/render_behaviour_view.py`, `inspect_behaviour.py`, `skills/arch/ontology_index.py` | Sections, colours and counts. |
| `skills/arch/rule_dsl_text.py` | The texts of both kinds, with their gaps. |
| `…-behaviour/SKILL.md`, `rule-model.md`, `rule-dsl.md`, `system-ontology.md`, `README.md`, `ARCHITECTURE.md`, `examples/README.md` | The two kinds and their limits. |
| `tests/arch-ontology/` (`test_components_ontology.py`, `test_ontology_navigation.py`, `test_rule_dsl.py`) | Four expectations → [Deviation 1](../phase-05-implementation/phase.md#deviations). |
| `examples/` | All four ontologies made again. |

## Files Deleted
| File | Reason |
|---|---|
| — | None. |

## Data Stores Changed
- None.

## Deviations from Plan
- One, local: four older expectations changed → [Deviation 1](../phase-05-implementation/phase.md#deviations).

## Learnings & Pitfalls (this feature)
- A scan that misses a writing style gives an empty result without a message. Test two styles of the same code.
- A name of a method is not one method. Examine overloads and second implementations for each new fact.
- A wrong "ignored" accuses correct code. Give no rule and say "cannot tell" when the form is not certain.

## Results (if measured)
| Metric | Before | After | Improvement |
|---|---|---|---|
| Kinds of rule in the behaviour layer | 5 | 7 | `failure`, `permission` |
| Rules in the sample | 17 | 31 | 14 on the new component; the 17 earlier rules did not change |
| Planned tests | — | 11 of 11 pass | each was red first |
