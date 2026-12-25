---
type: Phase
phase: "04 — Specification"
status: COMPLETE
description: The complete specification — a formal text next to the STE sentence of every rule, five new kinds, 12 requirements
---

# Rule DSL column — Specification

[Node](./node.md) · [Reference (what was built)](./reference.html)

---

Assembled from the phase files of this bundle (Phases 01–04). The phase files are the source. The full page is [specification.html](./specification.html).

## What is being built

The system ontology stores each business rule as a record with a sentence in Simplified Technical English (STE). This change adds a second, formal text to each rule: the DSL text. A script can check it, search it and compare it.

- Conditions and values are CEL (Common Expression Language), a public standard. Only the statements are our own.
- The text comes from the facts of the rule. When the facts do not give one certain text, the rule says why.
- Five new kinds of rule get a place in the model. No scanner finds them yet.

Example, for a gate:

```
on OrderManager.Place
when order.Total > 1000
call ReviewAccess.Flag
```

## What already exists

| Part | Today |
|---|---|
| `skills/arch/rule_model.py` | 12 kinds in 2 families; one record format, `speccen.ontology.rules/1` |
| Domain layer | state rules; `explain()` makes the STE text; view, entity pages and summary |
| Behaviour layer | integration rules; its own `explain()`; view, operation pages and summary |
| Conditions | raw C# or SQL text, as the code or the database writes it |

## Decisions and constraints

| Decision | Status | What it says |
|---|---|---|
| `conversion_never_guesses` | DECIDED — review round 2026-12-25 | A closed list of C# and SQL forms becomes CEL; every other form leaves the rule without a text and names the form |
| `dsl_or_dsl_gap` | DECIDED — review round 2026-12-25 | A generated rule has either `dsl` (the text) or `dsl_gap` (why there is none); both keys are optional in the format |
| `facts_that_keep_a_text_exact` | DECIDED — review round 2026-12-25 | Additive facts (earlier, chained, filter, falls_through, shared_with) keep a DSL text exact; without them the rule has a gap |
| `five_new_rule_kinds` | DECIDED — review round 2026-12-25 | Failure, transaction and permission join the integration family; limit and correction form the calculation family; ids come from what a rule governs |
| `grammar_details_of_the_rule_dsl` | DECIDED — review round 2026-12-25 | One trigger on the first line, two places for a handler, throw without a name, bare names in every and index, and a list of functions |
| `missing_values_in_the_dsl` | DECIDED — review round 2026-12-25 | A text from a SQL check says `unknown: skip`; a text from C# has no unknown line and the reference states the difference |
| `own_cel_checker` | DECIDED — review round 2026-12-25 | Conditions are checked by an own standard-library parser for a part of CEL, tested against recorded verdicts of the official parser |
| `rule_dsl_modules` | DECIDED — review round 2026-12-25 | The grammar and checker of the rule DSL live in skills/arch/rule_dsl.py, the writer in rule_dsl_text.py, the reference in rule-dsl.md |
| `statements_for_state_kinds` | DECIDED — review round 2026-12-25 | Four additive statements — states, show, index and depends on — write the lifecycle, visibility and state-dependent kinds |

Twelve standing decisions of the repository also apply. None is crossed ([fence records](../decisions.md#fr-1)).

## How it will be built

1. The rule model gets the five kinds, and the shared modules get their first, empty form.
2. The checker: CEL conditions, then statements.
3. The writer: C# and SQL conditions to CEL, then one form for each kind.
4. Both layers call the writer where they make the STE text.
5. The views and the pages show the text.
6. The examples are made again, and the documents are updated.

The full plan is in [phase.md](./phase.md#implementation-plan).

## Requirements & acceptance scenarios

### Requirement R-1: Five new kinds
The rule model SHALL hold 17 kinds: the 12 existing ones, `failure`, `transaction` and `permission` in the integration family, and `limit` and `correction` in the family `calculation`.

#### Scenario: ids of the new kinds
- WHEN a rule of each new kind is made with the subject of its pattern
- THEN the id follows the pattern in `rule-model.md`, `validate` finds no problem, and the ids of the existing examples in `rule-model.md` do not change

### Requirement R-2: STE text for the new kinds
Each new kind SHALL have one fixed STE template that uses only the facts of the rule.

#### Scenario: one sentence for each fact
- WHEN a rule of each new kind, and of each form of it, gets its explanation
- THEN each sentence has at most 20 words outside code and names the call, the condition and what occurs

### Requirement R-3: Checker
The checker SHALL accept a text that follows the grammar and refuse every other text with a message that names the line and the problem.

#### Scenario: CEL verdicts
- WHEN the 62 conditions of the brief are checked
- THEN no condition that the official parser refuses is accepted; each range is refused; each other condition that the official parser accepts is accepted

#### Scenario: statements
- WHEN each statement of the grammar is checked in a rule
- THEN it is accepted; the same rule with a missing part, a wrong indentation, a second trigger, a late `when` without a block, or an unknown word is refused and the message names the line

### Requirement R-4: C# to CEL
The conversion SHALL give the CEL text of a C# condition that has one certain meaning, and a gap for every other one.

#### Scenario: known forms
- WHEN `order!.Status is null`, `!lines.Any()`, `lines.All(l => l.Quantity > 0)`, `price > 10m`, `string.IsNullOrEmpty(name)` and `end.HasValue` are converted
- THEN the results are `order.Status == null`, `!(lines.size() > 0)`, `lines.all(l, l.Quantity > 0)`, `price > 10.0`, `name == null || name == ""` and `end != null`

#### Scenario: unknown forms
- WHEN a condition holds `?.`, `??`, a cast, `new`, `await`, `Contains`, an interpolated text or a method call that is not on the list
- THEN there is no text, and the gap names the form

#### Scenario: request checks
- WHEN an attribute or a validator checks a property that can be missing
- THEN the text accepts a missing value where the framework accepts it; an unknown validator call gives a gap that names it

#### Scenario: checks in a block
- WHEN a validator has a check in a `When`, an `Unless`, a `RuleSet` or an `if`
- THEN the rule has a gap that names the line

### Requirement R-5: SQL to CEL
The conversion SHALL give the CEL text of a SQL condition that has one certain meaning, and a gap for every other one.

#### Scenario: known forms
- WHEN `([Total]>=(0) AND [Total]<=(500))`, `((status_code)::text = 'published'::text)`, `status IN ('a','b')` and `a BETWEEN 1 AND 5` are converted
- THEN the results are `Total >= 0 && Total <= 500`, `status_code == "published"`, `status in ["a", "b"]` and `a >= 1 && a <= 5`

#### Scenario: missing values
- WHEN a check constraint compares a column that can be missing
- THEN the rule has the line `unknown: skip`; it does not when no compared column can be missing

#### Scenario: unknown forms
- WHEN a condition holds `LIKE`, `||`, `CASE`, a comparison with `NULL` or a function that is not on the list
- THEN there is no text, and the gap names the form

#### Scenario: words without parentheses
- WHEN a condition holds `CURRENT_DATE`, `CURRENT_USER` or another SQL function without parentheses
- THEN there is no text, and the gap names the word; the same word in quotes is a column

### Requirement R-6: Every rule has a text or a reason
Each generated rule SHALL have exactly one of `dsl` and `dsl_gap`, and each `dsl` SHALL pass the checker.

#### Scenario: state kinds
- WHEN the domain layer is built from the test codebase
- THEN each kind has the form of the table in Phase 03

#### Scenario: integration kinds
- WHEN the behaviour layer is built from the test codebase
- THEN a gate, a route, a reject, a sequence and a derived argument have the statements of the grammar

#### Scenario: no wrong text
- WHEN the code has an `else if`, a filter on a catch, a `case` that falls through, a value from a caller, or one rule at two places
- THEN the text states the full condition, or the rule has a gap

#### Scenario: any condition
- WHEN random C# and SQL conditions are converted
- THEN each result passes the checker, or it is a gap

#### Scenario: path to a statement
- WHEN the code has an early exit, a loop, a `case`, a condition inside an expression or a list with its own condition around or before a statement
- THEN the text states the conditions that the code has for that statement and no other one, or the rule has a gap; an exit that has its own rule is stated only there

#### Scenario: a list from an earlier statement
- WHEN a loop, or a lambda for each item, uses a list that the method filtered, replaced, filled or emptied in another statement
- THEN the rule has a gap

#### Scenario: a save hook for some rows
- WHEN a save hook changes only rows that it selected with a filter, a number of rows or one row
- THEN the rule has a gap, or its text states the condition; `on X.save` alone stands only for a change of every row

#### Scenario: a value from an index or a range
- WHEN a variable or a loop gets its value from an index or a range, with any expression in it
- THEN the scan ends normally, and each rule has a text or a gap

#### Scenario: a deleted row that does not always stay
- WHEN a save hook keeps a deleted row, but can give it another state after that, or remove it
- THEN the rule has a gap

#### Scenario: a constant with the name of a property
- WHEN a validator compares a property with its own constant, and the request has a property with the name of the constant
- THEN the rule has a gap

#### Scenario: each form of a member
- WHEN a statement is in a member of any form: a body, `=>`, a lambda in it, an accessor, a constructor, an operator or a field
- THEN the scan ends normally, and each rule has a text or a gap

#### Scenario: a check of the value of a variable
- WHEN a statement before the wanted one has the form `x = value ?? throw new E()`
- THEN the text has `require x != null` only when the value is one name, call or index, with its members. A lambda, a query, a calculation or a second variable gives a gap

#### Scenario: a call in a handler that the record does not hold
- WHEN a `catch` or a `finally` has a call that can use a component, or the `try` uses a component, and the record does not hold it
- THEN the `sequence` has a gap

#### Scenario: the end of a branch
- WHEN a branch of an `if` or a `switch` has any form of statement, a line that starts with `#`, or a `default` that is a value
- THEN the `route` has the same branches as when each branch has braces, no such line and another value

#### Scenario: a condition with a word of the DSL
- WHEN a condition of a branch is only a variable with the name `other` or `unknown`
- THEN the `route` has a gap

#### Scenario: code that runs without its name and a bracket
- WHEN a branch or a handler gives an own method or a delegate by its name to another call, or calls a delegate from a list, or a component from a list
- THEN the rule has a gap

#### Scenario: ordinary code next to a call
- WHEN the `try` or the handler also uses a `DbContext`, a row, a transaction, a logger, a clock or a property of a component
- THEN the `sequence` keeps its text

#### Scenario: a lambda parameter with the name of a result
- WHEN an argument is a lambda parameter with the same name as the result of an earlier call
- THEN the `derive` has a gap

#### Scenario: a condition inside an expression
- WHEN a `?`, `??`, `&&` or a query with its own condition stands before the call or the write in one expression, with type arguments, commas or a lambda anywhere between them
- THEN the rule has a gap, or its text states each condition that controls the call or the write

#### Scenario: white space in a text
- WHEN a condition or a value has two spaces or a line break between quotes
- THEN the text of the rule has the same characters, or the rule has a gap; and no configuration value gets into a text with changed white space

#### Scenario: a long comment
- WHEN a method has a comment of many lines between two parts of a statement
- THEN the rules are the same as without the comment, and the scan needs no noticeable extra time

#### Scenario: a value from a call
- WHEN an argument is a local variable whose first value holds a call to a component
- THEN the text says that the name is the result of the call only if the value is exactly that call and the name never gets another value, or the rule has a gap

#### Scenario: an event after a state change
- WHEN a method changes a state and sends an event
- THEN the text connects them only if the change always occurs before the event and is the last change of that property, or the rule has a gap

#### Scenario: code that the text cannot show
- WHEN a `try` holds another `try` or a `throw`, a configuration is in an `if`, a lambda is the value of a variable, or a method compares a state in a form that is not read
- THEN the rule has a gap that says why

#### Scenario: any method body
- WHEN a method body is made at random from `if`, `else`, `switch`, loops and exits
- THEN for each combination of its conditions, the text of a state change is true when the statement runs and false when it does not run, or the rule has a gap

#### Scenario: a second catch
- WHEN a `catch` has an earlier clause on the same `try`, throws only sometimes, or protects a call that has its own condition
- THEN the rule has a gap

#### Scenario: two definitions
- WHEN the database and the code define one check in different ways
- THEN the rule has a gap

### Requirement R-7: DSL text for the new kinds
A rule of a new kind SHALL get its DSL text from its facts.

#### Scenario: each form
- WHEN a failure that is returned, ignored, translated or retried, an atomic and a not atomic transaction, both forms of permission, a limit and a correction are written
- THEN each text passes the checker and holds the facts

### Requirement R-8: Two columns in the views
The domain view and the behaviour view SHALL show the STE text and the DSL text of each rule next to each other.

#### Scenario: domain view
- WHEN the domain view is rendered
- THEN each rule row has the STE cell, then the DSL cell; a lifecycle and a grouped default show their text too; a gap shows its reason; there is no script

#### Scenario: behaviour view
- WHEN the behaviour view is rendered
- THEN the same, and each row keeps its anchor, its operations and its links

#### Scenario: narrow screen
- WHEN the window is narrower than 900 px
- THEN the style puts the cells of a rule below each other, each with its label

### Requirement R-9: Pages
The entity pages, the operation pages and the two summaries SHALL show the DSL text or its reason.

#### Scenario: pages of the test codebase
- WHEN the pages are written
- THEN each rule of the page has its text in a fenced block, or its reason

### Requirement R-10: Older files
A rule without `dsl` and `dsl_gap` SHALL stay valid.

#### Scenario: older model
- WHEN a model without the two keys is validated, rendered and written as pages
- THEN no problem and no error; the cell shows "—"

### Requirement R-11: Examples
The four examples SHALL be regenerated with their `make_sample.py`.

#### Scenario: the samples
- WHEN the samples are compared with a new run
- THEN they are equal; the domain and behaviour samples show the DSL text of each rule; the data-store and components layers do not change

### Requirement R-12: Documentation
The documents SHALL describe the kinds, the keys and the grammar.

#### Scenario: one source
- WHEN `rule-model.md` and `rule-dsl.md` are read
- THEN the first names all 17 kinds with an id example for the new ones, `dsl` and `dsl_gap`; the second names each statement, function and action, and each of its examples passes the checker

