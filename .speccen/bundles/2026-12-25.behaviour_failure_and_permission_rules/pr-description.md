---
type: PullRequest
status: DRAFT
description: Behaviour failure and permission rules — finished; 3 ADRs, 11 delegated decisions and the graduation proposal wait for the review round
---

# Behaviour failure and permission rules

## Outcome

**Finished.** The behaviour layer now says what a caller does when a call fails (`failure`), and who can call an operation (`permission`). Under "Needs attention" it lists faults that nobody looks at, and operations without an authorization attribute next to operations that have one. This is step 2 of the rule DSL plan.

| Item | Status |
|---|---|
| Two kinds of rule, with an STE sentence and a DSL text or a gap | built |
| Calls written with `this.`, such as `this._orders.Save(…)` | the behaviour layer now finds them; before, it skipped them without a message |
| View, pages, summary, index, documents | two sections, two colours, two counts |
| Sample | 6 failure and 3 permission rules on a new invented component; the 17 earlier rules did not change |
| Tests | 11 of 11 planned tests pass, each was red first. The ontology suite has 227 tests; 226 pass |
| Tests that fail, also without this change | `test_layout_sizes_per_level`, and 5 errors in `tests/sdd-implementation` on Windows |
| Reviews | 2; the last one approved the change |

**Two known gaps in older code hide real cases.** Please decide on them: R/3 and R/4 below.

## Decisions

These three are **MATERIAL — unconfirmed**. The run took its own proposal.

| Decision | What was decided | Status |
|---|---|---|
| [[DD-2 \| When does a return type hold a fault]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.behaviour_failure_and_permission_rules/.speccen/bundles/2026-12-25.behaviour_failure_and_permission_rules/decisions.md#dd-2) | A result type holds a fault when its declaration has a member such as `IsFault`, `IsSuccess` or `Error`, or when the code tests such a member on it. | MATERIAL — unconfirmed |
| [[DD-3 \| Which handling gives a failure rule]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.behaviour_failure_and_permission_rules/.speccen/bundles/2026-12-25.behaviour_failure_and_permission_rules/decisions.md#dd-3) | Only a closed list of code forms gives a rule. Every other use is listed as "cannot tell". | MATERIAL — unconfirmed |
| [[DD-4 \| What does an authorization attribute state]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.behaviour_failure_and_permission_rules/.speccen/bundles/2026-12-25.behaviour_failure_and_permission_rules/decisions.md#dd-4) | `[Authorize]` needs a signed-in user or a role. `[AllowAnonymous]` lets each caller in. A policy has no formal text. | MATERIAL — unconfirmed |

<details><summary>The other delegated decisions</summary>

| Decision | Status |
|---|---|
| [[DD-1 \| When this step is done]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.behaviour_failure_and_permission_rules/.speccen/bundles/2026-12-25.behaviour_failure_and_permission_rules/decisions.md#dd-1) | DELEGATED |
| [[DD-5 \| Is the correction of calls with `this.` part of this step]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.behaviour_failure_and_permission_rules/.speccen/bundles/2026-12-25.behaviour_failure_and_permission_rules/decisions.md#dd-5) | DELEGATED |
| [[DD-6 \| Which colours do the two kinds get]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.behaviour_failure_and_permission_rules/.speccen/bundles/2026-12-25.behaviour_failure_and_permission_rules/decisions.md#dd-6) | DELEGATED |
| [[DD-7 \| Four older expectations change]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.behaviour_failure_and_permission_rules/.speccen/bundles/2026-12-25.behaviour_failure_and_permission_rules/decisions.md#dd-7) | DELEGATED |
| [[DD-8 \| The number of arguments selects the overload]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.behaviour_failure_and_permission_rules/.speccen/bundles/2026-12-25.behaviour_failure_and_permission_rules/decisions.md#dd-8) | DELEGATED |
| [[DD-9 \| Each implementation of a contract is counted by itself]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.behaviour_failure_and_permission_rules/.speccen/bundles/2026-12-25.behaviour_failure_and_permission_rules/decisions.md#dd-9) | DELEGATED |
| [[DD-10 \| Three limits are written in the skill, not repaired]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.behaviour_failure_and_permission_rules/.speccen/bundles/2026-12-25.behaviour_failure_and_permission_rules/decisions.md#dd-10) | DELEGATED |
| [[DD-11 \| Two defects of older code are written in the skill, not repaired]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.behaviour_failure_and_permission_rules/.speccen/bundles/2026-12-25.behaviour_failure_and_permission_rules/decisions.md#dd-11) | DELEGATED |

</details>

## Placeholder ADRs

Binding decisions: 3 · ADRs: 3 (decided 0, pending 3)

| ADR | Decision | Status |
|---|---|---|
| [[ADR 2026-12-25.authorization_attributes_as_permission \| What does an authorization attribute state?]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.behaviour_failure_and_permission_rules/.speccen/bundles/2026-12-25.behaviour_failure_and_permission_rules/adrs/2026-12-25.authorization_attributes_as_permission.md) | DD-4 | PENDING |
| [[ADR 2026-12-25.failure_rules_from_certain_forms \| Which handling gives a failure rule?]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.behaviour_failure_and_permission_rules/.speccen/bundles/2026-12-25.behaviour_failure_and_permission_rules/adrs/2026-12-25.failure_rules_from_certain_forms.md) | DD-3 | PENDING |
| [[ADR 2026-12-25.fault_result_types \| When does a return type hold a fault?]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.behaviour_failure_and_permission_rules/.speccen/bundles/2026-12-25.behaviour_failure_and_permission_rules/adrs/2026-12-25.fault_result_types.md) | DD-2 | PENDING |

## Fence records

No decision crosses a decided ADR.

| Record | Outcome |
|---|---|
| [[FR-1 \| five new rule kinds]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.behaviour_failure_and_permission_rules/.speccen/bundles/2026-12-25.behaviour_failure_and_permission_rules/decisions.md#fr-1) | does not cross |
| [[FR-2 \| domain scanner reuses text helpers]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.behaviour_failure_and_permission_rules/.speccen/bundles/2026-12-25.behaviour_failure_and_permission_rules/decisions.md#fr-2) | does not cross |
| [[FR-3 \| code layer stdlib scanner]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.behaviour_failure_and_permission_rules/.speccen/bundles/2026-12-25.behaviour_failure_and_permission_rules/decisions.md#fr-3) | does not cross |
| [[FR-4 \| conversion never guesses]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.behaviour_failure_and_permission_rules/.speccen/bundles/2026-12-25.behaviour_failure_and_permission_rules/decisions.md#fr-4) | does not cross |

## Retrospective

| Iteration | Findings | What changed after it |
|---|---|---|
| [[07/1 \| First review]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.behaviour_failure_and_permission_rules/.speccen/bundles/2026-12-25.behaviour_failure_and_permission_rules/phase-07-retrospective/retrospective-1.md) | 3 HIGH (1 in older code), 4 MEDIUM, 2 LOW | repair 1: two scenarios, T-10 and T-11, DD-8 to DD-10 |
| [[07/2 \| Second review]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.behaviour_failure_and_permission_rules/.speccen/bundles/2026-12-25.behaviour_failure_and_permission_rules/phase-07-retrospective/retrospective-2.md) | nothing high in scope; 1 HIGH, 1 MEDIUM, 1 LOW in older code | two limits in the skill, DD-11 |

No repair removed or weakened a requirement, a scenario or a test.

## Out of scope

| Item | Severity | Where |
|---|---|---|
| [[F-1.2 \| The scan reads only the last overload of a caller. An ignored fault in an earlier one is missing, without a line]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.behaviour_failure_and_permission_rules/.speccen/bundles/2026-12-25.behaviour_failure_and_permission_rules/phase-07-retrospective/retrospective-1.md#f-1-2) | HIGH | behaviour layer, all kinds of rules |
| [[F-2.1 \| `[Authorize] public Task Read()` on one line hides the method]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.behaviour_failure_and_permission_rules/.speccen/bundles/2026-12-25.behaviour_failure_and_permission_rules/phase-07-retrospective/retrospective-2.md#f-2-1) | HIGH | components scanner, all layers |
| [P02-1 \| The domain layer also misses calls with `this.`] | — | domain layer |
| [P05-1 \| The calls in an own method that is called with `this.` are on no chain] | — | components and behaviour layers |

## Medium and below

| Finding | Severity |
|---|---|
| [[F-1.4 \| the attributes of a controller give no rule and no line]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.behaviour_failure_and_permission_rules/.speccen/bundles/2026-12-25.behaviour_failure_and_permission_rules/phase-07-retrospective/retrospective-1.md#f-1-4) | MEDIUM |
| [[F-1.5 \| "ignores it and continues" is about the `catch` only; code after the `try` can still report the failure]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.behaviour_failure_and_permission_rules/.speccen/bundles/2026-12-25.behaviour_failure_and_permission_rules/phase-07-retrospective/retrospective-1.md#f-1-5) | MEDIUM |
| [[F-1.6 \| when overloads of one operation have different attributes, the sentence names only the operation; the DSL text has a gap]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.behaviour_failure_and_permission_rules/.speccen/bundles/2026-12-25.behaviour_failure_and_permission_rules/phase-07-retrospective/retrospective-1.md#f-1-6) | MEDIUM |
| [[F-1.7 \| one parameter type written in two ways, such as `string?` and `string`, can list a protected operation as open]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.behaviour_failure_and_permission_rules/.speccen/bundles/2026-12-25.behaviour_failure_and_permission_rules/phase-07-retrospective/retrospective-1.md#f-1-7) | MEDIUM |
| [[F-2.2 \| an open operation that a class inherits is not listed]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.behaviour_failure_and_permission_rules/.speccen/bundles/2026-12-25.behaviour_failure_and_permission_rules/phase-07-retrospective/retrospective-2.md#f-2-2) | MEDIUM, older code |
| [[F-1.8 \| `x ? default : await Save()` is read as an ignored result]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.behaviour_failure_and_permission_rules/.speccen/bundles/2026-12-25.behaviour_failure_and_permission_rules/phase-07-retrospective/retrospective-1.md#f-1-8) | LOW |
| [[F-1.9 \| a field name that ends with "log", such as `backlog`, is read as a log; a rethrow inside an outer `try` is described as returned]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.behaviour_failure_and_permission_rules/.speccen/bundles/2026-12-25.behaviour_failure_and_permission_rules/phase-07-retrospective/retrospective-1.md#f-1-9) | LOW |
| [[F-2.3 \| a call to a contract with two implementations that are not registered gives no line in this layer]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.behaviour_failure_and_permission_rules/.speccen/bundles/2026-12-25.behaviour_failure_and_permission_rules/phase-07-retrospective/retrospective-2.md#f-2-3) | LOW, older code |

## Reference

The [technical reference](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.behaviour_failure_and_permission_rules/.speccen/bundles/2026-12-25.behaviour_failure_and_permission_rules/phase-08-reference/reference.html) has the diagrams, the reasons and the limits. GitHub shows the reduced form: [reference.md](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.behaviour_failure_and_permission_rules/.speccen/bundles/2026-12-25.behaviour_failure_and_permission_rules/phase-08-reference/reference.md).

## Review round

| Question | Proposed answer |
|---|---|
| [R/1 \| Do the three pending ADRs become decisions?] | Yes, as proposed |
| [R/2 \| Do we adopt the 11 delegated decisions DD-1 to DD-11?] | Yes |
| [R/3 \| F-2.1: may the components scanner change, so that it reads `[Authorize] public …` on one line?] | Yes, as a separate change. It needs a bypass of the ADR in FR-2 |
| [R/4 \| F-1.2: do we read all overloads of a caller?] | Yes, in the same separate change |
| [R/5 \| Which decisions and lessons go to the durable store?] | The three ADRs and two lessons ([proposal](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-25.behaviour_failure_and_permission_rules/.speccen/bundles/2026-12-25.behaviour_failure_and_permission_rules/phase-06-close-out/phase.md#graduation-proposal)) |
