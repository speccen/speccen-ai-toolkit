---
type: Doc
audience: technical
expandable: true
status: COMPLETE
description: Sequence diagrams — flow facts, model, drawing, configuration values, line endings
---


# Operation sequence diagrams — Technical Documentation (seed)

## Files Created
| File | Description |
|---|---|
| `…-behaviour/scripts/scan_flow.py` | Finds the steps of a method: calls, stops, `catch` clauses, events. |
| `…-behaviour/scripts/render_sequence.py` | Draws the steps as SVG. It uses no script. |
| `skills/arch/config_values.py` | Knows each form of a configuration value. Replaces it, and checks each output. |
| `tests/arch-ontology/test_sequence_diagrams.py` | The 17 planned tests. |
| `tests/arch-ontology/fixtures/sequence-diagrams/before.json` | The earlier rules of the sample. A test compares them. |

## Files Modified
| File | Changes |
|---|---|
| `skills/arch/csharp_path.py` | Two public methods: where a statement leaves, and what repeats. |
| `…-behaviour/scripts/` (`scan_behaviour.py`, `behaviour_model.py`, `render_behaviour_view.py`, `inspect_behaviour.py`) | The key `flows`. The diagram in the view. A limit for the step tree. |
| The commands of the components and domain layers | Configuration values. |
| The page writers of all four layers | LF on each computer. |
| Three `SKILL.md` files, `README.md`, `ARCHITECTURE.md`, `examples/README.md`, `system-ontology.md` | The diagram, its limits, the new behaviour for configuration values. |
| Five earlier tests | They expect the fixed word now, not exit code 4 → [Deviation 3](../phase-05-implementation/phase.md#deviations). |
| `examples/` | An operation that shows each kind of step. All four ontologies made again. |

## Files Deleted
| File | Reason |
|---|---|
| — | None. |

## Data Stores Changed
- None.

## Deviations from Plan
- Four, all local → [Deviations](../phase-05-implementation/phase.md#deviations).

## Learnings & Pitfalls (this feature)
- The place of a stop is the end of its statement. A call in a `return` runs before the method ends.
- Do not leave out a call because its target is not certain. Show it and say why.
- Use one function for the replacement and for the check. Two lists of forms become different.
- Write a table of ordinary forms of code first. Three reviews found missing forms one by one; one table found the rest.

## Results (if measured)
| Metric | Before | After | Improvement |
|---|---|---|---|
| Diagrams in the behaviour view | 0 | one for each operation with a step | — |
| Real codebase of 2,710 files | no layer written | three layers written, no configuration value in a file | — |
| Scan time on that codebase | 108 s | 111 s | 3 s more |
| Steps of the approved drawing that the generated one has | 0 of 17 | 15 of 17 | the other two are an event from a list, and its handler |
| Planned tests | — | 17 of 17 pass | each was red first |
