---
type: Phase
phase: "03 — Compliance & Review"
status: COMPLETE
description: Three binding placeholders (result types, certain forms, authorization attributes); eleven standing decisions complied with; Definition of Ready met
---

<a id="phase-top"></a>
# Behaviour failure and permission rules — Compliance & Review

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---


<a id="adrs"></a>
## ADRs in scope

| ADR | Tier | Status | Decision | Compliance |
|---|---|---|---|---|
| [2026-12-25.fault_result_types](../adrs/2026-12-25.fault_result_types.md#decision) | bundle | PENDING | A return type holds a fault when its declaration has a known member, or when the code tests one on it | pending decision |
| [2026-12-25.failure_rules_from_certain_forms](../adrs/2026-12-25.failure_rules_from_certain_forms.md#decision) | bundle | PENDING | A failure rule comes only from a closed list of code forms; a second way to handle the same call gets a hash of the handling | pending decision |
| [2026-12-25.authorization_attributes_as_permission](../adrs/2026-12-25.authorization_attributes_as_permission.md#decision) | bundle | PENDING | Authorize states user.IsAuthenticated or a role test with the outcome NotAuthorized; AllowAnonymous is allow Anyone; a policy has a gap | pending decision |
| `.speccen/decisions/2026-12-13.code_layer_stdlib_scanner.md` | standing | DECIDED | see the entry | compliant |
| `.speccen/decisions/2026-12-13.configuration_values_never_recorded.md` | standing | DECIDED | see the entry | compliant |
| `.speccen/decisions/2026-12-13.provenance_on_every_link.md` | standing | DECIDED | see the entry | compliant |
| `.speccen/decisions/2026-12-19.domain_scanner_reuses_text_helpers.md` | standing | DECIDED | see the entry | compliant |
| `.speccen/decisions/2026-12-19.fixed_rule_kinds_additive.md` | standing | DECIDED | see the entry | compliant |
| `.speccen/decisions/2026-12-20.integration_rule_ids.md` | standing | DECIDED | see the entry | compliant |
| `.speccen/decisions/2026-12-20.rules_anchored_on_operations_and_call_edges.md` | standing | DECIDED | see the entry | compliant |
| `.speccen/decisions/2026-12-24.five_new_rule_kinds.md` | standing | DECIDED | see the entry | compliant |
| `.speccen/decisions/2026-12-24.dsl_or_dsl_gap.md` | standing | DECIDED | see the entry | compliant |
| `.speccen/decisions/2026-12-24.facts_that_keep_a_text_exact.md` | standing | DECIDED | see the entry | compliant |
| `.speccen/decisions/2026-12-24.conversion_never_guesses.md` | standing | DECIDED | see the entry | compliant |

<a id="compliance"></a>
## Compliance Iterations

**Iteration 1.** There is no bundle ADR of the Architect. No decision crosses a standing decision ([FR-1 to FR-4](../decisions.md#fr-1)). No
conflict with the brief.

<a id="interview"></a>
## Interview

**Round 1**

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 03/1 | When does a return type hold a fault? | — | binding — record as ADR: see the decision | delegate: as proposed — basis: brief, "The code pattern to recognise"; `2026-12-13.provenance_on_every_link` — [DD-2](../decisions.md#dd-2) — ADR 2026-12-25.fault_result_types |
| 03/2 | Which handling gives a failure rule? | — | binding — record as ADR: see the decision | delegate: as proposed — basis: brief, "Limits"; `2026-12-24.conversion_never_guesses`; `2026-12-24.facts_that_keep_a_text_exact` — [DD-3](../decisions.md#dd-3) — ADR 2026-12-25.failure_rules_from_certain_forms |
| 03/3 | What does an authorization attribute state? | — | binding — record as ADR: see the decision | delegate: as proposed — basis: brief, "What to deliver" 3; `rule-dsl.md`, the permission example; `2026-12-20.request_validation_is_reject` (an attribute that a framework enforces) — [DD-4](../decisions.md#dd-4) — ADR 2026-12-25.authorization_attributes_as_permission |
| 03/4 | Is the correction of calls with `this.` part of this step? | — | see the decision | delegate: as proposed — basis: brief, "The code pattern to recognise" uses `this.orderAccess`; phase-02 P02-1 — [DD-5](../decisions.md#dd-5) |
| 03/5 | Which colours do the two kinds get? | — | see the decision | delegate: as proposed — basis: brief, "Limits": people expect a failure to be red-like, and neighbours must differ — [DD-6](../decisions.md#dd-6) |

<a id="open-items"></a>
## Open Items

| # | Item | Status |
|---|---|---|
| DD-2, DD-3, DD-4 | [DD-2 to DD-4 \| The three binding proposals] | MATERIAL — unconfirmed; decided in the review round |
| P02-1 | [P02-1 \| The domain scanner also misses calls with `this.`] | out of scope; goes into the pull request |

<a id="extensions"></a>
## Extensions

| Extension | Requirement | Status | Evidence |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="outcome"></a>
## Outcome

All open items of Phase 02 have an answer. The scan makes a failure or permission rule only from a closed list of code
forms. Every other form is named, not guessed. The analysis is ready for the specification.
