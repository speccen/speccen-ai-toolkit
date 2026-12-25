---
type: Phase
phase: "06 — Close-out"
status: COMPLETE
description: Working notes of the close-out, the binding check and the graduation proposal
---

<a id="phase-top"></a>
# Behaviour failure and permission rules — Close-out (working notes)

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
- Durable store: the [feature node](../../../features/2026-12-25.behaviour_failure_and_permission_rules/node.md) with the specification and the test register; the index and the timeline.
- No override of a project decision, so nothing graduates by necessity.

<a id="outcome"></a>
## Outcome

Binding decisions: 3 · ADRs: 3 (decided 3, pending 0)

<a id="graduation-proposal"></a>
## Graduation Proposal

Decided in the review round (question R/5, log.md 2026-12-25 18:54): 06/1 to 06/5 promoted. The table shows the proposal. No candidate contradicts an active decision → [FR-1 to FR-4](../decisions.md#fr-1).

| # | Candidate | Kind | Proposed | Evidence |
|---|---|---|---|---|
| 06/1 | [ADR 2026-12-25.fault_result_types \| Which return types hold a fault](../adrs/2026-12-25.fault_result_types.md) | decision | promote, if the review decides this ADR | binding; [DD-2](../decisions.md#dd-2) |
| 06/2 | [ADR 2026-12-25.failure_rules_from_certain_forms \| Which handling gives a failure rule](../adrs/2026-12-25.failure_rules_from_certain_forms.md) | decision | promote, if the review decides this ADR | binding; [DD-3](../decisions.md#dd-3) |
| 06/3 | [ADR 2026-12-25.authorization_attributes_as_permission \| What an authorization attribute says in the DSL](../adrs/2026-12-25.authorization_attributes_as_permission.md) | decision | promote, if the review decides this ADR | binding; [DD-4](../decisions.md#dd-4) |
| 06/4 | [06/4 \| A name of a method is not one method: examine overloads and second implementations for each new fact] | lesson | promote | [F-1.1 to F-1.3](../phase-07-retrospective/retrospective-1.md) |
| 06/5 | [06/5 \| A scan that misses a writing style must not be silent] | lesson | promote | P02-1, R-7 |

<a id="open-items"></a>
## Open Items

| # | Item | Where it goes |
|---|---|---|
| P02-1 | [P02-1 \| The domain scanner also misses calls with `this.`] | pull request |
| P05-1 | [P05-1 \| The calls in an own method called with `this.` are on no chain] | pull request |
| F-1.2 | [F-1.2 \| Only the last overload of a caller is read] | pull request |
