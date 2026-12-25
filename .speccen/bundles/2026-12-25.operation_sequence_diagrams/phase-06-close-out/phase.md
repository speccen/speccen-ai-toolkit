---
type: Phase
phase: "06 — Close-out"
status: COMPLETE
description: Working notes of the close-out, the binding check and the graduation proposal
---

<a id="phase-top"></a>
# Operation sequence diagrams — Close-out (working notes)

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Requirement | Status | Evidence |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="documentation"></a>
## Documentation

- [Technical](./doc-technical.md) · [Business](./doc-business.md) · [Executive](./doc-executive.md)
- Durable store: the [feature node](../../../features/2026-12-25.operation_sequence_diagrams/node.md) with the specification and the test register; the index and the timeline.
- One exception to a project decision: [FR-1](../decisions.md#fr-1). The Architect confirmed it ("yes to both", log.md). A confirmed exception graduates by necessity: [decision](../../../decisions/2026-12-25.behaviour_view_draws_the_sequence.md), linked both ways with its parent.

<a id="outcome"></a>
## Outcome

Binding decisions: 4 · ADRs: 4 (decided 4, pending 0)

<a id="graduation-proposal"></a>
## Graduation Proposal

Decided in the review round (questions R/1 and R/3, log.md 2026-12-25 21:22): 06/1 to 06/5 promoted. The table shows the proposal. The confirmed exception FR-1 is in the durable store already.

| # | Candidate | Kind | Proposed | Evidence |
|---|---|---|---|---|
| 06/1 | [ADR 2026-12-25.operation_flow_facts \| Where are the facts of the diagram kept?](../adrs/2026-12-25.operation_flow_facts.md) | decision | promote, if the review decides this ADR | binding; [DD-3](../decisions.md#dd-3) |
| 06/2 | [ADR 2026-12-25.flow_shows_calls_without_a_record \| Does the diagram show a call that the components layer does not record?](../adrs/2026-12-25.flow_shows_calls_without_a_record.md) | decision | promote, if the review decides this ADR | binding; [DD-4](../decisions.md#dd-4) |
| 06/3 | [ADR 2026-12-25.configuration_values_left_out \| What happens when a text of the source is the same as a configuration value?](../adrs/2026-12-25.configuration_values_left_out.md) | decision | promote, if the review decides this ADR | binding; [DD-5](../decisions.md#dd-5) |
| 06/4 | [ADR 2026-12-25.layer_files_have_lf \| Which line endings do the commands write?](../adrs/2026-12-25.layer_files_have_lf.md) | decision | promote, if the review decides this ADR | binding; [DD-8](../decisions.md#dd-8) |
| 06/5 | [06/5 \| A call without a certain target is shown with the reason, not left out] | lesson | promote | [F-1.3](../phase-07-retrospective/retrospective-1.md#f-1-3) |

<a id="open-items"></a>
## Open Items

| # | Item | Where it goes |
|---|---|---|
| P05-1 | [P05-1 \| An event that the code takes from a list or a mapper is not in a diagram] | pull request |
| P05-2 | [P05-2 \| The components layer has no record of a call through a lazy field or a given component] | pull request |
