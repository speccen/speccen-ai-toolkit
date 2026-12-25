---
type: Phase
phase: "04 — Specification"
status: COMPLETE
description: Six-phase plan — model and seams, checker, writer, layers, views and pages, examples and documents; 12 requirements; 19 proof-1 and 1 proof-2 tests, all with a mutant check
---

<a id="phase-top"></a>
# Rule DSL column — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Requirement | Status | Evidence |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="implementation-plan"></a>
## Implementation Plan

### Proposed Changes Summary

**Files to be created**

| File | Purpose |
|---|---|
| `skills/arch/rule_dsl.py` | The grammar: `cel(text)` and `check(text)` return the problems, `parse(text)` the statements ([DD-3](../decisions.md#dd-3), [DD-7](../decisions.md#dd-7)) |
| `skills/arch/rule_dsl_text.py` | The writer: `from_csharp`, `from_sql`, `text(rule, …)`, `explanation(rule)` ([DD-9](../decisions.md#dd-9), [DD-15](../decisions.md#dd-15)) |
| `skills/arch/rule-dsl.md` | The grammar for people and agents |
| `tests/arch-ontology/test_rule_dsl.py`, `tests/arch-ontology/fixtures/rule-dsl/cel_verdicts.jsonl` | T-1 to T-20 and the recorded verdicts |

**Files to be modified**

| File | Change |
|---|---|
| `skills/arch/rule_model.py`, `skills/arch/rule-model.md` | Five kinds, one family, ids, facts, `dsl` and `dsl_gap` ([DD-6](../decisions.md#dd-6)) |
| `…-domain/scripts/scan_domain.py`, `…-behaviour/scripts/scan_behaviour.py` | The additive facts of [DD-13](../decisions.md#dd-13) |
| `…-domain/scripts/domain_model.py`, `…-behaviour/scripts/behaviour_model.py` | Call the writer next to `explain()`; pages and summaries |
| `…-domain/scripts/render_domain_view.py`, `…-behaviour/scripts/render_behaviour_view.py` | The two columns ([DD-10](../decisions.md#dd-10)) |
| both `SKILL.md`, `README.md`, `ARCHITECTURE.md`, `skills/sdd/sdd-governing-workflow/references/system-ontology.md`, `examples/README.md` | The kinds, the keys and the column |
| `tests/arch-ontology/test_ontology_navigation.py` | The two snapshots ignore `dsl` and `dsl_gap`, as they ignore `state_changes`; nothing else changes |
| `tests/arch-ontology/test_domain_ontology.py`, `test_behaviour_ontology.py` | Only where an assertion reads the old table heads; never weakened |
| `examples/*-ontology/ontology/**` | Made again |

**Files to be deleted:** none. **New patterns:** a small parser for conditions. **Patterns replaced:** the columns "Explanation" and "Statement" become one. **Data stores whose structure changes:** None.

### Target-State Execution Flow

```
   ┌──────────────────────────────┐
   │ build(): rules with facts    │
   └──────────────┬───────────────┘
                  ▼
   ┌──────────────────────────────┐
   │ explanation (STE), as today  │
   └──────────────┬───────────────┘
                  ▼
   ┌──────────────────────────────┐   a form that is not on the list
   │ rule_dsl_text.text(rule)     ├───────────────────────────┐
   └──────────────┬───────────────┘                           │
                  ▼                                           │
   ┌──────────────────────────────┐   a problem               │
   │ rule_dsl.check(text)         ├───────────────────────────┤
   └──────────────┬───────────────┘                           ▼
                  ▼ no problem                    ┌───────────────────────┐
   ┌──────────────────────────────┐               │ rule["dsl_gap"]: why  │
   │ rule["dsl"]                  │               └───────────┬───────────┘
   └──────────────┬───────────────┘                           │
                  ▼                                           │
   ┌──────────────────────────────┐◄──────────────────────────┘
   │ leak check, view, pages      │
   └──────────────────────────────┘
```

Changed: the two steps after the STE text. [Current-state flow](../phase-02-code-analysis/phase.md#code-analysis).

### Strategy Evaluation

| Strategy | Impact | Risk | Complexity | Verdict |
|---|---|---|---|---|
| Parse the C# or SQL condition and write CEL from the parts | ★★★★★ | Low: an unknown form stops the conversion | Medium | ✅ Selected |
| Replace text with patterns | ★★★☆☆ | High: a form that is not known stays in the text | Low | ❌ Not selected |
| Let an agent write the text | ★★★☆☆ | High: a guess, and a different text on each run | Low | ❌ Not selected |

<a id="interview"></a>
#### Interview

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 04/1 | Which facts must a record get so that its DSL text is not wrong? | — | binding — record as ADR: additive keys, written only where they apply: `earlier` on a gate (the conditions of the earlier branches), `chained` on a guard of a transition (an `else if`), `filter` on a catch sequence, `falls_through` on a branch of a route and `shared_with` on a gate. No id changes. Where the facts still do not hold the full condition, the rule has `dsl_gap`. A rule that the code holds at several places, while the record keeps the details of one, has `dsl_gap` too | delegate: as proposed — basis: DD-9; brief: "Never guess"; `2026-12-14.format_changes_stay_additive` — [DD-13](../decisions.md#dd-13) — ADR [2026-12-24.facts_that_keep_a_text_exact](../adrs/2026-12-24.facts_that_keep_a_text_exact.md) |
| 04/2 | Which details does the grammar need that the brief does not state? | — | binding — record as ADR: the first line is `on`, `every`, `states`, `show`, `index`, `allow` or `deny`, and there is one such line. A handler (`on exception`, `on fault`, `always`) in the block of a call belongs to that call; at the level of the calls it applies to all the calls above it. `throw` without a name, in a handler, throws the same exception again; a handler without `throw` stops it. In `every` and `index`, a name without a prefix is a property or a column of the entity. `stored` is the row as the database holds it. A comment starts with `//`. The functions and actions in use are listed in `rule-dsl.md` | delegate: as proposed — basis: brief, conventions 1 to 6; DD-5 — [DD-14](../decisions.md#dd-14) — ADR [2026-12-24.grammar_details_of_the_rule_dsl](../adrs/2026-12-24.grammar_details_of_the_rule_dsl.md) |
| 04/3 | Where are the STE templates of the five new kinds? | — | in `rule_dsl_text.py`, function `explanation(rule)`. Both layers call it for a kind that they do not write themselves | delegate: as proposed — basis: DD-3; `2026-12-19.shared_rule_model_module` — [DD-15](../decisions.md#dd-15) |
| 04/4 | Which scenarios define done? | — | the scenarios of R-1 to R-12 in the [specification](./specification.md) | delegate: as proposed — basis: DD-1; brief, "What to deliver" — [DD-16](../decisions.md#dd-16) |

<a id="adrs-raised"></a>
## ADRs raised in this phase

| ADR | Status | Reach | Decision |
|---|---|---|---|
| [2026-12-24.facts_that_keep_a_text_exact](../adrs/2026-12-24.facts_that_keep_a_text_exact.md#decision) | PENDING | B-1 | Additive facts (earlier, chained, filter, falls_through, shared_with) keep a DSL text exact; without them the rule has a gap |
| [2026-12-24.grammar_details_of_the_rule_dsl](../adrs/2026-12-24.grammar_details_of_the_rule_dsl.md#decision) | PENDING | B-1 | One trigger on the first line, two places for a handler, throw without a name, bare names in every and index, and a list of functions |

### Implementation Phases

#### Phase 1: Model, seams and failing tests ✅

**Why:** The new modules must exist before a test can fail for the right reason. — source: DD-3, DD-6; governing skill → Tests

##### 1.1 Seams
- [x] [seam] `skills/arch/rule_dsl.py` with `cel`, `check`, `parse`, and `skills/arch/rule_dsl_text.py` with `Gap`, `from_csharp`, `from_sql`, `text`, `explanation`; each raises `NotImplementedError`.
- [x] [seam] `skills/arch/rule-dsl.md` with its title only.

##### 1.2 Failing Proof tests
- [x] Write T-1 to T-20 from the Test Plan and the scenarios; run them; each is red for the right reason.

##### 1.3 Rule model
- [x] Add the five kinds and the family `calculation` to `FAMILIES`.

##### 1.4 Build and Validate
- [x] The existing suites pass; T-1 passes except for its part in `rule-model.md`.

#### Phase 2: Checker ✅

**Why:** Every text is checked, so the checker comes before the writer. — source: DD-7, DD-14

##### 2.1 `rule_dsl.py`
- [x] A lexer for one line, with strings and their escapes, numbers, names, operators and comments.
- [x] A parser for the part of CEL in `rule-dsl.md`; reserved words, ranges, macros with a wrong shape and a deep nesting are refused.
- [x] A parser for the statements with blocks by indentation; one trigger; `when` without a block only at the top.
- [x] A command line that checks a text file or a `domain.json` / `behaviour.json`.

##### 2.2 Build and Validate
- [x] T-3 and T-4 pass.

#### Phase 3: Writer ✅

**Why:** The conversion is the difficult part and has no use of a layer, so it is built and tested alone. — source: [Phase 02](../phase-02-code-analysis/phase.md#code-analysis), DD-8, DD-9

##### 3.1 `rule_dsl_text.py`
- [x] `from_csharp` and `from_sql`: a parser for each, that writes CEL with the parentheses it needs.
- [x] Attributes and validators.
- [x] One form for each of the 17 kinds, and the STE templates of the five new ones.
- [x] `text(rule, …)` checks its own result; a problem becomes a gap.

##### 3.2 Build and Validate
- [x] T-2, T-5 to T-9, T-13 and T-14 pass.

#### Phase 4: Layers ✅

**Why:** The layers give the facts that the writer needs. — source: DD-4, DD-13

##### 4.1 Facts
- [x] `scan_domain.py`: `chained` on a guard. `scan_behaviour.py`: `filter` on a catch, `falls_through` on a case.
- [x] `behaviour_model.py`: `earlier`, `shared_with`, `filter`, `falls_through` on the records, only where they apply. A case that falls through gets the calls of the case that it reaches, so that the STE text is right too.

##### 4.2 Texts
- [x] Both `build()` functions set `dsl` or `dsl_gap` after `explanation`; both `explain()` functions use `rule_dsl_text.explanation` for the new kinds.
- [x] `test_ontology_navigation.py`: the snapshots ignore the two keys.

##### 4.3 Build and Validate
- [x] T-10, T-11 and T-12 pass; the existing suites pass, except the samples.

#### Phase 5: Views and pages ✅

**Why:** The two columns are what the reader asked for. — source: brief, "What to deliver" 4; DD-10, DD-12

##### 5.1 Views
- [x] Both views: the columns "Simplified Technical English" and "DSL"; labels on the cells and one media query for the narrow screen; lifecycle figures and grouped defaults show their text.

##### 5.2 Pages
- [x] Entity pages: a fenced block at each rule. Operation pages: the section "Rules in the DSL". Summaries: a block for each kind.

##### 5.3 Build and Validate
- [x] T-15 to T-18 pass; the views are looked at in a browser, light and dark, wide and narrow.

#### Phase 6: Examples and documents ✅

**Why:** The samples and the documents show the final result, so they come last. — source: brief, "What to deliver" 5 and 6

##### 6.1 Documents
- [x] `rule-dsl.md`, `rule-model.md`, both `SKILL.md`, `README.md`, `ARCHITECTURE.md`, `system-ontology.md`, `examples/README.md`.

##### 6.2 Examples
- [x] Run the four `make_sample.py`; list the files that change and look at each kind of change.

##### 6.3 Build and Validate
- [x] T-1 to T-20 and all the suites pass; `scripts/check_guardrails.py` passes.
- [x] A check outside the repository: every text of the samples goes through the official CEL parser.

### Risk Mitigation

| Risk | Impact | Mitigation |
|---|---|---|
| A text looks exact but is wrong | High | parse, never replace; a closed list; DD-13; T-6, T-9, T-12, T-13 |
| The checker accepts what the official parser refuses | High | T-3; a comparison with the official parser outside the repository, on random conditions |
| Many rules get a gap in a real codebase | Medium | the gap names the form, so the list can grow; the count is reported |
| The wide table is hard to read | Medium | one STE column instead of two; the narrow layout; a look in the browser |
| A configuration value reaches a text | High | the texts use only facts of the record; the leak check of both layers runs after them |

<a id="test-plan"></a>
### Test Plan

Test Plan — kind feature, profile default, level full.

| ID | Target | Type | Class | Traces to | When | Retire when | What must be true |
|---|---|---|---|---|---|---|---|
| T-1 | rule model | unit | proof-1 | R-1 | first | — | the 17 kinds in 3 families; an id of each new kind follows its pattern and the record is valid; the id examples of the existing kinds in `rule-model.md` are unchanged |
| T-2 | STE templates of the new kinds | unit | proof-1 | R-2 | first | — | each form of the five kinds gives sentences of at most 20 words that name its facts |
| T-3 | CEL conditions | unit | proof-1 | R-3 | first | — | the 62 recorded verdicts: refused by the official parser → refused; ranges → refused; every other accepted one → accepted |
| T-4 | statements | unit | proof-1 | R-3 | first | — | each statement of the grammar is accepted; a list of wrong texts is refused, each message names its line |
| T-5 | C# conditions, known forms | unit | proof-1 | R-4 | first | — | the table of C# forms and their CEL text |
| T-6 | C# conditions, unknown forms | unit | proof-1 | R-4 | first | — | each unknown form gives a gap that names it |
| T-7 | attributes and validators | unit | proof-1 | R-4 | first | — | each attribute and each known validator call has its condition, with the missing value as the framework treats it; an unknown call gives a gap |
| T-8 | SQL conditions, known forms | unit | proof-1 | R-5 | first | — | the table of SQL forms and their CEL text; `unknown: skip` only when a compared column can be missing |
| T-9 | SQL conditions, unknown forms | unit | proof-1 | R-5 | first | — | each unknown form gives a gap that names it |
| T-10 | domain layer of the test codebase | integration | proof-1 | R-6, witness of T-13 | first | — | the exact text of a rule of each state kind; exactly one of the two keys on each rule |
| T-11 | behaviour layer of the test codebase | integration | proof-1 | R-6 | first | — | the exact text of a rule of each integration kind; exactly one of the two keys on each rule |
| T-12 | code that could give a wrong text | integration | proof-1 | R-6 | first | — | `else if`, catch filter, fall-through, value from a caller, one rule at two places: the full condition or a gap |
| T-13 | random conditions | property | proof-2 | R-6 | first | — | for 2000 generated C# and SQL conditions, the text passes the checker or the conversion gives a gap — witness: T-10 |
| T-14 | DSL text of the new kinds | unit | proof-1 | R-7 | first | — | each form passes the checker and holds its facts |
| T-15 | domain view | integration | proof-1 | R-8 | first | — | each rule has the STE cell and then the DSL cell or its reason; lifecycle and grouped default too; labels for the narrow screen; no script |
| T-16 | behaviour view | integration | proof-1 | R-8 | first | — | the same, with the anchor and the operations in the row |
| T-17 | pages and summaries | integration | proof-1 | R-9 | first | — | each rule of an entity page, an operation page and a summary has its fenced text or its reason |
| T-18 | older model | integration | proof-1 | R-10 | first | — | a model without the two keys is valid and renders in both views and on all pages |
| T-19 | samples | integration | proof-1 | R-11 | first | — | each rule of the stored domain and behaviour samples has one of the two keys, each text passes the checker, and the stored views show it |
| T-20 | documents | unit | proof-1 | R-12 | first | — | `rule-model.md` names the 17 kinds and the two keys; `rule-dsl.md` names each statement word, function and action; each fenced example of it passes the checker |
| T-21 | path to a statement | integration | proof-1 | R-6, witness of T-23 | first | — | the inputs of F-1.1, F-1.2, F-1.6, F-1.10 and F-1.11: the exact text or a gap that names the reason |
| T-22 | catch blocks, validators, derived arguments | integration | proof-1 | R-4, R-6 | first | — | the inputs of F-1.3, F-1.4, F-1.5, F-1.8 and F-1.9: the exact text or a gap |
| T-23 | random method bodies | property | proof-2 | R-6 | first | — | for each combination of the conditions, the text is true exactly when the statement runs, or the rule has a gap — witness: T-21 |
| T-24 | SQL functions without parentheses, two definitions of a check | integration | proof-1 | R-5, R-6 | first | — | the inputs of F-1.7 and F-1.12: a gap that names the reason; the word in quotes is a column |
| T-25 | configuration values with escaped characters | integration | proof-1 | R-6 | first | — | a value with a backslash that a condition compares stops the run, and nothing is written |
| T-26 | a value from a call | integration | proof-1 | R-6 | first | — | the inputs of F-2.1, a name with two declarations, and a name that changes in a loop: a gap with the reason; the plain, awaited and `ConfigureAwait` forms: the exact text |
| T-27 | more forms of a path | integration | proof-1 | R-6 | first | — | the inputs of F-2.2, F-2.6, F-2.10 and F-2.11: the exact text or a gap that names the reason |
| T-28 | request checks through the scanners | integration | proof-1 | R-4 | first | — | the inputs of F-2.3 and F-2.12: a missing value passes or not, as the framework does it |
| T-29 | checks and events after other statements | integration | proof-1 | R-6 | first | — | the inputs of F-2.4, F-2.5 and F-2.13, a state that is written two times, an event before the change: the exact text or a gap |
| T-30 | code that the text cannot show | integration | proof-1 | R-6 | first | — | the inputs of F-2.7, F-2.8, F-2.14 and F-2.16, a `try` in a `try`, a `throw` that its own `catch` takes: a gap; a value with a tab stops the run |
| T-31 | an object that is not certainly the entity | integration | proof-1 | R-6 | first | — | a request with the same property, one name for two entities, a query that goes to another entity, a hidden change before an event, writes after a save, a new object in a save hook, an owned type, a default that EF Core calculates one time, a check from parts: a gap that names the reason; a certain object: the exact text |
| T-32 | a call that is not certainly the component | integration | proof-1 | R-4, R-6 | first | — | a branch with an unknown call, a component with two classes, a variable with the name of a component, two operations with one name, a task that the `try` does not wait for, an own member with the name of a .NET member, request checks that .NET does in another way: a gap that names the reason; `skip` only when no call can use a component; calls in the order of the code |
| T-33 | a condition inside an expression | integration | proof-1 | R-6, witness of T-34 | first | — | the inputs of F-3.1 and F-3.8 in both layers, with type arguments, a query, a declaration of two variables and a lambda of an unknown method: a gap; the same forms without a condition: the exact text |
| T-34 | random expressions | property | proof-2 | R-6 | first | — | for generated expressions with a call in them: when a value in the expression decides whether the call runs, the rule has a gap — witness: T-33 |
| T-35 | white space in a text | integration | proof-1 | R-6 | first | — | the inputs of F-3.3: two spaces stay two spaces in a condition, a value and a pattern; a text of two lines gives a gap; the ids do not change; a configuration value with two spaces or a line break stops the run |
| T-36 | exits, hidden calls and times | integration | proof-1 | R-4, R-6 | first | — | the inputs of F-3.4 to F-3.7: a gap that names the reason |
| T-37 | a long comment | integration | proof-1 | R-6 | first | — | the input of F-3.2 with twenty lines of comment, at each place of a statement: the same rules, and the scan stays below ten seconds |
| T-38 | a list from an earlier statement | integration | proof-1 | R-6 | first | — | the inputs of F-4.1 outside a save hook, in both layers: a list that is filtered, replaced, filled or emptied before a `foreach`, a `for` or a `ForEach`: a gap; a list that another method, a parameter or a property gives, and one with `Include` or `OrderBy`: the exact text |
| T-39 | a save hook for some rows | integration | proof-1 | R-6 | first | — | the inputs of F-4.1 and of the own checks: `Where`, `Take`, `First`, `SingleOrDefault`, a list with removals: a gap; every row, directly and through a variable: the exact text |
| T-40 | a throw in an earlier lambda | integration | proof-1 | R-6 | first | — | the inputs of F-4.3 in both layers: a gap that names the reason |
| T-41 | a method with a line break and a comment at each place | integration | proof-1 | R-6 | first | — | the input of F-4.2 and the methods of the test codebase, with line breaks and comments between all parts: the same rules, and the scan stays below ten seconds |
| T-42 | many forms of an expression at each place | integration | proof-1 | R-6 | first | — | the inputs of F-5.1, and other expressions with an index, a range, a call, a cast, a pattern or a lambda, as the list of a loop, the value of a variable and the receiver, in both layers and in a save hook: the scan ends, and each rule has a text or a gap |
| T-43 | a deleted row that does not always stay | integration | proof-1 | R-6 | first | — | the inputs of F-5.2: another state later, a state with a condition in its value, `Remove`: a gap; the usual hook, and one with a condition around the block: the exact text |
| T-44 | a constant with the name of a property | integration | proof-1 | R-6 | first | — | the inputs of F-5.4: a gap; a constant with another name, a property through the lambda and an enum value: the exact text |
| T-45 | many loops in one method | integration | proof-1 | R-6 | first | — | a method with 120 loops: the scan ends in less than 30 seconds (added during the implementation, Deviation 4) |
| T-46 | each form of statement in each form of a member | integration | proof-1 | R-6 | first | — | the inputs of F-6.1, and 32 forms of statements in 39 forms of a member, in both layers: the scan ends; and through the complete layer, each rule has a text or a gap, and a statement in a lambda after `=>` has a gap |
| T-47 | a check of the value of a variable | integration | proof-1 | R-6 | first | — | the inputs of F-7.1 and seven more give a gap; eleven forms of one value give the right `require`; in both layers |
| T-48 | a call in a handler that the record does not hold | integration | proof-1 | R-6 | first | — | the inputs of F-7.2: ten forms of a hidden call in a `catch`, a `finally` and a `try` give a gap; a logger and calls of .NET do not |
| T-49 | where a branch ends | integration | proof-1 | R-6 | first | — | the inputs of F-7.3, F-7.4 and F-7.6: 21 forms of a statement in four places give the same route with and without braces; lines with `#` and a `default` value change nothing |
| T-50 | a condition with a word of the DSL | integration | proof-1 | R-6 | first | — | the inputs of F-7.5: `other` and `unknown` alone give a gap; a longer condition with these names has a text |
| T-51 | code that runs without its name and a bracket | integration | proof-1 | R-6 | first | — | the inputs of F-8.1 and F-8.4: 35 forms in a branch, a `catch` and a `finally` give a gap; 14 plain forms keep the exact text |
| T-52 | ordinary code next to a call | integration | proof-1 | R-6 | first | — | the inputs of F-8.2: eight forms in a `try` and nine in a `catch` keep the exact text; 15 forms with a possible component call still give a gap |
| T-53 | a lambda parameter with the name of a result | integration | proof-1 | R-6 | first | — | the inputs of F-8.3: six forms of a lambda, three of a query, a pattern and two pairs in a `foreach` give a gap; another name, and one variable, keep the text |
| T-54 | a long chain of type arguments | integration | proof-1 | R-6 | first | — | the input of F-8.5 with 28 parts: the pattern ends within ten seconds, with the right answer |

Mutant checks: required T-1 to T-54.

Behaviours to cover: each refusal with its message (T-4), each gap with its reason (T-6, T-7, T-9, T-12), missing values (T-7, T-8), and an older file (T-18). No `safety-net` row: the durable tests of `test_ontology_navigation.py` already compare every rule record with a snapshot, and they stay.

<a id="not-covered"></a>
**Not covered:** the look of the views (looked at in a browser, not by a test); types in CEL, for example a whole number added to a decimal one (the checker reads the form only); conditions that the scanners do not find; new detection for the five kinds; how a markdown program shows the pages.

**Coverage intent:** each requirement has its Proof test; the refusals and the gaps have the most weight. No numeric target.

### Deviations Protocol

> "Any deviation from this Implementation Plan during Phase 05 must be:
> 1. Stopped immediately
> 2. Documented in `phase-05-implementation/phase.md` under the `deviations` anchor
> 3. Reviewed by the Architect before implementation continues"

In this factory run the delegate decides a deviation that changes how, never what.

<a id="retrospective-repair-1"></a>
## Retrospective repair 1

Trigger: F-1.1 to F-1.7 of [iteration 1](../phase-07-retrospective/retrospective-1.md). Decisions: [DD-18](../decisions.md#dd-18) to [DD-25](../decisions.md#dd-25). No requirement, scenario or test becomes weaker; six scenarios and five tests are new.

**Files to be created**

| File | Purpose |
|---|---|
| `skills/arch/csharp_path.py` | Reads the statements of a C# method body and gives the conditions of the path to a statement, or the reason why the code does not show them |

**Files to be modified**

| File | Change |
|---|---|
| `…-domain/scripts/scan_domain.py` | uses `csharp_path.py`; `_path` and `_around` go away |
| `…-behaviour/scripts/scan_behaviour.py` | paths, catch blocks and validators from `csharp_path.py` |
| `…-domain/scripts/domain_model.py`, `…-behaviour/scripts/behaviour_model.py` | give the new facts to the writer |
| `skills/arch/rule_dsl_text.py`, `skills/arch/rule_dsl.py` | F-1.7, F-1.9, F-1.12, F-1.16, F-1.17, F-1.18 |
| the leak check of both layers | also the escaped form of a value |
| `skills/arch/rule-dsl.md`, `ARCHITECTURE.md`, samples | say what the code does |
| `tests/arch-ontology/test_rule_dsl.py` | T-21 to T-25; more inputs in T-3 and T-6 |

### Repair phase 1 — Failing tests

- [x] Write T-21 to T-25; each is red for the right reason.

### Repair phase 2 — Code

- [x] `csharp_path.py` and both scanners.
- [x] The writer, the checker, the leak check.
- [x] Each input of the report gives a right text or a gap; the time for a long method is near the time before this change.

### Repair phase 3 — Documents, samples and checks

- [x] `rule-dsl.md` and `ARCHITECTURE.md`; all four `make_sample.py`.
- [x] All suites, the guardrail check, the mutant checks of T-21 to T-25 and of the tests whose code changed.

<a id="retrospective-repair-2"></a>
## Retrospective repair 2

Trigger: F-2.1 to F-2.5 of [iteration 2](../phase-07-retrospective/retrospective-2.md). Decisions: [DD-27](../decisions.md#dd-27) to [DD-32](../decisions.md#dd-32). No requirement, scenario or test becomes weaker; three scenarios and five tests are new. This is the last repair of the budget.

**Files to be modified**

| File | Change |
|---|---|
| `skills/arch/csharp_path.py` | F-2.2, F-2.6, F-2.10, F-2.11 |
| `…-domain/scripts/scan_domain.py`, `domain_model.py` | F-2.4, F-2.5, F-2.7, F-2.8, F-2.13, F-2.16 |
| `…-behaviour/scripts/scan_behaviour.py`, `behaviour_model.py` | F-2.1, F-2.3; a `try` or a `throw` in a `try` |
| `skills/arch/rule_dsl_text.py` | the gaps, F-2.12 |
| the leak check of both layers | F-2.14 |
| `skills/arch/rule-dsl.md`, samples | F-2.15 and the new gaps |
| `tests/arch-ontology/test_rule_dsl.py` | T-26 to T-30; `case … when` and checks between statements in T-23 |

### Second repair, phase 1 — Failing tests

- [x] Write T-26 to T-30; each is red for the right reason. T-31 and T-32 came later → [Deviation 2](../phase-05-implementation/phase.md#deviations).

### Second repair, phase 2 — Code

- [x] The scanners, the models, the writer, the leak check.
- [x] Each input of both reports gives a right text or a gap.

### Second repair, phase 3 — Documents, samples and checks

- [x] `rule-dsl.md`; all four `make_sample.py`.
- [x] All suites, the guardrail check, the mutant checks of T-26 to T-30 and of the tests whose code changed; random methods with other seeds.

<a id="retrospective-repair-3"></a>
## Retrospective repair 3

Trigger: F-3.1 of [iteration 3](../phase-07-retrospective/retrospective-3.md), after the Architect let the work go on. The configuration allows two repairs; this one is above it. Decisions: [DD-34](../decisions.md#dd-34) to [DD-39](../decisions.md#dd-39). No requirement, scenario or test becomes weaker; three scenarios and five tests are new.

The three reviews found the same kind of defect: a list of the forms that are not certain, with a form missing. This repair turns the two lists that decide about an expression around: what is not known gives a gap.

**Files to be modified**

| File | Change |
|---|---|
| `skills/arch/csharp_path.py` | F-3.1, F-3.2, F-3.6, F-3.7, F-3.8; one function that makes white space shorter |
| `…-domain/scripts/scan_domain.py`, `inspect_domain.py` | F-3.3, F-3.9 |
| `…-behaviour/scripts/scan_behaviour.py`, `behaviour_model.py`, `inspect_behaviour.py` | F-3.3, F-3.4, F-3.9 |
| `skills/arch/rule_dsl_text.py` | F-3.5; the gap for a text of two lines |
| `skills/arch/rule-dsl.md`, samples | the known methods for a lambda, texts in SQL without regard to capital letters |
| `tests/arch-ontology/test_rule_dsl.py` | T-33 to T-37 |

### Third repair, phase 1 — Failing tests

- [x] Write T-33 to T-37; each is red for the right reason.

### Third repair, phase 2 — Code

- [x] The path module, the scanners, the models, the writer, the leak check.
- [x] Each input of the three reports gives a right text or a gap.

### Third repair, phase 3 — Documents, samples and checks

- [x] `rule-dsl.md`; all four `make_sample.py`.
- [x] All suites, the guardrail check, all mutant checks, random methods and expressions with other seeds, the time for a long method.

<a id="retrospective-repair-4"></a>
## Retrospective repair 4

Trigger: F-4.1 of [iteration 4](../phase-07-retrospective/retrospective-4.md). The Architect asked to continue the work until it is finished; the repair is above the two of the configuration. Decisions: [DD-41](../decisions.md#dd-41) to [DD-44](../decisions.md#dd-44). No requirement, scenario or test becomes weaker; two scenarios and four tests are new, and T-23 gets more kinds of statement.

**Files to be modified**

| File | Change |
|---|---|
| `skills/arch/csharp_path.py` | F-4.1 (the list of a loop and of a lambda), F-4.3 |
| `…-domain/scripts/scan_domain.py`, `domain_model.py` | F-4.1 (rows of a save hook), F-4.2 |
| `…-behaviour/scripts/scan_behaviour.py` | F-4.2 |
| `skills/arch/rule_dsl_text.py` | the gap for a save hook |
| `skills/arch/rule-dsl.md`, samples | the limit about a list, the known steps |
| `tests/arch-ontology/test_rule_dsl.py` | T-38 to T-41, more statements in T-23 |

### Fourth repair, phase 1 — Failing tests

- [x] Write T-38 to T-41 and the new statements of T-23; each is red for the right reason.

### Fourth repair, phase 2 — Code

- [x] The path module, the scanners, the model, the writer.
- [x] Each input of the four reports gives a right text or a gap.

### Fourth repair, phase 3 — Documents, samples and checks

- [x] `rule-dsl.md`; all four `make_sample.py`.
- [x] All suites, the guardrail check, all mutant checks, random methods and expressions with other seeds, the time for a long method.

<a id="retrospective-repair-5"></a>
## Retrospective repair 5

Trigger: F-5.1 of [iteration 5](../phase-07-retrospective/retrospective-5.md), on the same go of the Architect as repair 4. Decisions: [DD-45](../decisions.md#dd-45) to [DD-47](../decisions.md#dd-47). F-5.3 is one more input for [DD-41](../decisions.md#dd-41). No requirement, scenario or test becomes weaker; three scenarios and three tests are new, and T-38 gets three more inputs.

**Files to be modified**

| File | Change |
|---|---|
| `…-domain/scripts/scan_domain.py` | F-5.1 (names in patterns), F-5.2 (a later state, `Remove`) |
| `…-domain/scripts/domain_model.py` | F-5.2 (the exact value) |
| `skills/arch/csharp_path.py` | F-5.3 |
| `skills/arch/rule_dsl_text.py`, `skills/arch/rule-dsl.md` | F-5.4 |
| `tests/arch-ontology/test_rule_dsl.py` | T-42 to T-44, more inputs in T-38 |

### Fifth repair, phase 1 — Failing tests

- [x] Write T-42 to T-44 and the new inputs of T-38; each is red for the right reason.

### Fifth repair, phase 2 — Code

- [x] The scanner, the model, the path module, the writer and the reference.
- [x] Each input of the five reports gives a right text or a gap.

### Fifth repair, phase 3 — Samples and checks

- [x] All four `make_sample.py`; all suites, the guardrail check, all mutant checks, random methods with other seeds, the time for a long method.

<a id="retrospective-repair-6"></a>
## Retrospective repair 6

Trigger: F-6.1 of [iteration 6](../phase-07-retrospective/retrospective-6.md), on the same go of the Architect as repair 4. Decision: [DD-49](../decisions.md#dd-49). No requirement, scenario or test becomes weaker; one scenario and one test are new.

**Files to be modified**

| File | Change |
|---|---|
| `skills/arch/csharp_path.py` | F-6.1 |
| `tests/arch-ontology/test_rule_dsl.py` | F-6.4: T-46 |

### Sixth repair, phase 1 — Failing test

- [x] Write T-46; it is red for the right reason.

### Sixth repair, phase 2 — Code

- [x] The path module.

### Sixth repair, phase 3 — Samples and checks

- [x] All four `make_sample.py`; all suites, the guardrail check, all mutant checks, random methods with other seeds; a scan of all forms with each kind of type.

<a id="retrospective-repair-7"></a>
## Retrospective repair 7

Trigger: F-7.1 to F-7.7 of [iteration 7](../phase-07-retrospective/retrospective-7.md). The review round chose to correct them before the merge ([log](../log.md), question R/1). The corrections follow the recommendations of the review and the decisions [conversion_never_guesses](../adrs/2026-12-24.conversion_never_guesses.md) and [facts_that_keep_a_text_exact](../adrs/2026-12-24.facts_that_keep_a_text_exact.md), so no new decision is open. No requirement, scenario or test becomes weaker; four scenarios and four tests are new.

**Files to be modified**

| File | Change |
|---|---|
| `skills/arch/csharp_path.py` | F-7.1: a closed form for the value before `?? throw`; F-7.3, F-7.4: the reader gives the end of a statement and the labels of a `switch` |
| `skills/arch/arch-ontology-components-domain/scripts/scan_domain.py` | F-7.3, F-7.4, F-7.6: `_chains` uses the reader |
| `skills/arch/arch-ontology-components-behaviour/scripts/scan_behaviour.py`, `behaviour_model.py` | F-7.2: both results of `_hidden` for a handler, `this.` before a component, and the first result for a `try` |
| `skills/arch/rule_dsl_text.py` | F-7.5 |
| `skills/arch/rule-dsl.md` | the reasons for a gap |
| `tests/arch-ontology/test_rule_dsl.py` | F-7.7: T-47 to T-50 |

### Seventh repair, phase 1 — Failing tests

- [x] Write T-47 to T-50; each is red for the right reason.

### Seventh repair, phase 2 — Code

- [x] The path module, the two scanners, the behaviour model and the writer.
- [x] The reference `rule-dsl.md`.

### Seventh repair, phase 3 — Samples and checks

- [x] All four `make_sample.py`; all suites, the guardrail check, all mutant checks, random methods with other seeds; a scan of all forms with each kind of type.

<a id="retrospective-repair-8"></a>
## Retrospective repair 8

Trigger: F-8.1 to F-8.5 and F-8.7 of [iteration 8](../phase-07-retrospective/retrospective-8.md). The Architect chose "Correct all five" ([log](../log.md), question R/7), with a check of only this repair and not of the whole change. No requirement, scenario or test becomes weaker; three scenarios and four tests are new. F-8.6 follows in the close-out.

**Files to be modified**

| File | Change |
|---|---|
| `skills/arch/arch-ontology-components-behaviour/scripts/scan_behaviour.py`, `behaviour_model.py` | F-8.1: a name of an own method or a delegate without a bracket, and a call of the result of a call; F-8.2: a context, a row and usual classes of .NET are no component, and a `try` takes only the uses of a component; F-8.3: each lambda parameter counts; F-8.4: the type arguments of a `new` |
| `skills/arch/csharp_path.py` | F-8.5: type arguments with a closed form |
| `skills/arch/rule-dsl.md` | the reasons for a gap, and what a handler does not show |
| `tests/arch-ontology/test_rule_dsl.py` | F-8.7: T-51 to T-54 |

### Eighth repair, phase 1 — Failing tests

- [ ] Write T-51 to T-54; each is red for the right reason.

### Eighth repair, phase 2 — Code

- [ ] The path module, the scanner and the model of the behaviour layer.
- [ ] The reference `rule-dsl.md`.

### Eighth repair, phase 3 — Samples and checks

- [ ] All four `make_sample.py`; all suites, the guardrail check, all mutant checks, random methods with other seeds; a scan of all forms with each kind of type.

<a id="outcome"></a>
## Outcome

Selected approach: two parsers write CEL from the C# or SQL condition, one checker accepts or refuses every text, and a rule without a certain text says why. Six plan phases, 12 requirements, 20 tests. Retrospective repair 1 adds six scenarios and five tests. Retrospective repair 2 adds three scenarios and five tests, and two more tests during its implementation. Retrospective repair 3 adds three scenarios and five tests. Retrospective repair 4 adds two scenarios and four tests. Retrospective repair 5 adds three scenarios and three tests, and one more test during its implementation. Retrospective repair 6 adds one scenario and one test. Retrospective repair 7 adds four scenarios and four tests. Retrospective repair 8 adds three scenarios and four tests.

<a id="open-items"></a>
## Open Items

| # | Item | Phase |
|---|---|---|
| [04/1 \| Facts that keep a text exact] | binding, unconfirmed | review |
| [04/2 \| Details of the grammar] | binding, unconfirmed | review |
| [Residual \| The text is as complete as the facts of the scanners] | documented in `rule-dsl.md` | 05 |
