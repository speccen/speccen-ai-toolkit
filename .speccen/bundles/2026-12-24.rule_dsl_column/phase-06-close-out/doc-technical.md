---
type: Doc
audience: technical
expandable: true
status: COMPLETE
description: The rule DSL column — a checker, a writer and a reader of C# statements; two columns in both rule layers
---

# Rule DSL column — Technical Documentation (seed)

## Files Created
| File | Description |
|---|---|
| `skills/arch/rule_dsl.py` | The checker. It accepts or refuses a DSL text. It has an own parser for a part of CEL and a command line. |
| `skills/arch/rule_dsl_text.py` | The writer. It makes the DSL text of each rule from the record, or it gives the reason why there is no text. |
| `skills/arch/csharp_path.py` | The reader of C# statements. It gives the conditions, loops and exits on the path to a statement. |
| `skills/arch/rule-dsl.md` | The reference: grammar, conversion table, limits, examples, how to run the checker. |
| `tests/arch-ontology/test_rule_dsl.py` | The tests T-1 to T-54. |
| `tests/arch-ontology/fixtures/rule-dsl/cel_verdicts.jsonl` | Recorded results of the official CEL parser. The tests compare the own checker with them. |

## Files Modified
| File | Changes |
|---|---|
| `skills/arch/rule_model.py`, `skills/arch/rule-model.md` | Five new kinds: `failure`, `transaction`, `permission`, `limit`, `correction`. The keys `dsl` and `dsl_gap`. |
| `skills/arch/arch-ontology-components-domain/scripts/` (`scan_domain.py`, `domain_model.py`, `render_domain_view.py`, `inspect_domain.py`) | More facts for the writer. The DSL text in the record, on the pages and in the view. |
| `skills/arch/arch-ontology-components-behaviour/scripts/` (`scan_behaviour.py`, `behaviour_model.py`, `render_behaviour_view.py`, `inspect_behaviour.py`) | The same for the behaviour layer. |
| `skills/arch/arch-ontology-components/scripts/scan_csharp.py` | A text in an attribute or a default value keeps its white space. |
| `skills/arch/arch-ontology-components-domain/SKILL.md`, `skills/arch/arch-ontology-components-behaviour/SKILL.md`, `skills/sdd/sdd-governing-workflow/references/system-ontology.md` | They name the two columns and the reference. |
| `README.md`, `ARCHITECTURE.md`, `examples/README.md` | They name the rule DSL. |
| `examples/components-domain-ontology/`, `examples/components-behaviour-ontology/` | Generated again: records, pages, summaries and views with two columns. |
| `tests/arch-ontology/test_ontology_navigation.py` | The planned change for the second column. |

## Files Deleted
| File | Reason |
|---|---|
| — | None. |

## Data Stores Changed
- None.

## Deviations from Plan
- There are five deviations. All are local. The delegate decided all of them → [Deviations 1 to 5](../phase-05-implementation/phase.md#deviations).
- Deviation 1: the writer uses the full path to a statement, not only a marker for `else if`.
- Deviations 2 and 3: stricter facts, after own searches found more wrong texts.
- Deviation 4: the writer also knows the properties of the base classes of a request.
- Deviation 5: one more sentence in the reference about `depends on`.

## Learnings & Pitfalls (this feature)
- A list of the forms that are not certain is never complete. List the forms that are certain, and refuse all others.
- A fact that is good enough for a record can be too weak for an exact text. Keep how certain it is next to the fact.
- Test the place of a statement, not only the statement. T-42 and T-46 put each form in each place. They found defects that single examples did not show.
- The text scanner is not a compiler. Each of the eight reviews found one more form of code. A rare form can still give a wrong text → [reviews](../phase-07-retrospective/summary.md).
- A comma, a lambda or an index can hide a condition that is before it.
- A test with a time limit can fail on a busy computer. T-41 did this two times in complete runs.

## Results (if measured)
| Metric | Before | After | Improvement |
|---|---|---|---|
| Example rules with a DSL text | 0 of 40 | 38 of 40 | the other 2 say why |
| Planned tests | — | 54 of 54 pass | each was red first |
| Mutants | — | 257 of 257 killed | — |
| Scan of a large codebase, both layers | 100 % | 107 to 108 % of the time | slower |
