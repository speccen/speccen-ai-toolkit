---
type: Phase
phase: "06 — Close-out"
status: COMPLETE
description: Working notes of the close-out, the binding check and the graduation proposal
---

<a id="phase-top"></a>
# Rule DSL column — Close-out (working notes)

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Requirement | Applied | Where |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="documentation"></a>
## Documentation

- [Technical](./doc-technical.md) · [Business](./doc-business.md) · [Executive](./doc-executive.md)
- Durable store: the [feature node](../../../features/2026-12-24.rule_dsl_column/node.md) with the specification and the test register; the index and the timeline.
- No override of a project decision, so nothing graduates by necessity.

<a id="outcome"></a>
## Outcome

Binding decisions: 9 · ADRs: 9 (decided 9, pending 0)

Every binding decision has an ADR. The Architect decided all nine in the review round.

<a id="graduation-proposal"></a>
## Graduation Proposal

Decided in the review round (question R/5, log.md 2026-12-25 08:12): 06/1 to 06/11 promoted, 06/12 kept local. The table shows the proposal. The fence check found no candidate that contradicts an active decision → [FR-1 to FR-39](../decisions.md).

| # | Candidate | Kind | Proposed | Evidence |
|---|---|---|---|---|
| 06/1 | [ADR 2026-12-24.rule_dsl_modules \| Modules and document for the DSL](../adrs/2026-12-24.rule_dsl_modules.md) | decision | promote, if the review decides this ADR | binding (B-1); [DD-3](../decisions.md#dd-3) |
| 06/2 | [ADR 2026-12-24.dsl_or_dsl_gap \| A rule has `dsl` or `dsl_gap`](../adrs/2026-12-24.dsl_or_dsl_gap.md) | decision | promote, if the review decides this ADR | binding (B-1); [DD-4](../decisions.md#dd-4) |
| 06/3 | [ADR 2026-12-24.statements_for_state_kinds \| Four statements for the state kinds](../adrs/2026-12-24.statements_for_state_kinds.md) | decision | promote, if the review decides this ADR | binding (B-1, B-4); [DD-5](../decisions.md#dd-5) |
| 06/4 | [ADR 2026-12-24.five_new_rule_kinds \| Ids and facts of the five new kinds](../adrs/2026-12-24.five_new_rule_kinds.md) | decision | promote, if the review decides this ADR | binding (B-1, B-6); [DD-6](../decisions.md#dd-6) |
| 06/5 | [ADR 2026-12-24.own_cel_checker \| Own checker for a part of CEL](../adrs/2026-12-24.own_cel_checker.md) | decision | promote, if the review decides this ADR | binding (B-1, B-4); [DD-7](../decisions.md#dd-7) |
| 06/6 | [ADR 2026-12-24.missing_values_in_the_dsl \| Missing values](../adrs/2026-12-24.missing_values_in_the_dsl.md) | decision | promote, if the review decides this ADR | binding (B-1); [DD-8](../decisions.md#dd-8) |
| 06/7 | [ADR 2026-12-24.conversion_never_guesses \| The conversion never guesses](../adrs/2026-12-24.conversion_never_guesses.md) | decision | promote, if the review decides this ADR | binding (B-1); [DD-9](../decisions.md#dd-9) |
| 06/8 | [ADR 2026-12-24.facts_that_keep_a_text_exact \| Facts that keep a text exact](../adrs/2026-12-24.facts_that_keep_a_text_exact.md) | decision | promote, if the review decides this ADR | binding (B-1); [DD-13](../decisions.md#dd-13) |
| 06/9 | [ADR 2026-12-24.grammar_details_of_the_rule_dsl \| Details of the grammar](../adrs/2026-12-24.grammar_details_of_the_rule_dsl.md) | decision | promote, if the review decides this ADR | binding (B-1); [DD-14](../decisions.md#dd-14) |
| 06/10 | [06/10 \| A list of uncertain forms is never complete: list the certain forms and refuse all others] | lesson | promote | [Deviation 3](../phase-05-implementation/phase.md#deviations); reviews 1 to 7 each found one more form |
| 06/11 | [06/11 \| Keep how certain a fact is next to the fact] | lesson | promote | [Deviation 2](../phase-05-implementation/phase.md#deviations) |
| 06/12 | [06/12 \| A marker for one form of code hides the other forms] | lesson | keep local: 06/10 says the same in general | [Deviation 1](../phase-05-implementation/phase.md#deviations) |

<a id="open-items"></a>
## Open Items

| # | Item |
|---|---|
| 06/13 | [F-7.1 to F-8.7 \| The findings of the reviews 7 and 8] → corrected in the repairs 7 and 8 → [reviews](../phase-07-retrospective/summary.md) |
| 06/14 | [O-1 to O-14 \| Defects that are older than this change] → planned as a separate change; O-13 first → pull request description |
