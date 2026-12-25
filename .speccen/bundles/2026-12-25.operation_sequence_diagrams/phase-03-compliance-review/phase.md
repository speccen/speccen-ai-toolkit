---
type: Phase
phase: "03 — Compliance & Review"
status: COMPLETE
description: Six decisions, four of them binding placeholders; one standing decision is bypassed for the diagram that the Architect asked for
---

<a id="phase-top"></a>
# Operation sequence diagrams — Compliance & Review

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="adrs"></a>
## ADRs in scope

| ADR | Tier | Status | Decision | Compliance |
|---|---|---|---|---|
| [2026-12-25.operation_flow_facts](../adrs/2026-12-25.operation_flow_facts.md#decision) | bundle | PENDING | Where the steps, the conditions and the stops of an operation are kept | pending decision |
| [2026-12-25.flow_shows_calls_without_a_record](../adrs/2026-12-25.flow_shows_calls_without_a_record.md#decision) | bundle | PENDING | The diagram shows a call through a lazy field and a call inside another class, without a call record | pending decision |
| [2026-12-25.configuration_values_left_out](../adrs/2026-12-25.configuration_values_left_out.md#decision) | bundle | PENDING | A configuration value in a fact is replaced by a fixed word, and the check of the outputs stays | pending decision |
| [2026-12-25.layer_files_have_lf](../adrs/2026-12-25.layer_files_have_lf.md#decision) | bundle | PENDING | The commands write each file of a layer with LF, on each computer | pending decision |
| `.speccen/decisions/2026-12-20.view_links_to_the_owning_layer.md` | standing | DECIDED | see the entry | bypass for one diagram, chosen by the Architect — [FR-1](../decisions.md#fr-1) |
| `.speccen/decisions/2026-12-13.configuration_values_never_recorded.md` | standing | DECIDED | see the entry | compliant |
| `.speccen/decisions/2026-12-19.domain_view_rendered_in_python.md` | standing | DECIDED | see the entry | compliant |
| `.speccen/decisions/2026-12-14.format_changes_stay_additive.md` | standing | DECIDED | see the entry | compliant |
| `.speccen/decisions/2026-12-19.domain_scanner_reuses_text_helpers.md` | standing | DECIDED | see the entry | compliant |
| `.speccen/decisions/2026-12-24.conversion_never_guesses.md` | standing | DECIDED | see the entry | compliant |
| `.speccen/decisions/2026-12-20.rules_anchored_on_operations_and_call_edges.md` | standing | DECIDED | see the entry | compliant |
| `.speccen/decisions/2026-12-13.code_layer_stdlib_scanner.md` | standing | DECIDED | see the entry | compliant |
| `.speccen/decisions/2026-12-13.provenance_on_every_link.md` | standing | DECIDED | see the entry | compliant |

<a id="compliance"></a>
## Compliance Iterations

**Iteration 1.** One standing decision says that the behaviour view draws no chain diagram of its own. The Architect asked for
exactly that diagram, in that view, in a later answer. This is a bypass for one diagram ([FR-1](../decisions.md#fr-1)). The
Architect was not told about the older decision, so the pull request names it first. All other decisions have a compliant
answer ([FR-2 to FR-7](../decisions.md#fr-2)).

<a id="interview"></a>
## Interview

**Round 1**

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 03/1 | Where are the facts of the diagram kept? | — | binding — record as ADR: see the decision | delegate: as proposed — basis: `2026-12-14.format_changes_stay_additive`; brief, "Limits": rule ids and call records do not change — [DD-3](../decisions.md#dd-3) — ADR 2026-12-25.operation_flow_facts |
| 03/2 | Does the diagram show a call that the components layer does not record? | — | binding — record as ADR: see the decision | delegate: as proposed — basis: brief, "What to deliver" 1 and 5; P02-1 and P02-2; `2026-12-24.conversion_never_guesses`; `2026-12-13.provenance_on_every_link` — [DD-4](../decisions.md#dd-4) — ADR 2026-12-25.flow_shows_calls_without_a_record |
| 03/3 | What happens when a text of the source is the same as a configuration value? | — | binding — record as ADR: see the decision | delegate: as proposed — basis: the scope that the Architect confirmed (log.md, "yes, start the factory run"): stop the refusal, and never write a value; `2026-12-13.configuration_values_never_recorded` — [DD-5](../decisions.md#dd-5) — ADR 2026-12-25.configuration_values_left_out |
| 03/4 | Is the diagram drawn by the page writer, or by a script in the page? | — | see the decision | delegate: as proposed — basis: `2026-12-19.domain_view_rendered_in_python` — [DD-6](../decisions.md#dd-6) |
| 03/5 | What does the diagram show for an operation with many steps? | — | see the decision | delegate: as proposed — basis: brief, "What to deliver" 1: all calls in order; Phase 02, Performance — [DD-7](../decisions.md#dd-7) |
| 03/6 | Which line endings do the commands write? | — | binding — record as ADR: see the decision | delegate: as proposed — basis: Phase 02 P02-3; the correction of the last run — [DD-8](../decisions.md#dd-8) — ADR 2026-12-25.layer_files_have_lf |

<a id="open-items"></a>
## Open Items

| # | Item | Status |
|---|---|---|
| DD-3, DD-4, DD-5 | [DD-3 to DD-5 \| Facts of the diagram, calls without a record, configuration values] | MATERIAL — unconfirmed; decided in the review round |
| P02-1 | [P02-1 \| The components layer itself still has no record for calls through a lazy field] | out of scope; a standing decision keeps the scanner file unchanged; goes into the pull request |

<a id="extensions"></a>
## Extensions

| Extension | Requirement | Status | Evidence |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="outcome"></a>
## Outcome

The diagram gets its own facts, one flow for each method, and Python draws it. A call without a record is a step without a rule.
A configuration value is replaced before a page is made. The analysis is ready for the specification.
