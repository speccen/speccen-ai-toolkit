---
type: Retrospective
phase: "07 — Retrospective"
status: COMPLETE
assessment: CHANGES REQUESTED
description: Iteration 5 — all in-scope findings of iterations 1 to 4 are corrected; a loop over a list from an index with a point stops the scan (high, there since repair 2); 1 medium, 3 low, 1 info
---

# Rule DSL column — Retrospective, iteration 5

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Date:** 2026-12-25
**Reviewer:** Software Architect (review of the draft pull request pending), with AI co-review
**Branch/Commit:** `speccen/factory/2026-12-24.rule_dsl_column`, 22bd0e3 (base a3074a8)

## Summary

| Field | Value |
|---|---|
| Overall Assessment | CHANGES REQUESTED |
| Critical | 0 |
| High | 1 |
| Medium | 1 |
| Low | 3 |
| Info | 1 |

**Key findings:** The fourth repair holds: F-4.1 to F-4.4 are corrected, and no in-scope finding of the first three iterations came back. No wrong text was found in ordinary code. **But ordinary code can stop the scan** (F-5.1): `foreach (var order in orders[customer.Id])` with a write to `order` ends both scanners with a Python error, and no file is written. The code of a3074a8 reads the same input. The defect is not from repair 4. It came with repair 2, and iterations 3 and 4 did not find it.

**Method.** The review looked at the whole change.

- The evidence inputs of 42 of the 51 earlier findings ran again. For the other findings, their tests ran again, or the code was read.
- About 600 new C# methods and fragments, 58 request attributes, 80 validator rules, 45 configurations, about 85 save hooks and 145 SQL conditions ran through the real scanners, models and writer.
- The random tests (T-13, T-23, T-34) ran with four other seeds and about three times more methods. All passed.
- 4,019 methods with random damage ran in both scanners. One gave an error that the code of a3074a8 does not give. It led to F-5.1.
- 49 forms of an expression ran at 21 places of a method, in two kinds of class and both scanners (4,116 scans). All 108 errors have the one cause of F-5.1. With a correction in a copy, there is no error.
- The methods of five input files ran again with five comment lines between all parts. No text changed.

Severity as in the earlier iterations: a broken scenario is HIGH in ordinary code, and MEDIUM when the form is less usual. A form that is rare is LOW.

<a id="status-of-iteration-1"></a>
## Status of the findings of iteration 1

| Finding | Status | Now |
|---|---|---|
| [F-1.1](./retrospective-1.md#f-1-1) to [F-1.9](./retrospective-1.md#f-1-9) | corrected | a right text or a gap |
| [F-1.10](./retrospective-1.md#f-1-10) | corrected | also for a list in a variable. A rare way to take a part of a list has no gap: F-5.3 |
| [F-1.11](./retrospective-1.md#f-1-11) to [F-1.18](./retrospective-1.md#f-1-18) | corrected | a right text, a gap, or exit 4 for a configuration value |
| [F-1.19](./retrospective-1.md#f-1-19) | corrected in the DSL | the rule has a gap; the record is as before, as DD-25 decided |

<a id="status-of-iteration-2"></a>
## Status of the findings of iteration 2

| Finding | Status | Now |
|---|---|---|
| [F-2.1](./retrospective-2.md#f-2-1) to [F-2.15](./retrospective-2.md#f-2-15) | corrected | a right text or a gap |
| [F-2.16](./retrospective-2.md#f-2-16) | corrected in the DSL | a check that is off gives a gap; the STE sentence is as before |
| [F-2.17](./retrospective-2.md#f-2-17) | not changed, as DD-32 decided | `rule-dsl.md` states it as a limit |

<a id="status-of-iteration-3"></a>
## Status of the findings of iteration 3

| Finding | Status | Now |
|---|---|---|
| [F-3.1](./retrospective-3.md#f-3-1) to [F-3.8](./retrospective-3.md#f-3-8) | corrected | a right text or a gap; for F-3.2, a chain of six calls with comments needs 0.02 s |
| [F-3.9](./retrospective-3.md#f-3-9) | corrected for the larger part | 260 lines: 1.6 s in the domain scan (0.8 s at a3074a8). 800 lines: 9.9 s (7.4 s at a3074a8) |
| [F-3.10](./retrospective-3.md#f-3-10) | corrected | T-33 to T-37 have the inputs |
| [F-3.11](./retrospective-3.md#f-3-11) | not changed | out of scope |

<a id="status-of-iteration-4"></a>
## Status of the findings of iteration 4

| Finding | Status | Now |
|---|---|---|
| [F-4.1](./retrospective-4.md#f-4-1) | corrected | a gap in a save hook and in each other kind of rule, for a filter, a number of rows, one row, a new value and a list that is filled or emptied |
| [F-4.2](./retrospective-4.md#f-4-2) | corrected | 40 parts with ten comment lines before each: 0.13 s (0.09 s at a3074a8) |
| [F-4.3](./retrospective-4.md#f-4-3) | corrected | a gap |
| [F-4.4](./retrospective-4.md#f-4-4) | corrected | T-38 to T-41 have the inputs. F-5.5 names what they do not have |

## Findings by Severity

### HIGH

<a id="f-5-1"></a>
#### F-5.1 — A value from an index with a point stops the scan, and no file is written

| | |
|---|---|
| **File** | `skills/arch/arch-ontology-components-domain/scripts/scan_domain.py:400` (`_value`), `:474` (`_is_context`), `:306` (`_declared`) |
| **Scope** | `in` |
| **Description** | `_value` divides an expression at each point. For `orders[customer.Id]`, the first part is `orders[customer`. `_is_context` takes this part as the name of a variable, and `_declared` puts it in a search pattern without escape. The `[` opens a set of characters that has no end, so Python stops with `PatternError`. This occurs when a variable gets its value, or a loop its list, from an index or a range with a point in it, and the method then writes or compares a property of that variable. The property does not have to be a state. Both layers use this function. The defect came with repair 2: 974d711 is the first commit that fails. |
| **Evidence** | `foreach (var customer in customers) foreach (var order in orders[customer.Id]) order.Total = 5;` in one method of the test codebase: `inspect_domain.py` and `inspect_behaviour.py` end with exit 1 and `re.PatternError: unterminated character set at position 16`, with a traceback. No file is written. With the scripts of a3074a8, both give exit 0. The same occurs for `var line = byId[c.Id]; line.Total = 5;`, `foreach (var o in batch[..3])`, `batch[1..]`, `batch[^3..]`, `var late = batch[..3]; foreach (var o in late)` and `byId[c.Id].Items`. It does not occur for `byId[key]`, `batch[0]`, `x.Orders[..3]`, or a loop variable with its type written out. |
| **Consequence** | One such method in a codebase stops the complete domain layer and behaviour layer, not only one rule. A dictionary or a lookup with the id of another object is ordinary code. |
| **Recommendation** | Call `_is_context` only when the first part is a name. In a copy, `re.fullmatch(IDENT, steps[0])` in the condition at line 400 removed all 108 errors, and the rules then have a correct gap. Also use `re.escape` in `_declared`, as `domain_model.py` does. Add the inputs through both scanners. |
| **Reference** | [R-6, "Every rule has a text or a reason", and its scenario "path to a statement"](../phase-04-specification/specification.md) |

### MEDIUM

<a id="f-5-2"></a>
#### F-5.2 — `keepRow` stays in the text when the hook deletes the row after all

| | |
|---|---|
| **File** | `skills/arch/rule_dsl_text.py:1084` (`_side_effect`); `skills/arch/arch-ontology-components-domain/scripts/domain_model.py:480` and `:496` (`keeps`) |
| **Scope** | `in` for the DSL text. The STE sentence that the delete "keeps the row" was there before |
| **Description** | The writer looks for one statement that sets the state to `Modified`. It does not look for a later statement that sets the state again, or that removes the entity. |
| **Evidence** | `if (e.State == EntityState.Deleted) { e.State = EntityState.Modified; e.Entity.IsDeleted = true; if (e.Entity.Paid > 5) { e.State = EntityState.Deleted; } }` gives `on Order.delete`, `set Order.IsDeleted = true` and `do keepRow(Order)`. The code deletes the row when `Paid > 5`. The same occurs for `if (_hard) e.State = EntityState.Deleted;` after the block, and for `if (_purge) { Remove(e.Entity); }` in it. The usual form, `if (e.State == EntityState.Deleted && !_hard) { … }`, has the correct text. |
| **Recommendation** | Give the gap "The code does not show that the row always stays in the table" when the hook has another write of `State` after the one that keeps the row, or a `Remove`. |
| **Reference** | [R-6, scenario "no wrong text"](../phase-04-specification/specification.md); `skills/arch/rule-dsl.md:115` ("the row stays in the table"). The form is less usual, therefore not HIGH |

### LOW

<a id="f-5-3"></a>
#### F-5.3 — `AsSpan`, `AsMemory` and `ArraySegment` take a part of a list, and there is no gap

| | |
|---|---|
| **File** | `skills/arch/csharp_path.py:35` (`FILTER`) |
| **Scope** | `in` |
| **Description** | The list of the methods that drop items has `Take`, `GetRange` and `Slice`, and the reader knows `[..3]`. It does not have these three. |
| **Evidence** | `foreach (Order o in orders.ToArray().AsSpan(0, 3)) { o.Status = OrderStatus.Approved; }` gives only the `set`. `new ArraySegment<Order>(orders.ToArray(), 0, 3)` does the same, also with a variable, and for a gate in the behaviour layer. `orders.Take(3)` gives the gap. A page from a library, `orders.ToPagedList(1, 10)`, has no gap in a gate either; the reference names a list that another method makes as a limit. |
| **Recommendation** | Add the three names to `FILTER`, and to T-38. |
| **Reference** | [R-6, scenario "a list from an earlier statement"](../phase-04-specification/specification.md); [DD-41](../decisions.md#dd-41). The form is rare in code for entities |

<a id="f-5-4"></a>
#### F-5.4 — A constant of a validator reads as a property of the request

| | |
|---|---|
| **File** | `skills/arch/rule_dsl_text.py:887` (`_validator`); `skills/arch/rule-dsl.md:81` (rule 7) |
| **Scope** | `in` |
| **Description** | Rule 7 says that a name without a prefix in `every` is a property or a column of the entity. A constant of the validator class is written without a prefix too. When the request has a property with the same name, the text says something different from the code. |
| **Evidence** | With `private const int MaxItems = 50;` in the validator, `RuleFor(x => x.MaxItems).LessThanOrEqualTo(MaxItems)` gives `require MaxItems <= MaxItems else stop`, which is always true. `RuleFor(x => x.Items).LessThanOrEqualTo(MaxItems)` gives `Items <= MaxItems`, which reads as a comparison of two properties. Without a property of that name, the text is only not in agreement with rule 7. |
| **Recommendation** | Give a gap when the name is also a property of the request. For the other names, write the constant with the name of the validator, or add this case to rule 7. |
| **Reference** | [R-6, scenario "no wrong text"](../phase-04-specification/specification.md); `skills/arch/rule-dsl.md:81`. Two members with one name are not usual, therefore LOW |

<a id="f-5-5"></a>
#### F-5.5 — The tests have no index and no range as the value of a variable

| | |
|---|---|
| **File** | `tests/arch-ontology/test_rule_dsl.py:1029` (T-23), `:1751` (T-38), `:1783` (T-39) |
| **Scope** | `in` |
| **Description** | T-38 and T-39 test many ways to make a list, but no index with a point in it and no range at the source of a loop variable without a type. T-39 has no second write of `State`. |
| **Evidence** | All 192 tests of the suite pass while F-5.1 to F-5.4 occur. |
| **Recommendation** | Add the inputs of F-5.1 and F-5.2. For F-5.1, a test that puts many forms of an expression at each place of a method finds this kind of defect in one run. |
| **Reference** | [Test Plan](../phase-04-specification/phase.md#test-plan), T-23, T-38 and T-39 |

### INFO

<a id="f-5-6"></a>
#### F-5.6 — Three very unusual inputs give a text that is not exact

| | |
|---|---|
| **File** | `skills/arch/rule_dsl_text.py:1121` (`_reaction`), `:462` (`SQL_TOKEN`) |
| **Scope** | `in` |
| **Description** | `_reaction` knows an exit by its line and its text. The SQL reader writes a name between quotes without the quotes, and drops a cast of a number. |
| **Evidence** | `if (a) return; order.Status = OrderStatus.Approved; a = Next(); if (a) return; _mediator.Publish(…);` on **one** line: the event has no `when !a`. On separate lines the text is right. A column with the name `"true"`: `"true" = 1` gives `true == 1`. `(5)::text = a` gives `5 == a`. |
| **Recommendation** | None is necessary. If the code changes there for another reason, compare exits by their place in the file, and give a gap for a name that is a word of the DSL. |
| **Reference** | [R-6, scenario "no wrong text"](../phase-04-specification/specification.md) |

## Compliance Assessment

- **Requirements:** R-1 to R-5 and R-7 to R-12 hold for all inputs that ran. R-6 is broken by F-5.1 in ordinary code, and by F-5.2 to F-5.4 in less usual forms.
- **Project conventions:** followed. No new dependency and no placeholder code. A search of the added lines found no person's name, no e-mail address and no local path. `scripts/check_guardrails.py` passes.
- **Implementation Plan alignment:** aligned. Deviations 1 to 3 are recorded, each with a decision. Repair 4 has no new one, and none was found that is not recorded. Its plan names `domain_model.py` and `rule_dsl_text.py`, which did not need a change.
- **ADR compliance:** `conversion_never_guesses`, `dsl_or_dsl_gap`, `five_new_rule_kinds`, `grammar_details_of_the_rule_dsl`, `missing_values_in_the_dsl`, `own_cel_checker`, `rule_dsl_modules` and `statements_for_state_kinds` are honoured. `facts_that_keep_a_text_exact` is not complete: F-5.2 to F-5.4.
- **Durable store:** format changes are additive. `configuration_values_never_recorded` holds for the DSL: 23 kinds of value at six places in both layers gave exit 4, or a text or gap without the value. Two results are not a leak of the DSL: a number of seven digits is below the length that the check looks for, and a value that the code writes in two parts (`"a" + "b"`) is in the text in two parts, as in the record before this change.
- **Views and pages:** a condition with HTML, a script element, an image element and three backticks was rendered in both layers. The views escape it, and the pages have no open code block.
- **Older files:** T-18 passes.
- **Documents:** the limits in `rule-dsl.md` agree with the code for all inputs that ran, except rule 7 (F-5.4). The limit on lists now agrees with the specification.
- **SQL:** 145 conditions gave a right text or a gap, except the odd forms of F-5.6. No crash.
- **Speed and depth:** no very slow input. A method with 250 properties in a chain, a comment of 8,000 parts, a text of 4,000 lines and 300 early exits each need less than 2 s for a scan. Conditions with 5,000 brackets, 5,000 parts or 5,000 values in an `IN` give a text or a gap in less than 0.5 s.
- **Test adequacy:** all 41 planned tests are present, with a class, a red run and a killed mutant in the register. The suite `tests/arch-ontology` passes (192 tests). The three samples have 0 wrong texts. Phase 05 says openly that two inputs of T-38 were not seen red. F-5.5 names what the tests do not cover.
- **Delegation:** DD-41 to DD-44 agree with the code; for DD-41, see the rare forms of F-5.3. DD-42 uses a closed list of steps, and all of about 85 save hooks followed it. FR-34 and FR-35 hold: no key of a record changed, and only the standard library is used. In the gate check of repair 4, rows 3, 5, 9 and 12 agree with the evidence that ran again. No gate row was false, but no gate check since repair 2 could show F-5.1, because no input had this form. DD-17 to DD-19, DD-33, DD-35 and DD-41 to DD-43 are marked "not material", but they decide which conditions a text states: the Architect should look at them.

**Not checked:** the official CEL parser and a .NET compiler were not available. The look of the views in a browser, the red runs in the history, the mutants, the test register script and the test suites outside `tests/arch-ontology` were not checked again.

## Change Delta (if git available)

Repair 4, against a9b539a (the state of iteration 4):

| File | +/- | Type of change | Issue introduced? |
|---|---|---|---|
| `skills/arch/csharp_path.py` | +185/-18 | the list of a loop and of a lambda, a `throw` in a lambda | none (the forms of F-5.3 had no gap before) |
| `skills/arch/arch-ontology-components-domain/scripts/scan_domain.py` | +57/-3 | rows of a save hook, white space in patterns | none (F-5.1 was there at iterations 3 and 4) |
| `skills/arch/arch-ontology-components-behaviour/scripts/scan_behaviour.py` | +2/-2 | white space in patterns | none |
| `skills/arch/rule-dsl.md` | +10/-4 | the limit about a list | none |
| `tests/arch-ontology/test_rule_dsl.py` | +124/-3 | T-38 to T-41, more statements in T-23 | F-5.5 |

## Recommendations

- **Must Fix (blocking):** F-5.1
- **Should Fix (non-blocking):** F-5.2
- **Consider (optional):** F-5.3, F-5.4, F-5.5; F-5.6 needs no work

## Approval Status

| | |
|---|---|
| Status | CHANGES REQUESTED |
| Rationale | The texts are right or have a gap in all ordinary code that ran. But one ordinary statement stops both scanners, and the code before this change reads it. |
| Next steps | Correct F-5.1 with a test for each input. The correction is small and has one place. The Architect decides on the draft pull request. |
