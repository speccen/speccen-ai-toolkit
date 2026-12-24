---
type: PullRequest
status: DRAFT
description: Rule DSL column — unfinished factory run; one HIGH finding is open (F-3.1), and the Architect decides how to continue
---

# Rule DSL column

## Outcome

**Unfinished. Do not merge this yet.** The third review found that a DSL text can still be wrong in ordinary code, and the budget of two repairs is used.

| Item | Status |
|---|---|
| [F-3.1 \| A comma hides a condition, and the text leaves it out] | **open, HIGH** → [report](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/phase-07-retrospective/retrospective-3.md#f-3-1) |
| Rule model with 17 kinds, grammar, checker, writer | built |
| Two columns (STE and DSL) in the domain view and the behaviour view; DSL text on the pages and in the summaries | built |
| The four example folders | generated again; 23 of 23 domain rules and 15 of 17 behaviour rules have a text, the other 2 say why not |
| Tests | 32 of 32 planned tests pass; all suites and the guardrail check pass with LF files; the open findings have no test yet (F-3.10) |
| Close-out documents, graduation to the durable store, technical reference (Phases 06 and 08) | not made, because the run stopped before them |

**What goes wrong in F-3.1.** This code calls the component only when `a` is true and `dryRun` is false:

```csharp
if (a) { var d = dryRun ? new Dictionary<int, string>() : await _customers.Get(order.Id); }
```

The text says only `when a`. The comma in `Dictionary<int, string>` makes the scanner forget the condition before it. A query with two names in its `orderby` has the same defect. With one type argument, the rule correctly has a gap. F-3.1 is a remaining form of F-1.6 from the first review, and the second review did not find it.

## Decisions

Eight decisions are material, and the brief did not settle them. The run took its own proposal for each one.

| Decision | Proposal | Status |
|---|---|---|
| [[DD-4 \| A rule has `dsl` or `dsl_gap`]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-4) | A rule has `dsl` (the text) or `dsl_gap` (one sentence that says why there is no text). Both keys are optional in the format. | MATERIAL — unconfirmed |
| [[DD-5 \| Four statements for the state kinds]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-5) | Four new statements: `states`, `show`, `index` and `depends on`. | MATERIAL — unconfirmed |
| [[DD-6 \| Ids and facts of the five new kinds]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-6) | Ids and facts of `failure`, `transaction`, `permission`, `limit` and `correction`. | MATERIAL — unconfirmed |
| [[DD-7 \| Own checker for a part of CEL]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-7) | An own parser for the part of CEL that rules need, with no new dependency. It is tested against recorded verdicts of the official parser. | MATERIAL — unconfirmed |
| [[DD-8 \| Missing values]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-8) | A text from a SQL check says `unknown: skip` when a column can be missing. A text from C# has no such line. | MATERIAL — unconfirmed |
| [[DD-9 \| The conversion never guesses]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-9) | A closed list of forms becomes CEL. Every other form gives a gap. | MATERIAL — unconfirmed |
| [[DD-13 \| Facts that keep a text exact]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-13) | New facts in the records (`earlier`, `chained`, `filter`, `falls_through`, `shared_with`) keep a text exact. | MATERIAL — unconfirmed |
| [[DD-14 \| Details of the grammar]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-14) | Details of the grammar: one first line, two places for a handler, a list of functions. | MATERIAL — unconfirmed |

These four are marked "not material", but they decide which conditions a text states and which rules have no text. Please look at them too.

| Decision | What it does | Status |
|---|---|---|
| [[DD-17 \| The full path to a statement, not only `chained`]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-17) | A text states the full path to a statement. | DELEGATED |
| [[DD-18 \| Read the statements of a method instead of searching for exits]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-18) | A parser for C# statements replaces a search for known exits. | DELEGATED |
| [[DD-19 \| The path also counts for gates, routes, reactions and derived arguments]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-19) | The same path counts for gates, routes, reactions and derived arguments. | DELEGATED |
| [[DD-33 \| Two more tests and stricter facts, after own searches in repair 2]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-33) | A text needs a certain object and a certain component. A rule that knows its entity only from the name of a property now has no text. | DELEGATED |

<details><summary>The other delegated decisions</summary>

| Decision | Status |
|---|---|
| [[DD-1 \| When this step is done]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-1) | DELEGATED |
| [[DD-2 \| The new kinds are proven by tests, not by the examples]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-2) | DELEGATED |
| [[DD-3 \| Modules and document for the DSL]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-3) | DELEGATED |
| [[DD-10 \| Two columns inside the rule tables]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-10) | DELEGATED |
| [[DD-11 \| An event chain is written as the handling rule]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-11) | DELEGATED |
| [[DD-12 \| DSL text in the markdown pages]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-12) | DELEGATED |
| [[DD-15 \| STE templates of the new kinds]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-15) | DELEGATED |
| [[DD-16 \| What done means]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-16) | DELEGATED |
| [[DD-20 \| A check in a block of a validator is a gap]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-20) | DELEGATED |
| [[DD-21 \| A `throw` is certain only as the last statement of the catch block]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-21) | DELEGATED |
| [[DD-22 \| A later catch clause is a gap]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-22) | DELEGATED |
| [[DD-23 \| A condition inside an expression is a gap]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-23) | DELEGATED |
| [[DD-24 \| SQL functions without parentheses are not columns]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-24) | DELEGATED |
| [[DD-25 \| Findings below HIGH that this repair also corrects]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-25) | DELEGATED |
| [[DD-26 \| An `invariant` in code that throws nothing gets a gap]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-26) | DELEGATED |
| [[DD-27 \| Only a value that is exactly a call is the result of that call]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-27) | DELEGATED |
| [[DD-28 \| A `case` after a `case … when` of the same value is a gap]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-28) | DELEGATED |
| [[DD-29 \| A property that can be missing keeps its `?`]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-29) | DELEGATED |
| [[DD-30 \| A check has its own path]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-30) | DELEGATED |
| [[DD-31 \| A `reaction` needs a state change that is certain]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-31) | DELEGATED |
| [[DD-32 \| Findings below HIGH, and own checks, that this repair also corrects]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-32) | DELEGATED |

</details>

## Placeholder ADRs

Binding decisions: 9 · ADRs: 9 (decided 0, pending 9)

| ADR | Decision |
|---|---|
| [[ADR 2026-12-24.rule_dsl_modules \| Modules and document for the DSL]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/adrs/2026-12-24.rule_dsl_modules.md) | DD-3 |
| [[ADR 2026-12-24.dsl_or_dsl_gap \| A rule has `dsl` or `dsl_gap`]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/adrs/2026-12-24.dsl_or_dsl_gap.md) | DD-4 |
| [[ADR 2026-12-24.statements_for_state_kinds \| Four statements for the state kinds]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/adrs/2026-12-24.statements_for_state_kinds.md) | DD-5 |
| [[ADR 2026-12-24.five_new_rule_kinds \| Ids and facts of the five new kinds]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/adrs/2026-12-24.five_new_rule_kinds.md) | DD-6 |
| [[ADR 2026-12-24.own_cel_checker \| Own checker for a part of CEL]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/adrs/2026-12-24.own_cel_checker.md) | DD-7 |
| [[ADR 2026-12-24.missing_values_in_the_dsl \| Missing values]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/adrs/2026-12-24.missing_values_in_the_dsl.md) | DD-8 |
| [[ADR 2026-12-24.conversion_never_guesses \| The conversion never guesses]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/adrs/2026-12-24.conversion_never_guesses.md) | DD-9 |
| [[ADR 2026-12-24.facts_that_keep_a_text_exact \| Facts that keep a text exact]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/adrs/2026-12-24.facts_that_keep_a_text_exact.md) | DD-13 |
| [[ADR 2026-12-24.grammar_details_of_the_rule_dsl \| Details of the grammar]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/adrs/2026-12-24.grammar_details_of_the_rule_dsl.md) | DD-14 |

## Fence records

The run has 27 fence records. No decision crosses a decided ADR.

<details><summary>The 27 records</summary>

| Record | Outcome |
|---|---|
| [[FR-1 \| code layer stdlib scanner]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#fr-1) | does not cross |
| [[FR-2 \| configuration values never recorded]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#fr-2) | does not cross |
| [[FR-3 \| ossie validation without dependency]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#fr-3) | does not cross |
| [[FR-4 \| format changes stay additive]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#fr-4) | does not cross |
| [[FR-5 \| domain view rendered in python]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#fr-5) | does not cross |
| [[FR-6 \| fixed rule kinds additive]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#fr-6) | does not cross |
| [[FR-7 \| rule id and record format]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#fr-7) | does not cross |
| [[FR-8 \| shared rule model module]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#fr-8) | does not cross |
| [[FR-9 \| generated ste explanation]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#fr-9) | does not cross |
| [[FR-10 \| integration rule ids]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#fr-10) | does not cross |
| [[FR-11 \| request validation is reject]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#fr-11) | does not cross |
| [[FR-12 \| view links to the owning layer]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#fr-12) | does not cross |
| [[FR-13 \| format changes stay additive (plan)]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#fr-13) | does not cross |
| [[FR-14 \| rule id and record format (plan)]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#fr-14) | does not cross |
| [[FR-15 \| code layer stdlib scanner (plan)]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#fr-15) | does not cross |
| [[FR-16 \| generated ste explanation (plan)]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#fr-16) | does not cross |
| [[FR-17 \| format changes stay additive (deviation 1)]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#fr-17) | does not cross |
| [[FR-18 \| rule id and record format (deviation 1)]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#fr-18) | does not cross |
| [[FR-19 \| code layer stdlib scanner (deviation 1)]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#fr-19) | does not cross |
| [[FR-20 \| format changes stay additive (repair 1)]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#fr-20) | does not cross |
| [[FR-21 \| code layer stdlib scanner (repair 1)]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#fr-21) | does not cross |
| [[FR-22 \| configuration values never recorded (repair 1)]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#fr-22) | does not cross |
| [[FR-23 \| format changes stay additive (repair 2)]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#fr-23) | does not cross |
| [[FR-24 \| code layer stdlib scanner (repair 2)]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#fr-24) | does not cross |
| [[FR-25 \| configuration values never recorded (repair 2)]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#fr-25) | does not cross |
| [[FR-26 \| format changes stay additive (own searches)]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#fr-26) | does not cross |
| [[FR-27 \| code layer stdlib scanner (own searches)]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#fr-27) | does not cross |

</details>

One finding touches a fence: `2026-12-13.configuration_values_never_recorded`. See F-3.3 below.

## Retrospective

| Iteration | Findings | What changed after it |
|---|---|---|
| [[07/1 \| First review]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/phase-07-retrospective/retrospective-1.md) | 7 HIGH, 8 MEDIUM, 4 LOW | repair 1: DD-18 to DD-26, six scenarios, T-21 to T-25 |
| [[07/2 \| Second review]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/phase-07-retrospective/retrospective-2.md) | 5 HIGH, 4 MEDIUM, 8 LOW | repair 2: DD-27 to DD-33, three scenarios, T-26 to T-32 |
| [[07/3 \| Third review]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/phase-07-retrospective/retrospective-3.md) | 1 HIGH, 3 MEDIUM, 6 LOW, 1 INFO | nothing: the budget is used |

- No repair removed or weakened a requirement, a scenario or a test.
- After the second review, the run judged that F-2.5 was a new defect and not F-1.2 again. With the other answer, the run would have stopped there.
- Each of the three reviews found a wrong text that the tests did not show. The same can be true for other forms of C#.

## Out of scope

These defects are older than this change. The DSL text is right or has a gap; the record or the STE sentence is not exact.

| Item | Where |
|---|---|
| [O-1 \| An early `return` or a braceless `else` before a write is not in the STE sentence] | domain layer |
| [O-2 \| A save hook with a check that throws is explained as "when"] | domain layer |
| [O-3 \| A property of a request or a view model is recorded as a state change of the entity with the same property] | domain layer |
| [O-4 \| The configuration of an owned type is recorded on the outer entity] | domain layer |
| [O-5 \| A write after the save is recorded as an effect of the save] | domain layer |
| [O-6 \| An event is paired with every state change of the method] | domain layer |
| [O-7 \| `rethrows` is also true for `throw new …` of another exception] | behaviour layer |
| [O-8 \| A gate in an `else` does not name the earlier branches in the STE sentence] | behaviour layer |
| [O-9 \| A local variable with the name of a component is recorded as the component] | components and behaviour layers |
| [O-10 \| An exit in a lambda is recorded as a rule of the method, F-1.19] | behaviour layer |
| [O-11 \| Quotes inside an interpolated text can hide the rest of a line, F-3.11] | components layer |
| [O-12 \| The sample tests fail in a Windows checkout with CRLF line endings] | tests |

## Medium and below

| Finding | Severity |
|---|---|
| [[F-3.2 \| A comment of four lines in a chain of calls makes the scan take 27 seconds]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/phase-07-retrospective/retrospective-3.md#f-3-2) | MEDIUM |
| [[F-3.3 \| Two spaces in a text become one; a configuration value with two spaces then passes the leak check in the changed form]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/phase-07-retrospective/retrospective-3.md#f-3-3) | MEDIUM |
| [[F-3.4 \| A route does not show a second, hidden call in a branch]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/phase-07-retrospective/retrospective-3.md#f-3-4) | MEDIUM |
| [[F-3.5 \| A validator with `DateTime.Now` has a text and not the promised gap]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/phase-07-retrospective/retrospective-3.md#f-3-5) | LOW |
| [[F-3.6 \| A `throw` in the head of a loop is not seen as an exit]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/phase-07-retrospective/retrospective-3.md#f-3-6) | LOW |
| [[F-3.7 \| `ExceptionDispatchInfo` is not seen as a `throw`]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/phase-07-retrospective/retrospective-3.md#f-3-7) | LOW |
| [[F-3.8 \| A call in a cache function looks as if it always occurs]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/phase-07-retrospective/retrospective-3.md#f-3-8) | LOW |
| [[F-3.9 \| Repair 2 made the scan of a long method about four times slower for some forms]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/phase-07-retrospective/retrospective-3.md#f-3-9) | LOW |
| [[F-3.10 \| The tests do not have the inputs of F-3.1 to F-3.8]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/phase-07-retrospective/retrospective-3.md#f-3-10) | LOW |
| [[F-2.17 \| `RuleForEach` and `Include` of a validator are left out; `rule-dsl.md` states this limit]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/phase-07-retrospective/retrospective-2.md#f-2-17) | LOW |

## Reference

The technical reference is not made, because the run stopped before Phase 08. Until then, read `skills/arch/rule-dsl.md` for the grammar and the limits, and the [specification](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/phase-04-specification/specification.md) for the requirements.

This is step 1 of the plan. The scanners do not find rules of the five new kinds yet: the kinds have ids, STE templates, DSL forms and tests.

## Review round

Open the bundle in a session without `--mode factory` and answer there.

| # | Question | Proposed answer |
|---|---|---|
| 1 | [F-3.1 \| Do we correct the wrong text before a merge?] | Yes. Correct it on this branch, with a test first, together with F-3.2, F-3.3 and F-3.4. |
| 2 | [07/3 \| How do we get certainty after that?] | One more review in a fresh context. Let the reader give a gap for each expression that it does not fully know, and not only for listed forms. |
| 3 | [DD-7 \| Do we keep the own CEL checker, or do we accept a dependency on an official parser?] | Keep the own checker. |
| 4 | [ADR 2026-12-24.* \| Do the nine pending ADRs become decisions?] | Yes, as proposed, after question 1. |
| 5 | [DD-33 \| Do we accept fewer texts, so that each text is certain?] | Yes. |
| 6 | [F-3.5 to F-3.9 \| Do we correct the smaller findings in the same change?] | Yes for F-3.5 to F-3.8. F-3.9 can be a later change. |
| 7 | [O-1 to O-12 \| Do we plan the older defects?] | Yes, as a separate change. |
