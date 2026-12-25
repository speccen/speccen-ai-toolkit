---
type: PullRequest
status: DRAFT
description: Rule DSL column — finished; the seventh review approved it with 3 medium and 4 low findings; 8 material decisions and 9 ADRs wait for the Architect
---

# Rule DSL column

## Outcome

**Finished.** Each rule of the domain layer and the behaviour layer now has two texts: a sentence in Simplified Technical English, and a formal text in the rule DSL with conditions in CEL. When the toolkit is not sure, the rule says why it has no formal text.

| Item | Status |
|---|---|
| Rule model with 17 kinds, grammar, checker, writer | built |
| Two columns (STE and DSL) in the domain view and the behaviour view; DSL text on the pages and in the summaries | built |
| The four example folders | generated again; 23 of 23 domain rules and 15 of 17 behaviour rules have a text, the other 2 say why not |
| Tests | 46 of 46 planned tests pass, each was red first; 184 of 184 mutants are killed; all suites and the guardrail check pass with LF files, except one existing test that cannot run on Windows (it creates `nul.dat`) |
| Reviews of the whole change | 7; the last one approved the change with 3 MEDIUM and 4 LOW findings |

**A known limit, please read this before a merge.** The aim is that a DSL text is never wrong. For six less usual forms of C#, this is not true yet: see F-7.1 to F-7.6 under "Medium and below". An example:

```csharp
if (k == 1) await _mail.Send(1);
else try { await _audit.Log(1); } catch (Exception) { order.Total = 1; }
await _reviews.Flag(1);
```

The code always calls `_reviews.Flag`. The text puts this call in the `other` branch. The factory rules start a repair only for a HIGH or CRITICAL finding, so these findings are listed here and not corrected.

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

These decisions are marked "not material", but they decide which conditions a text states and which rules have no text. The last three reviews ask you to look at them too.

| Decision | What it does | Status |
|---|---|---|
| [[DD-17 \| The full path to a statement, not only `chained`]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-17) | A text states the full path to a statement. | DELEGATED |
| [[DD-18 \| Read the statements of a method instead of searching for exits]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-18) | A parser for C# statements replaces a search for known exits. | DELEGATED |
| [[DD-19 \| The path also counts for gates, routes, reactions and derived arguments]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-19) | The same path counts for gates, routes, reactions and derived arguments. | DELEGATED |
| [[DD-33 \| Two more tests and stricter facts, after own searches in repair 2]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-33) | A text needs a certain object and a certain component. A rule that knows its entity only from the name of a property has no text. | DELEGATED |
| [[DD-35 \| A lambda is certain only for a known list of methods]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-35) | A lambda is certain only for a known list of methods, such as `ForEach`. | DELEGATED |
| [[DD-37 \| A `route` states each branch in full or has a gap]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-37) | A `route` states each branch in full, or the rule has a gap. | DELEGATED |
| [[DD-41 \| A list in a variable has the conditions of its value]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-41) | A list in a variable has the conditions of its value. | DELEGATED |
| [[DD-42 \| A save hook has a text only when the code takes every row]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-42) | A save hook has a text only when the code takes every row. | DELEGATED |
| [[DD-43 \| A `throw` in an earlier lambda can leave the method]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-43) | A `throw` in an earlier lambda can leave the method. | DELEGATED |
| [[DD-46 \| `keepRow` needs a hook that keeps the row in each case]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-46) | `keepRow` needs a hook that keeps the row in each case. | DELEGATED |
| [[DD-47 \| A name of a validator that is also a property of the request has no text]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-47) | A constant with the name of a property of the request gives a gap. | DELEGATED |
| [[DD-48 \| A kept row is the same row, in the same loop and `try` block]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-48) | A kept row is the same row, in the same loop and `try` block. | DELEGATED |
| [[DD-49 \| A lambda that the text of a method cuts off ends where the text ends]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-49) | A lambda that the text of a method cuts off gives a gap. | DELEGATED |
| [[DD-50 \| The block of a lambda is not the body of a method]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-50) | The block of a lambda is not the body of the method. | DELEGATED |
| [[DD-51 \| `depends on` does not say when the comparison runs]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-51) | `depends on` does not say when the comparison runs. | DELEGATED |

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
| [[DD-34 \| A comma ends a condition only between the arguments of an open bracket]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-34) | DELEGATED |
| [[DD-36 \| A text between quotes keeps its spaces]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-36) | DELEGATED |
| [[DD-38 \| The head of a statement can leave, and some calls always throw]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-38) | DELEGATED |
| [[DD-39 \| The time for a scan]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-39) | DELEGATED |
| [[DD-40 \| Two more scripts change in repair 3]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-40) | DELEGATED |
| [[DD-44 \| A name in a pattern has white space at one place only]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-44) | DELEGATED |
| [[DD-45 \| A part of an expression is a name only when it is a complete name]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-45) | DELEGATED |
| [[DD-52 \| Scope of the technical reference]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#dd-52) | DELEGATED |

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

The run has 39 fence records. No decision crosses a decided ADR.

<details><summary>The 39 records</summary>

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
| [[FR-28 \| format changes stay additive (repair 3)]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#fr-28) | does not cross |
| [[FR-29 \| code layer stdlib scanner (repair 3)]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#fr-29) | does not cross |
| [[FR-30 \| configuration values never recorded (repair 3)]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#fr-30) | does not cross |
| [[FR-31 \| rule id and record format (repair 3)]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#fr-31) | does not cross |
| [[FR-32 \| code layer stdlib scanner (repair 3)]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#fr-32) | does not cross |
| [[FR-33 \| rule id and record format (repair 3, implementation)]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#fr-33) | does not cross |
| [[FR-34 \| format changes stay additive (repair 4)]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#fr-34) | does not cross |
| [[FR-35 \| code layer stdlib scanner (repair 4)]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#fr-35) | does not cross |
| [[FR-36 \| format changes stay additive (repair 5)]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#fr-36) | does not cross |
| [[FR-37 \| code layer stdlib scanner (repair 5)]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#fr-37) | does not cross |
| [[FR-38 \| format changes stay additive (repair 6)]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#fr-38) | does not cross |
| [[FR-39 \| code layer stdlib scanner (repair 6)]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/decisions.md#fr-39) | does not cross |

</details>

## Retrospective

| Iteration | Findings | What changed after it |
|---|---|---|
| [[07/1 \| First review]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/phase-07-retrospective/retrospective-1.md) | 7 HIGH, 8 MEDIUM, 4 LOW | repair 1: DD-18 to DD-26, six scenarios, T-21 to T-25 |
| [[07/2 \| Second review]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/phase-07-retrospective/retrospective-2.md) | 5 HIGH, 4 MEDIUM, 8 LOW | repair 2: DD-27 to DD-33, three scenarios, T-26 to T-32 |
| [[07/3 \| Third review]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/phase-07-retrospective/retrospective-3.md) | 1 HIGH, 3 MEDIUM, 6 LOW, 1 INFO | repair 3: DD-34 to DD-40, T-33 to T-37 |
| [[07/4 \| Fourth review]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/phase-07-retrospective/retrospective-4.md) | 1 HIGH, 2 MEDIUM, 1 LOW | repair 4: DD-41 to DD-44, two scenarios, T-38 to T-41 |
| [[07/5 \| Fifth review]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/phase-07-retrospective/retrospective-5.md) | 1 HIGH, 1 MEDIUM, 3 LOW, 1 INFO | repair 5: DD-45 to DD-48, three scenarios, T-42 to T-45 |
| [[07/6 \| Sixth review]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/phase-07-retrospective/retrospective-6.md) | 1 HIGH, 2 LOW, 1 MEDIUM, 1 INFO | repair 6: DD-49 to DD-51, one scenario, T-46 |
| [[07/7 \| Seventh review]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/phase-07-retrospective/retrospective-7.md) | 3 MEDIUM, 4 LOW | nothing: approved |

- The budget was two repairs. The Architect let the run continue until the work was finished.
- No repair removed or weakened a requirement, a scenario or a test.
- Each review found forms of C# that the tests did not have. The same can be true for forms that nobody tried yet.
- The scan needs 7 to 8 % more time on a large codebase. Some forms need more: a file with one very long method up to 2.3 times as much, and a save hook with 40 loops 15 seconds.

## Out of scope

These defects are older than this change. For most of them, the DSL text is right or has a gap, but the record or the STE sentence is not exact. O-13 is different: the scan does not end.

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
| [O-13 \| A quote in an interpolated text, in the last method with `=>` of a file, makes the scan endless, F-6.2] | components layer |
| [O-14 \| The later statements of a lambda in a method with `=>` have no rules, F-6.3] | components layer |

## Medium and below

| Finding | Severity |
|---|---|
| [[F-7.1 \| `Func<…> get = n => _cfg[n] ?? throw …` and `string x = a, y = b ?? throw …` give a check of the wrong variable]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/phase-07-retrospective/retrospective-7.md#f-7-1) | MEDIUM |
| [[F-7.2 \| A handler with `_mail.Send(…)` and `this._orders.Cancel(…)` gives a text without the cancel]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/phase-07-retrospective/retrospective-7.md#f-7-2) | MEDIUM |
| [[F-7.3 \| A `try` or an `await foreach` directly after `else` takes the next statement into the branch]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/phase-07-retrospective/retrospective-7.md#f-7-3) | MEDIUM |
| [[F-7.4 \| `? default :` in a `case` is read as the `default` of the `switch`]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/phase-07-retrospective/retrospective-7.md#f-7-4) | LOW |
| [[F-7.5 \| `else if (other)`, with a variable `other`, reads as "in all other cases"]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/phase-07-retrospective/retrospective-7.md#f-7-5) | LOW |
| [[F-7.6 \| A `#region` line between `}` and `else` hides the `else` branch]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/phase-07-retrospective/retrospective-7.md#f-7-6) | LOW |
| [[F-7.7 \| The tests do not have the inputs of F-7.1 to F-7.6]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/phase-07-retrospective/retrospective-7.md#f-7-7) | LOW |
| [[F-2.17 \| `RuleForEach` and `Include` of a validator are left out; `rule-dsl.md` states this limit]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/phase-07-retrospective/retrospective-2.md#f-2-17) | LOW |
| [[F-5.6 \| Three very unusual inputs give a text that is not exact]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/phase-07-retrospective/retrospective-5.md#f-5-6) | INFO |
| [[F-6.5 \| The event of a save hook is wider or narrower than the code in two unusual cases]](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/phase-07-retrospective/retrospective-6.md#f-6-5) | INFO |

## Reference

The [technical reference](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/phase-08-reference/reference.html) shows the parts, one run from the code to the text, the reasons and the limits. GitHub shows the reduced form: [reference.md](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/phase-08-reference/reference.md). `skills/arch/rule-dsl.md` has the grammar and the limits. The [close-out](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/phase-06-close-out/summary.md) has the documents for each audience and the graduation proposal.

This is step 1 of the plan. The scanners do not find rules of the five new kinds yet: the kinds have ids, STE templates, DSL forms and tests.

## Review round

Open the bundle in a session without `--mode factory` and answer there.

| # | Question | Proposed answer |
|---|---|---|
| 1 | [F-7.1 to F-7.7 \| Do we correct the six known wrong forms before a merge?] | Yes, F-7.1 to F-7.3 at least, each with a test first, and then one more review. Or merge now, and correct them in a next change. |
| 2 | [ADR 2026-12-24.* \| Do the nine pending ADRs become decisions?] | Yes, as proposed. |
| 3 | [DD-4 to DD-9, DD-13, DD-14 \| Do we adopt the eight material decisions?] | Yes. |
| 4 | [DD-7 \| Do we keep the own CEL checker, or do we accept a dependency on an official parser?] | Keep the own checker. |
| 5 | [DD-33 \| Do we accept fewer texts, so that each text is certain?] | Yes. |
| 6 | [DD-17 to DD-51 \| Do we adopt the other decisions that set which conditions a text states?] | Yes. |
| 7 | [06/1 to 06/12 \| Which decisions and lessons go to the durable store?] | The nine ADRs after question 2, and two of the three lessons → [proposal](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-24.rule_dsl_column/.speccen/bundles/2026-12-24.rule_dsl_column/phase-06-close-out/phase.md#graduation-proposal). |
| 8 | [O-1 to O-14 \| Do we plan the older defects?] | Yes, as a separate change. Start with O-13, because the scan of such a file does not end. |
