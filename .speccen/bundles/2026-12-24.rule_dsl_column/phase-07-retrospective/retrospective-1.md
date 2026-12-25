---
type: Retrospective
phase: "07 — Retrospective"
status: COMPLETE
assessment: CHANGES REQUESTED
description: Iteration 1 — 7 high, 8 medium and 4 low findings; ordinary code can still give a DSL text that differs from the code
---

# Rule DSL column — Retrospective, iteration 1

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Date:** 2026-12-24
**Reviewer:** Software Architect (review of the draft pull request pending), with AI co-review
**Branch/Commit:** `speccen/factory/2026-12-24.rule_dsl_column`, ed2753e (base a3074a8)

## Summary

| Field | Value |
|---|---|
| Overall Assessment | CHANGES REQUESTED |
| Critical | 0 |
| High | 7 |
| Medium | 8 |
| Low | 4 |

**Key findings:** The conversion of a single condition is reliable. The weak part is the collection of the conditions around a statement: in seven ordinary forms, the text says something different from the code and the rule has no gap.

**Method.** Small C# and SQL inputs were added to a copy of the test codebases, and the real scanners, models and writer ran on them. Each finding was reproduced. A lost condition is HIGH when no other rule shows it, and MEDIUM when another rule shows it or the form is less usual.

## Findings by Severity

### HIGH

<a id="f-1-1"></a>
#### F-1.1 — The condition of one `case` is given to a later `case`

| | |
|---|---|
| **File** | `skills/arch/arch-ontology-components-domain/scripts/scan_domain.py:276` |
| **Scope** | `in` |
| **Description** | `_path` accepts an early exit when its block also holds the statement. All sections of a `switch` are in the same block, so a guard in an earlier section is added to the text of a later section. The text then states a condition that the code does not have. |
| **Evidence** | `case OrderStatus.Submitted: if (order.Paid == 0) throw new InvalidOperationException("x"); order.Status = OrderStatus.Submitted; break; case OrderStatus.Closed: order.Status = OrderStatus.Closed; break;` gives, for `Closed`: `require order.Paid != 0 else throw InvalidOperationException`, then `when to == OrderStatus.Closed:`. The same occurs with `return` and with `break`. |
| **Recommendation** | Ignore an exit that is in a different section of a `switch` that holds the statement. Add the case to T-12. |
| **Reference** | [R-6, scenario "no wrong text"](../phase-04-specification/specification.md); [DD-17](../decisions.md#dd-17) |

<a id="f-1-2"></a>
#### F-1.2 — [Delegation] A gate, a route and a reaction do not state the early exits before them

| | |
|---|---|
| **File** | `skills/arch/arch-ontology-components-behaviour/scripts/scan_behaviour.py:262` and `:269`, `skills/arch/arch-ontology-components-domain/scripts/scan_domain.py:536`, `skills/arch/rule_dsl_text.py:1021` |
| **Scope** | `in` |
| **Description** | DD-17 says that both layers collect early exits and loops. Only transitions, side effects and invariants use `_path`. Gates, routes and reactions use `_around`, which has the enclosing branches only. A simple `if (x) return;` before a call has its own `reject` rule, but an exit that first does something else has no rule. The condition is then in no text. |
| **Evidence** | `if (order.Total == 0) { _log.LogInformation("nothing to pay"); return; } if (order.IsPaid) { await _mail.Send(order.Id); } else { await _payments.Charge(order.Id, order.Total); }` gives one rule, a route with `other: call PaymentAccess.Charge`. No rule names `order.Total == 0`. The same occurs for `continue`, for a gate in `while (order.Total > 0)`, and for `if (quiet) { order.Total = 5; return; }` before a `Publish`. |
| **Recommendation** | Use the full path for these kinds, or give a gap when an exit before the statement has no `reject` rule. Then make `rule-dsl.md:151-153` agree with the code. |
| **Reference** | [R-6, scenario "no wrong text"](../phase-04-specification/specification.md); [DD-17](../decisions.md#dd-17); `skills/arch/rule-dsl.md`, "What a text does not say" |

<a id="f-1-3"></a>
#### F-1.3 — A validator check in a conditional block is written as unconditional

| | |
|---|---|
| **File** | `skills/arch/arch-ontology-components-behaviour/scripts/scan_behaviour.py:240`, `skills/arch/rule_dsl_text.py:826` |
| **Scope** | `in` |
| **Description** | The scanner collects each `RuleFor` in the class. It does not see the `When`, `Unless`, `RuleSet` or `if` block around it. The scanner did this before, but the DSL text now states each check as a condition of every request. A chained `.When(…)` correctly gives a gap. |
| **Evidence** | `When(x => x.IsRush, () => { RuleFor(x => x.Quantity).LessThan(5); });` gives `require Quantity < 5 else stop`. With a `RuleSet("Admin", …)` that has `Equal(7)`, the same text also has `require Quantity == 7 else stop`: no request can pass. |
| **Recommendation** | Give a gap when a `RuleFor` is in a block below the constructor body. |
| **Reference** | [R-6, scenario "no wrong text"](../phase-04-specification/specification.md); R-4, scenario "request checks" |

<a id="f-1-4"></a>
#### F-1.4 — A `throw` with a condition in a catch block is written as unconditional

| | |
|---|---|
| **File** | `skills/arch/arch-ontology-components-behaviour/scripts/scan_behaviour.py:84` |
| **Scope** | `in` |
| **Description** | `_leaves` looks for one `throw` at the end of the block. It does not check that the `throw` is a statement of the block itself. Without braces, `if (a) throw;` also ends the block. With braces, the rule correctly has a gap. |
| **Evidence** | `catch (PaymentFailedException) { await _orders.Cancel(order.Id); if (a) throw; }` gives `call OrderAccess.Cancel` and `throw`. The same occurs for `if (a) throw new ArgumentException("x", e);` and for `else throw;`. |
| **Recommendation** | Accept the `throw` only directly after `{`, `}` or `;`. In all other cases, set `unclear`. |
| **Reference** | [R-6, scenario "no wrong text"](../phase-04-specification/specification.md) |

<a id="f-1-5"></a>
#### F-1.5 — A second catch clause does not say that the first one was not used

| | |
|---|---|
| **File** | `skills/arch/arch-ontology-components-behaviour/scripts/behaviour_model.py:353`, `skills/arch/rule_dsl_text.py:1078` |
| **Scope** | `in` |
| **Description** | The clauses of a `try` are read from top to bottom, as the branches of an `else if`. The text of a later clause does not name the types that an earlier clause takes. |
| **Evidence** | `catch (PaymentFailedException) { await _orders.Cancel(order.Id); throw; } catch (Exception) { await _mail.Send(order.Id); throw; }` gives, for the second clause, `on exception Exception:` with `call MailAccess.Send`. The code does not send the mail for a `PaymentFailedException`. |
| **Recommendation** | Give a gap for a clause that has an earlier clause on the same `try`, or write all the clauses in one text. |
| **Reference** | [R-6, scenario "no wrong text"](../phase-04-specification/specification.md) |

<a id="f-1-6"></a>
#### F-1.6 — A condition inside an expression is lost

| | |
|---|---|
| **File** | `skills/arch/arch-ontology-components-domain/scripts/scan_domain.py:249`, `skills/arch/arch-ontology-components-behaviour/scripts/scan_behaviour.py:262` |
| **Scope** | `in` |
| **Description** | The path has only statements. A write in an object initializer, or a call, can also depend on `? :`, `??`, `??=`, `&&` or a `switch` expression. The text does not state that condition, and there is no gap. |
| **Evidence** | `var order = vip ? new Order { Status = OrderStatus.Approved } : new Order { Status = OrderStatus.Draft };` gives two texts with `set` and no condition. The same occurs for `existing ?? new Order { … }`, `order ??= new Order { … }`, `kind switch { 1 => new Order { … }, … }` and, in a gate, `var x = test ? null : await _payments.Charge(order.Id, 1);`. |
| **Recommendation** | Look at the part of the statement before the write or the call. When it has one of these operators at an open level, give a gap. |
| **Reference** | [R-6, scenario "no wrong text"](../phase-04-specification/specification.md) |

<a id="f-1-7"></a>
#### F-1.7 — `CURRENT_DATE` is read as a column

| | |
|---|---|
| **File** | `skills/arch/rule_dsl_text.py:643` |
| **Scope** | `in` |
| **Description** | SQL has functions without parentheses. Only `CURRENT_TIMESTAMP` is known. `CURRENT_DATE`, `CURRENT_TIME`, `LOCALTIMESTAMP`, `CURRENT_USER`, `SESSION_USER` and `SYSTEM_USER` become a name, and in `every` a name is a column of the entity. |
| **Evidence** | The PostgreSQL check `((due_on >= CURRENT_DATE) OR (total = (0)::numeric))`, with both columns not nullable, gives `require due_on >= CURRENT_DATE \|\| total == 0 else stop` and also a wrong `unknown: skip`. The default `CURRENT_DATE` gives `set Order.due_on = CURRENT_DATE`. |
| **Recommendation** | Refuse these words when they have no quotes, or add them to the list of functions with a definition. Add them to T-9. |
| **Reference** | R-5, scenarios "unknown forms" and "missing values"; [DD-9](../decisions.md#dd-9) |

### MEDIUM

<a id="f-1-8"></a>
#### F-1.8 — Calls in a `try` lose their own condition

| | |
|---|---|
| **File** | `skills/arch/arch-ontology-components-behaviour/scripts/behaviour_model.py:361` |
| **Scope** | `in` |
| **Description** | The check `nested` looks at the calls in the catch block, not at the calls that the `try` protects. The gate rule of the call shows the condition, but the sequence text does not. |
| **Evidence** | `try { if (a) { await _payments.Charge(order.Id, 1); } await _shipping.Ship(order.Id); } catch (PaymentFailedException) { … }` gives `call PaymentAccess.Charge` without `a`. |
| **Recommendation** | Apply `nested` to the protected calls too. |
| **Reference** | [R-6, scenario "no wrong text"](../phase-04-specification/specification.md) |

<a id="f-1-9"></a>
#### F-1.9 — A derived argument does not state the condition of its call

| | |
|---|---|
| **File** | `skills/arch/rule_dsl_text.py:1101` |
| **Scope** | `in` |
| **Description** | `_derive` does not use the path. The gate rule of the call shows the condition. `rule-dsl.md` says that a text shows the conditions around the statement. |
| **Evidence** | `if (a) { await _payments.Charge(order.Id, order.Total * 2); }` gives `on …` and `call PaymentAccess.Charge(amount: order.Total * 2)`. |
| **Recommendation** | Add the path, or say in `rule-dsl.md` that this kind does not state it. |
| **Reference** | [R-6, scenario "no wrong text"](../phase-04-specification/specification.md); `skills/arch/rule-dsl.md:151` |

<a id="f-1-10"></a>
#### F-1.10 — Some ways to leave a loop, and some loop conditions, are not seen

| | |
|---|---|
| **File** | `skills/arch/arch-ontology-components-domain/scripts/scan_domain.py:53` and `:262` |
| **Scope** | `in` |
| **Description** | The search for other exits does not have `break`. It finds a `break` only as the last statement of a simple `if`. A loop with a condition gives a gap for `while` and for `foreach` with `Where`, but not for `for`, `ForEach` or a list that was filtered before. |
| **Evidence** | `if (order.Paid > 0) { order.Total = 1; } else { break; } order.Status = OrderStatus.Approved;`, `if (strict) { if (order.Paid == 0) break; }`, `if (order.Paid == 0) yield break;` and `for (…; i < n && order.Paid > 0; …)` give a text with no condition. |
| **Recommendation** | Add `break` (not the one that ends a `case`) to the search, and give a gap for a `for` with a condition on data. |
| **Reference** | [R-6, scenario "no wrong text"](../phase-04-specification/specification.md); [DD-17](../decisions.md#dd-17) |

<a id="f-1-11"></a>
#### F-1.11 — `?? throw` before a write is not stated

| | |
|---|---|
| **File** | `skills/arch/arch-ontology-components-domain/scripts/scan_domain.py:291` |
| **Scope** | `in` |
| **Description** | The code skips this form on purpose, but no document says so. The same check as an `if` statement is in the text. |
| **Evidence** | `var order = await _db.Orders.FindAsync(id) ?? throw new KeyNotFoundException("x"); order.Status = OrderStatus.Approved;` gives only `set`. With `if (order == null) throw …` the text has a `require`. |
| **Recommendation** | Write it as a `require`, give a gap, or document it. |
| **Reference** | `skills/arch/rule-dsl.md:151` |

<a id="f-1-12"></a>
#### F-1.12 — [Delegation] Two different definitions of one check constraint give one text

| | |
|---|---|
| **File** | `skills/arch/arch-ontology-components-domain/scripts/domain_model.py:449` |
| **Scope** | `in` |
| **Description** | DD-13 says that a rule with different details at several places has a gap. For a check constraint, only the first expression is used, and the difference is not reported. |
| **Evidence** | The database has `closed_at IS NULL OR status = 'Closed'`; `HasCheckConstraint` with the same name has `closed_at IS NOT NULL OR status = 'Open'`. The rule lists both places and has the text of the first one. A default value with the same difference correctly has a gap. |
| **Recommendation** | Convert each expression and merge the results, as for the defaults. |
| **Reference** | [DD-13](../decisions.md#dd-13) |

<a id="f-1-13"></a>
#### F-1.13 — A configuration value with a backslash passes the leak check

| | |
|---|---|
| **File** | `skills/arch/rule_dsl_text.py:71` (`_quote`) |
| **Scope** | `in` |
| **Description** | The DSL writes a backslash as two. The leak check looks for the value as the configuration has it, so it does not find it. An early `return` is in the DSL text but not in the record, so this is a new way for the value to get into the files. |
| **Evidence** | Configuration value `C:\exports\orders-7f3`, code `if (path == @"C:\exports\orders-7f3") { order.Total = 1; return; }` before a write: exit 0, and the text has `when path != "C:\\exports\\orders-7f3"`. A value without a backslash is found (exit 4). |
| **Recommendation** | Let the leak check also look for the escaped form of each value. |
| **Reference** | `2026-12-13.configuration_values_never_recorded`; [FR-2](../decisions.md#fr-2) |

<a id="f-1-14"></a>
#### F-1.14 — The domain scanner is slow on a long method

| | |
|---|---|
| **File** | `skills/arch/arch-ontology-components-domain/scripts/scan_domain.py:249` |
| **Scope** | `in` |
| **Description** | For each write, `_path` reads the method again from its start for each `if`. The time grows with the third power of the length. |
| **Evidence** | One method with n lines `if (dto.X != null) { x = dto.X; }`: 120 lines, 0.17 s before and 1.9 s now; 200 lines, 0.4 s and 9.4 s; 260 lines (10 KB), 0.8 s and 18.6 s. |
| **Recommendation** | Calculate the open blocks of a method one time and use them for each write. |
| **Reference** | Quality of the change; Phase 02, performance |

<a id="f-1-15"></a>
#### F-1.15 — The tests for wrong texts cover only the forms that the code already handles

| | |
|---|---|
| **File** | `tests/arch-ontology/test_rule_dsl.py:575` and `:633` |
| **Scope** | `in` |
| **Description** | T-12 has the forms of the scenario and the forms of Deviation 1. T-13 checks that a random text has correct grammar, not that it means the same as its source. No test of the repository found F-1.1 to F-1.7. |
| **Evidence** | All 171 tests of the suite pass while each input above gives a wrong text. |
| **Recommendation** | Add the input of each repaired finding to T-12, T-7 or T-9, with the expected text or gap. |
| **Reference** | [Test Plan](../phase-04-specification/phase.md#test-plan), T-12 and T-13 |

### LOW

<a id="f-1-16"></a>
#### F-1.16 — A cast before a minus sign is read as a subtraction

| | |
|---|---|
| **File** | `skills/arch/rule_dsl_text.py:365` |
| **Scope** | `in` |
| **Description** | The test for a cast looks for a name, a number, a text or `(` after the parenthesis, not for `-`. |
| **Evidence** | `total > (decimal)-1` gives `total > decimal - 1`. |
| **Recommendation** | Refuse a C# type name in parentheses. |
| **Reference** | R-4, scenario "unknown forms" |

<a id="f-1-17"></a>
#### F-1.17 — `cel()` ignores all lines after a comment

| | |
|---|---|
| **File** | `skills/arch/rule_dsl.py:78` |
| **Scope** | `in` |
| **Description** | The function reads one line, and a comment ends the reading. The writer never gives it more than one line. |
| **Evidence** | `cel("total > 5 // ok\n and closed")` gives no problem, although a comment in CEL ends with its line. |
| **Recommendation** | Refuse a line break in `cel()`. |
| **Reference** | R-3; [DD-7](../decisions.md#dd-7) |

<a id="f-1-18"></a>
#### F-1.18 — A gap can say "at 1 places"

| | |
|---|---|
| **File** | `skills/arch/rule_dsl_text.py:1181` |
| **Scope** | `in` |
| **Description** | The number counts lines, but two facts can come from one line. |
| **Evidence** | Two calls of `_payments.Charge` on one line, with different arguments, give "The code has this rule at 1 places, and the details are not the same." |
| **Recommendation** | Write a sentence without the number when it is 1. |
| **Reference** | `2026-12-20.generated_ste_explanation` (clear STE) |

<a id="f-1-19"></a>
#### F-1.19 — An exit in a lambda is a rule of the method

| | |
|---|---|
| **File** | `skills/arch/arch-ontology-components-behaviour/scripts/scan_behaviour.py:59` (`_exits`) |
| **Scope** | `out` |
| **Description** | The `reject` record was wrong before this change. The DSL text repeats the error. |
| **Evidence** | `orders.Select(o => { if (o.Total > 5) return 1; return 2; })` before a call gives `require !(o.Total > 5) else return 1`. |
| **Recommendation** | Ignore an exit in a lambda, in a later change. |
| **Reference** | Record of the behaviour layer |

## Compliance Assessment

- **Requirements:** R-1, R-2 and R-7 to R-12 hold. R-3 holds for the 62 verdicts (see F-1.17). R-4, R-5 and R-6 are broken by F-1.1 to F-1.7.
- **Project conventions:** followed. The change has no new dependency, no placeholder code, and no name or e-mail address of a person. `scripts/check_guardrails.py` passes.
- **Implementation Plan alignment:** aligned. Deviation 1 is recorded, but it is complete for only a part of the kinds (F-1.2).
- **ADR compliance:** `dsl_or_dsl_gap`, `rule_dsl_modules`, `own_cel_checker`, `statements_for_state_kinds`, `five_new_rule_kinds`, `grammar_details_of_the_rule_dsl` and `missing_values_in_the_dsl` are honoured (the last one except for F-1.7). `conversion_never_guesses` is broken by F-1.7 and F-1.16. `facts_that_keep_a_text_exact` is broken by F-1.5 and F-1.12.
- **Durable store:** format changes are additive, ids do not change, and the views are made in Python without a script. `configuration_values_never_recorded` has one hole (F-1.13).
- **Views and pages:** a DSL text and a reason with HTML, a script element and three backticks were rendered in both views and on the pages. The views escape them, and the pages use a longer fence.
- **Older files:** T-18 passes; a model without the two keys is valid and is rendered.
- **Test adequacy:** all 20 planned tests are present, and each has its class, its red run and its killed mutant. The suite `tests/arch-ontology` passes (171 tests). The expected texts of T-5 to T-12 come from the specification. F-1.15 names what they do not cover.
- **Delegation:** The decisions DD-1 to DD-17 and the outcome of the fence records FR-1 to FR-19 were read against the code and the probes. DD-13 (F-1.12) and DD-17 (F-1.2) are only partly delivered. FR-2 has the hole of F-1.13. No other difference was found. DD-17 is marked "not material", but it decides which conditions a text states: the Architect should look at it. The checked gate rows of Phase 05 (rows 7, 10, 12 and 14) agree with the code for the suite that ran; row 10 is true for the tests, but the tests are not sufficient for R-6.

**Not checked:** the official CEL parser was not available, so the comparisons with it in the implementation record were not repeated. The other test suites and the look of the views in a browser were not checked again.

## Change Delta (if git available)

There is no change after the implementation commit ed2753e. The change against the base:

| File | +/- | Type of change | Issue introduced? |
|---|---|---|---|
| `skills/arch/rule_dsl.py` | +679/-0 | new checker | F-1.17 |
| `skills/arch/rule_dsl_text.py` | +1255/-0 | new writer | F-1.5, F-1.7, F-1.9, F-1.13, F-1.16, F-1.18 |
| `skills/arch/arch-ontology-components-domain/scripts/scan_domain.py` | +176/-8 | path to a statement | F-1.1, F-1.2, F-1.6, F-1.10, F-1.11, F-1.14 |
| `skills/arch/arch-ontology-components-domain/scripts/domain_model.py` | +71/-12 | texts, pages | F-1.12 |
| `skills/arch/arch-ontology-components-domain/scripts/render_domain_view.py` | +30/-9 | two columns | none |
| `skills/arch/arch-ontology-components-behaviour/scripts/scan_behaviour.py` | +44/-74 | path, filter, throws | F-1.2, F-1.3, F-1.4, F-1.6 |
| `skills/arch/arch-ontology-components-behaviour/scripts/behaviour_model.py` | +53/-7 | texts, pages | F-1.5, F-1.8 |
| `skills/arch/arch-ontology-components-behaviour/scripts/render_behaviour_view.py` | +8/-7 | two columns | none |
| `skills/arch/rule_model.py` | +2/-1 | five kinds | none |
| `skills/arch/rule-dsl.md`, `rule-model.md` | +304/-2 | reference | F-1.2, F-1.9 (one statement is not true) |
| `tests/arch-ontology/` | +868/-2 | tests, fixture | F-1.15 |
| other documents and `examples/` | +991/-17 | documents, samples | none |

## Recommendations

- **Must Fix (blocking):** F-1.1 to F-1.7
- **Should Fix (non-blocking):** F-1.8 to F-1.15
- **Consider (optional):** F-1.16 to F-1.19

F-1.1, F-1.2, F-1.6, F-1.10 and F-1.11 have one cause: a list of known forms that make a gap. The opposite is safer: a text only when each part of the path has a known form, and a gap for all other forms.

## Approval Status

| | |
|---|---|
| Status | CHANGES REQUESTED |
| Rationale | The promise of the feature is that a DSL text is never wrong. Seven ordinary inputs give a wrong text. |
| Next steps | Repair the HIGH findings with a test for each input, then review again. The Architect decides on the draft pull request. |
