---
type: PullRequest
status: DRAFT
description: Operation sequence diagrams — finished; the scan draws each operation, and the last two reviews approve the change
---

# Operation sequence diagrams

## Outcome

**Finished.** The page `view.html` of the behaviour layer now shows a sequence diagram for each operation. The scan makes it from the C# code. The fourth review, of the whole change, approves it, and no HIGH finding is open.

The run needed three repairs. The project file allows two; the Architect lifted this limit for this run ("no limit on rounds").

| Item | Status |
|---|---|
| A sequence diagram for each operation with a step | built, without a script in the page |
| Lanes, calls in order, conditions, loops, stops, caught exceptions, events | built |
| Links from a step to its rules; an ignored fault in red; "no rule" at a check that no rule explains | built |
| Configuration values | the scans replace a value in the code by a fixed word; before, they refused the codebase. No value is written |
| Comparison with the approved drawing of an import | 15 of its 17 steps, in the same order. Missing: an event that the code takes from a list at run time, and its handler |
| Example | [harbour_events](https://github.com/speccen/speccen-ai-toolkit/tree/speccen/factory/2026-12-25.operation_sequence_diagrams/examples/components-behaviour-ontology/ontology/behaviour/harbour_events) |
| Tests | 17 of 17 planned tests pass, each was red first. One of them is a table of 56 ordinary forms of C#. The ontology suite has 246 tests, on Windows and with LF: 245 pass |
| Test that fails, also without this change | `test_layout_sizes_per_level`, on Windows |
| Another suite | `tests/sdd-implementation` has 5 errors on this computer; this change does not touch that skill |
| CI | did not run: the commits have `[skip ci]` |

## Decisions

The first three are **MATERIAL — unconfirmed**. The run took its own proposal.

| Decision | What was decided | Status |
|---|---|---|
| [[DD-3 \| Where the facts of the diagram are]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/decisions.md#dd-3) | `behaviour.json` gets one new key, `flows`. No key changes. | MATERIAL — unconfirmed |
| [[DD-4 \| Calls that have no call record]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/decisions.md#dd-4) | Such a call is a step without a rule, and "Needs attention" counts them. | MATERIAL — unconfirmed |
| [[DD-5 \| A configuration value in an output]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/decisions.md#dd-5) | A fixed word replaces the value. The last check of each file stays. | MATERIAL — unconfirmed |

<details><summary>The other delegated decisions</summary>

| Decision | Status |
|---|---|
| [[DD-1 \| When this step is done]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/decisions.md#dd-1) | DELEGATED |
| [[DD-2 \| Where the result of the comparison goes]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/decisions.md#dd-2) | DELEGATED |
| [[DD-6 \| How the diagram is drawn]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/decisions.md#dd-6) | DELEGATED |
| [[DD-7 \| Operations with many steps]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/decisions.md#dd-7) | DELEGATED |
| [[DD-8 \| Line endings of the pages]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/decisions.md#dd-8) | DELEGATED |
| [[DD-9 \| A call that has no certain target stays in the diagram]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/decisions.md#dd-9) | DELEGATED |
| [[DD-10 \| A stop comes after the calls in its own statement]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/decisions.md#dd-10) | DELEGATED |
| [[DD-11 \| One function knows the forms of a configuration value]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/decisions.md#dd-11) | DELEGATED |
| [[DD-12 \| Findings that stay as limits]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/decisions.md#dd-12) | DELEGATED |
| [[DD-13 \| The class that runs selects the method]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/decisions.md#dd-13) | DELEGATED |
| [[DD-14 \| F-2.2 counts as an open part of F-1.3, not as a finding that comes back]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/decisions.md#dd-14) | DELEGATED |
| [[DD-15 \| The fields of a base class count as fields of the class]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/decisions.md#dd-15) | DELEGATED |
| [[DD-16 \| A local function needs a body, and a type before its name]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/decisions.md#dd-16) | DELEGATED |
| [[DD-17 \| An abstract class opens the only class below it]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/decisions.md#dd-17) | DELEGATED |
| [[DD-18 \| Small findings are repaired after the approval]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/decisions.md#dd-18) | DELEGATED |

</details>

## Placeholder ADRs

Binding decisions: 4 · ADRs: 4 (decided 0, pending 4)

| ADR | Decision | Status |
|---|---|---|
| [[ADR 2026-12-25.operation_flow_facts \| Where are the facts of the diagram kept?]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/adrs/2026-12-25.operation_flow_facts.md) | DD-3 | PENDING |
| [[ADR 2026-12-25.flow_shows_calls_without_a_record \| Does the diagram show a call that the components layer does not record?]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/adrs/2026-12-25.flow_shows_calls_without_a_record.md) | DD-4 | PENDING |
| [[ADR 2026-12-25.configuration_values_left_out \| What happens when a text of the source is the same as a configuration value?]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/adrs/2026-12-25.configuration_values_left_out.md) | DD-5 | PENDING |
| [[ADR 2026-12-25.layer_files_have_lf \| Which line endings do the commands write?]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/adrs/2026-12-25.layer_files_have_lf.md) | DD-8 | PENDING |

## Fence records

| Record | Outcome |
|---|---|
| [[FR-1 \| view links to the owning layer]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/decisions.md#fr-1) | bypass — confirmed by the Architect |
| [[FR-2 \| configuration values never recorded]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/decisions.md#fr-2) | complies |
| [[FR-3 \| domain view rendered in python]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/decisions.md#fr-3) | complies |
| [[FR-4 \| format changes stay additive]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/decisions.md#fr-4) | does not cross |
| [[FR-5 \| domain scanner reuses text helpers]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/decisions.md#fr-5) | complies |
| [[FR-6 \| conversion never guesses]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/decisions.md#fr-6) | complies |
| [[FR-7 \| rules anchored on operations and call edges]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/decisions.md#fr-7) | does not cross |

## Retrospective

| Iteration | Findings | What changed after it |
|---|---|---|
| [[07/1 \| First review]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/phase-07-retrospective/retrospective-1.md) | 3 HIGH, 4 MEDIUM, 4 LOW | repair 1: T-9 to T-13; DD-9 to DD-12 |
| [[07/2 \| Second review]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/phase-07-retrospective/retrospective-2.md) | 2 HIGH, 2 MEDIUM, 2 LOW | repair 2: T-14 and T-15; DD-13 and DD-14 |
| [[07/3 \| Third review]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/phase-07-retrospective/retrospective-3.md) | 2 HIGH, 1 MEDIUM, 1 INFO | repair 3: T-16 and T-17; DD-15 to DD-17 |
| [[07/4 \| Fourth review, of the whole change]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/phase-07-retrospective/retrospective-4.md) | **approved**: 1 MEDIUM, 3 LOW, 1 INFO | small repairs, commit 1362357 |
| [[07/5 \| Fifth review, of that commit only]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/phase-07-retrospective/retrospective-5.md) | **approved**: 2 MEDIUM, 3 LOW | small repairs, commit a471629. No review followed this commit; the tests and a real codebase checked it |

No repair removed or weakened a requirement, a scenario or a test.

## Out of scope

| Item | Where |
|---|---|
| [[P05-1 \| An event that the code takes from a list or a mapper is not in a diagram]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/phase-05-implementation/phase.md#open-items) | documented in the skill |
| [[P05-2 \| The components layer has no record of a call through a lazy field or a given component, so no rule covers it]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/phase-05-implementation/phase.md#open-items) | components layer |

## Medium and below

| Finding | Severity |
|---|---|
| [[F-4.1 \| A call on a local variable that holds a component has no step]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/phase-07-retrospective/retrospective-4.md#f-4-1) | MEDIUM; the rest of this finding is repaired, this form is documented in the skill |
| [[F-4.3 \| A call in a raw text, or in a part of a text that has quotes, has no step]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/phase-07-retrospective/retrospective-4.md#f-4-3) | LOW, documented in the skill |
| [[F-5.4 \| A cast or an attribute with the name of an own method gives a false step]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/phase-07-retrospective/retrospective-5.md#f-5-4) | LOW |
| [[F-5.5 \| A method after a cast has no step]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/phase-07-retrospective/retrospective-5.md#f-5-5) | LOW |
| [[F-1.8 \| A lambda over items does not say that it repeats]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/phase-07-retrospective/retrospective-1.md#f-1-8) | LOW, documented in the skill |
| [[F-1.10 \| Two different configuration values in one method give the same text, and then one rule]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/phase-07-retrospective/retrospective-1.md#f-1-10) | LOW, documented in the skill |
| [[F-3.4 \| An event whose handler gets the interface from a generic base class has no step]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/phase-07-retrospective/retrospective-3.md#f-3-4) | INFO, documented in the skill |

## Reference

[Technical reference](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/phase-08-reference/reference.md) · [Specification](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.operation_sequence_diagrams/.speccen/bundles/2026-12-25.operation_sequence_diagrams/phase-04-specification/specification.md)

## Review round

| Question | Proposed answer |
|---|---|
| [R/1 \| Do the four pending ADRs become decisions?] | Yes, as proposed |
| [R/2 \| Do we adopt the 18 delegated decisions DD-1 to DD-18?] | Yes |
| [R/3 \| Do we promote the lesson "a call without a certain target is shown with the reason"?] | Yes |
