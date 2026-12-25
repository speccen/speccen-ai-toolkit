---
type: Retrospective
phase: "07 — Retrospective"
status: COMPLETE
assessment: CHANGES REQUESTED
description: Iteration 2 — all 19 findings of iteration 1 are corrected; 5 high, 4 medium and 8 low new findings, in other parts of the facts
---

# Rule DSL column — Retrospective, iteration 2

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Date:** 2026-12-24
**Reviewer:** Software Architect (review of the draft pull request pending), with AI co-review
**Branch/Commit:** `speccen/factory/2026-12-24.rule_dsl_column`, eb63a78 (base a3074a8)

## Summary

| Field | Value |
|---|---|
| Overall Assessment | CHANGES REQUESTED |
| Critical | 0 |
| High | 5 |
| Medium | 4 |
| Low | 8 |

**Key findings:** The repair holds: no finding of iteration 1 is still there or has come back. The new reader of C# statements is reliable for state changes, gates and routes. Five other ordinary inputs still give a text that differs from the code, and in four of them the cause is a fact that does not reach the writer.

**Method.** The review looked at the whole change, not only the repair. The inputs of iteration 1 ran again. Then about 75 new C# methods, validators and configurations and about 150 single conditions ran through the real scanners, models and writer. Each finding below was reproduced. Severity as in iteration 1: a wrong text is HIGH in ordinary code when it breaks a scenario, and MEDIUM when the form is less usual or the rule is only incomplete.

<a id="status-of-iteration-1"></a>
## Status of the findings of iteration 1

| Finding | Status | Now |
|---|---|---|
| [F-1.1](./retrospective-1.md#f-1-1) | corrected | a `case` has only the statements of its own section. F-2.2 is a different defect of a `switch` |
| [F-1.2](./retrospective-1.md#f-1-2) | corrected | gates, routes and reactions state the exits that have no rule, or have a gap. F-2.4 is the same subject for an `invariant` |
| [F-1.3](./retrospective-1.md#f-1-3) | corrected | `When`, `Unless`, `RuleSet` and `if` give a gap |
| [F-1.4](./retrospective-1.md#f-1-4) | corrected | each `throw` with a condition gives a gap |
| [F-1.5](./retrospective-1.md#f-1-5) | corrected | a later clause gives a gap that names the earlier types |
| [F-1.6](./retrospective-1.md#f-1-6) | corrected | `?`, `??`, `??=`, `&&` and a `switch` expression give a gap |
| [F-1.7](./retrospective-1.md#f-1-7) | corrected | each of the words gives a gap; in quotes it is a column |
| [F-1.8](./retrospective-1.md#f-1-8) | corrected | a protected call with its own condition gives a gap |
| [F-1.9](./retrospective-1.md#f-1-9) | corrected | the text states the condition of the call |
| [F-1.10](./retrospective-1.md#f-1-10) | corrected | all inputs of the report; one more form remains: F-2.10 (LOW) |
| [F-1.11](./retrospective-1.md#f-1-11) | corrected | `?? throw` is a `require` |
| [F-1.12](./retrospective-1.md#f-1-12) | corrected | two definitions give a gap |
| [F-1.13](./retrospective-1.md#f-1-13) | corrected | for a backslash and a quote; a tab remains: F-2.14 (LOW) |
| [F-1.14](./retrospective-1.md#f-1-14) | corrected | 260 lines: 0.94 s, the same as before the feature |
| [F-1.15](./retrospective-1.md#f-1-15) | corrected | T-21 to T-25 have the inputs. F-2.9 names what the tests do not cover now |
| [F-1.16](./retrospective-1.md#f-1-16) | corrected | for the C# types; `(Money)-1` with an own type is still read as a subtraction, and the form is ambiguous without a build |
| [F-1.17](./retrospective-1.md#f-1-17) | corrected | a line break is refused |
| [F-1.18](./retrospective-1.md#f-1-18) | corrected | the sentence has no number now. It can be untrue for an `invariant`: F-2.13 (LOW) |
| [F-1.19](./retrospective-1.md#f-1-19) | corrected in the DSL | the rule has a gap; the record is as before, as DD-25 decided |

## Findings by Severity

### HIGH

<a id="f-2-1"></a>
#### F-2.1 — A value that is calculated from a call is written as the result of the call

| | |
|---|---|
| **File** | `skills/arch/arch-ontology-components-behaviour/scripts/scan_behaviour.py:128` (`_argument`), `skills/arch/rule_dsl_text.py:1118` (`_derive`) |
| **Scope** | `in` |
| **Description** | The scanner looks for a component call anywhere in the first value of a local variable. The text then says `call name = Component.Operation`, and the grammar says that this name holds the result of the call. All that the code does with the result is lost. The STE sentence says only that the value "comes from" the call, which is true. |
| **Evidence** | `var price = _pricing.Quote(req.Quantity, customer.Tier) * 1.21m; await _payments.Charge(customer.Id, price);` gives `call price = PricingEngine.Quote` and `call PaymentAccess.Charge(amount: price)`. The code charges 1.21 times that price. The same occurs for `Math.Round(…)`, `… + shipping`, `(await _customers.Get(id)).Tier`, `!await …`, `… ?? new Order()` and `new Order { Total = _pricing.Quote(1, 2) }`. |
| **Recommendation** | Give the text only when the full value is the call, with `await`, parentheses or `ConfigureAwait` around it. In all other cases, give a gap. |
| **Reference** | [R-6, scenario "no wrong text"](../phase-04-specification/specification.md); `skills/arch/rule-dsl.md`, statement `call` |

<a id="f-2-2"></a>
#### F-2.2 — A `case` does not state that an earlier `case … when` was not used

| | |
|---|---|
| **File** | `skills/arch/csharp_path.py:464` (`_walk`) |
| **Scope** | `in` |
| **Description** | The sections of a `switch` are read from top to bottom. When an earlier section has the same value and a `when` condition, the later section runs only if that condition is false. The text of the later section has only its own label. The section with the `when` correctly has a gap. |
| **Evidence** | `case OrderStatus.Closed when order.Paid < 5: order.Total = 1; break; case OrderStatus.Closed: order.Status = OrderStatus.Closed; break;` gives `when to == OrderStatus.Closed` and `set Order.Status = OrderStatus.Closed`. No text names `order.Paid < 5`. A gate has the same defect. |
| **Recommendation** | Give a gap for a section that has an earlier section with a `when`, or with a label that is not a constant. |
| **Reference** | [R-6, scenario "path to a statement"](../phase-04-specification/specification.md); [DD-18](../decisions.md#dd-18) |

<a id="f-2-3"></a>
#### F-2.3 — A check on a number that can be missing is written as if it is always there

| | |
|---|---|
| **File** | `skills/arch/arch-ontology-components-behaviour/scripts/behaviour_model.py:202` (`known`, `types`) |
| **Scope** | `in` |
| **Description** | The components scanner writes the type of `int?` as `int`, with a separate key `nullable`. The behaviour layer gives only the type to the writer. The writer looks for a `?` at the end of the type, and never finds one. All optional numbers, dates and Guids are treated as required. |
| **Evidence** | `[Range(1, 9)] public int? Rank` gives `require Rank >= 1 && Rank <= 9 else stop`; the framework accepts a missing value. `RuleFor(x => x.Discount).LessThanOrEqualTo(40)` on `decimal?` has the same defect. `RuleFor(x => x.Code).NotEmpty()` on `int?` gives `require Code != 0`; the framework refuses a missing value and accepts 0. |
| **Recommendation** | Add the `?` when `nullable` is true. Test it with the real scanner, not only with a type as text. |
| **Reference** | [R-4, scenario "request checks"](../phase-04-specification/specification.md); [DD-8](../decisions.md#dd-8) |

<a id="f-2-4"></a>
#### F-2.4 — [Delegation] An `invariant` does not state the early exits before its check

| | |
|---|---|
| **File** | `skills/arch/arch-ontology-components-domain/scripts/domain_model.py:227` (`_path_to_guard`) |
| **Scope** | `in` |
| **Description** | The function removes each exit from the path of the check. A state change in the same method states these exits, but an `invariant` has no such rule beside it, and no document says that it leaves them out. DD-17 asks for the full path. This code was there at iteration 1, and that review did not find it. |
| **Evidence** | `if (force) { order.Status = OrderStatus.Closed; return; } if (order.Paid > order.Total) throw new InvalidOperationException("x"); order.Status = OrderStatus.Closed;` gives `require !(order.Paid > order.Total) else throw InvalidOperationException`. With `force`, the code does not throw. The state change has a gap here (two places), so no text names `force`. |
| **Recommendation** | Keep the exits in the path of the check. |
| **Reference** | [R-6, scenario "path to a statement"](../phase-04-specification/specification.md); [DD-17](../decisions.md#dd-17); `skills/arch/rule-dsl.md:152` |

<a id="f-2-5"></a>
#### F-2.5 — A `reaction` connects an event to a state change of a different branch

| | |
|---|---|
| **File** | `skills/arch/arch-ontology-components-domain/scripts/domain_model.py:554` (reactions), `skills/arch/rule_dsl_text.py:1036` (`_reaction`) |
| **Scope** | `in` |
| **Description** | Each event of a method is put together with each state change of that method. The record did this before the change, and its STE sentence is also wrong. The DSL text is new, and it now has two conditions that cannot be true together. |
| **Evidence** | `if (ok) { order.Status = OrderStatus.Approved; _mediator.Publish(new OrderSubmitted(1)); } else { order.Status = OrderStatus.Draft; _mediator.Publish(new OrderClosed(1)); }` gives four reactions. One is `when Order.Status == OrderStatus.Approved`, `when !ok`, `publish OrderClosed`; the code publishes `OrderClosed` for `Draft`. A `switch` with one event in each `case` gives the same. An event that is published before the state change also gets the condition of that change. |
| **Recommendation** | Give a text only when the state change always occurs before the event on the same path. In all other cases, give a gap. A correction of the record is a separate, older subject. |
| **Reference** | [R-6, scenario "path to a statement"](../phase-04-specification/specification.md) |

### MEDIUM

<a id="f-2-6"></a>
#### F-2.6 — A lambda in a variable loses the condition of its call

| | |
|---|---|
| **File** | `skills/arch/csharp_path.py:485` (`_in_expression`) |
| **Scope** | `in` |
| **Description** | A local function gives a gap, because the code does not show when it runs. A lambda that is kept in a variable has the same problem, but it gets a text. |
| **Evidence** | `Action mark = () => { order.Status = OrderStatus.Approved; }; if (order.Paid > 0) mark();` gives only `set Order.Status = OrderStatus.Approved`. In a gate, `Func<Task> notify = async () => { if (a) { await _mail.Send(order.Id); } }; if (b) await notify();` gives `when a` without `b`. |
| **Recommendation** | Give a gap for a lambda that is the value of a variable, as for a local function. |
| **Reference** | [R-6, scenario "path to a statement"](../phase-04-specification/specification.md) |

<a id="f-2-7"></a>
#### F-2.7 — The condition around an EF Core configuration is lost

| | |
|---|---|
| **File** | `skills/arch/arch-ontology-components-domain/scripts/scan_domain.py:370` (`_ef`) |
| **Scope** | `in` |
| **Description** | The scanner reads each configuration call and does not look at an `if` around it. The records did this before; the DSL text now states the rule for all cases. |
| **Evidence** | `if (Database.IsSqlite()) { modelBuilder.Entity<Order>().HasQueryFilter(o => o.Paid > 0); }` gives `show Order where Order.Paid > 0`. A default value and a check constraint in such a block also get a text without the condition. |
| **Recommendation** | Use `csharp_path.py` for these calls, and give a gap when the path is not empty. |
| **Reference** | [R-6, scenario "no wrong text"](../phase-04-specification/specification.md) |

<a id="f-2-8"></a>
#### F-2.8 — The list of a state-dependent rule is not complete

| | |
|---|---|
| **File** | `skills/arch/arch-ontology-components-domain/scripts/scan_domain.py:43` (`CASE`), `:343` (`_conditions`) |
| **Scope** | `in` |
| **Description** | The pattern for a `case` knows one value with a `:` after it. A `case` with `or` or `when` is left out without a gap. The values in the record were incomplete before the change. |
| **Evidence** | `switch (order.Status) { case OrderStatus.Draft: …; case OrderStatus.Closed or OrderStatus.Submitted: … }` gives `depends on Order.Status: OrderStatus.Draft`. The method also acts differently for the two other values. |
| **Recommendation** | Give a gap when the `switch` has a label that the pattern does not read. |
| **Reference** | [R-6, scenario "no wrong text"](../phase-04-specification/specification.md) |

<a id="f-2-9"></a>
#### F-2.9 — The tests do not use the facts that the scanners give

| | |
|---|---|
| **File** | `tests/arch-ontology/test_rule_dsl.py:272` (T-7), `:979` (T-22), `:994` (T-23) |
| **Scope** | `in` |
| **Description** | T-7 gives the writer the type `int?`, but no scanner writes that type, so the test proves a path that does not occur. The random methods of T-23 have no `case … when`, and they check only state changes, gates and rejects. No test has an `invariant` after an exit, two events in two branches, or a calculation around a call. |
| **Evidence** | All 176 tests of the suite pass while F-2.1 to F-2.5 give a wrong text. With a correction of F-2.3 in a copy, T-7, T-11 and T-22 have the same result as without it. |
| **Recommendation** | Add the input of each repaired finding, through the real scanners. Add `case … when` to the random methods. |
| **Reference** | [Test Plan](../phase-04-specification/phase.md#test-plan), T-7, T-22 and T-23 |

### LOW

<a id="f-2-10"></a>
#### F-2.10 — `FindAll` is not known as a list with its own condition

| | |
|---|---|
| **File** | `skills/arch/csharp_path.py:34` (`FILTER`) |
| **Scope** | `in` |
| **Description** | The reference says that a list with its own condition gives a gap. The list of names does not have `FindAll`. This is a remaining form of F-1.10. |
| **Evidence** | `orders.FindAll(IsOpen).ForEach(order => { order.Status = OrderStatus.Approved; });` gives a text with no condition. |
| **Recommendation** | Add `FindAll`. |
| **Reference** | [R-6, scenario "path to a statement"](../phase-04-specification/specification.md); `skills/arch/rule-dsl.md:164` |

<a id="f-2-11"></a>
#### F-2.11 — A call in the head of a loop does not state the exits in its body

| | |
|---|---|
| **File** | `skills/arch/csharp_path.py:438` (`_walk`) |
| **Scope** | `in` |
| **Description** | The condition of a `do` and the last part of a `for` run after the body, but the path does not look at the body. |
| **Evidence** | `if (b) { do { if (a) break; order.Total++; } while (await _mail.Send(order.Id)); }` gives `when b` without `!a`. |
| **Recommendation** | Give a gap when the body can leave the loop. |
| **Reference** | [R-6, scenario "path to a statement"](../phase-04-specification/specification.md) |

<a id="f-2-12"></a>
#### F-2.12 — A constant with the name `P` becomes the name of the property

| | |
|---|---|
| **File** | `skills/arch/rule_dsl_text.py:804` (`_put`) |
| **Scope** | `in` |
| **Description** | The writer uses `P` as a place for the property and then replaces each `P`. |
| **Evidence** | `RuleFor(x => x.Quantity).LessThan(Limits.P)` gives `Quantity < Limits.Quantity`. |
| **Recommendation** | Use a mark that cannot be a C# name. |
| **Reference** | [R-4, scenario "request checks"](../phase-04-specification/specification.md) |

<a id="f-2-13"></a>
#### F-2.13 — A gap can say that a rule is more than one time on one line when it is not

| | |
|---|---|
| **File** | `skills/arch/arch-ontology-components-domain/scripts/domain_model.py:430`, `skills/arch/rule_dsl_text.py:1203` (`merge`) |
| **Scope** | `in` |
| **Description** | A check in one `case` is also tried for the state change of a later `case`. There it gets a gap, and the two results are not the same. The rule then loses its text, and the reason is not true. |
| **Evidence** | A `switch` with `if (order.Paid > order.Total) throw …` in the first `case` and a state change in two sections gives "The code has this rule more than one time on one line". The code has it one time. |
| **Recommendation** | Do not add the check for a statement that it does not guard. |
| **Reference** | [R-6](../phase-04-specification/specification.md); [DD-13](../decisions.md#dd-13) |

<a id="f-2-14"></a>
#### F-2.14 — A configuration value with a tab passes the leak check

| | |
|---|---|
| **File** | `skills/arch/arch-ontology-components-domain/scripts/inspect_domain.py:80`, `skills/arch/arch-ontology-components-behaviour/scripts/inspect_behaviour.py:85` |
| **Scope** | `in` |
| **Description** | The check now also looks for a value with escaped backslashes and quotes. The DSL also escapes a tab and a line break. This is a small remaining part of F-1.13. |
| **Evidence** | A value with a tab in the settings, and `if (path == "tab\there-77xyz") { …; return; }` before a write: exit 0, and the text has the value. |
| **Recommendation** | Use the same escape function as the writer. |
| **Reference** | `2026-12-13.configuration_values_never_recorded`; [FR-22](../decisions.md#fr-22) |

<a id="f-2-15"></a>
#### F-2.15 — Two sentences of the reference are not exact

| | |
|---|---|
| **File** | `skills/arch/rule-dsl.md:65` and `:81` |
| **Scope** | `in` |
| **Description** | The table says that `unknown` tells what occurs when a value is missing. For a SQL check it tells what occurs when the result is unknown, and that is different when the check also has `IS NOT NULL`. Rule 7 permits names without a prefix only in `every` and `index`, but a computed column also has them. |
| **Evidence** | `(closed_at IS NOT NULL) AND (closed_at > modified_at)` gives `unknown: skip`, but the database refuses a row without `closed_at`. `HasComputedColumnSql("[Paid] + [Fee]")` gives `on Order.save` and `set Order.Total = Paid + Fee`. |
| **Recommendation** | Correct the two sentences. |
| **Reference** | [R-12](../phase-04-specification/specification.md); [DD-8](../decisions.md#dd-8) |

<a id="f-2-16"></a>
#### F-2.16 — A check that is switched off in the database is written as active

| | |
|---|---|
| **File** | `skills/arch/arch-ontology-components-domain/scripts/domain_model.py:437` |
| **Scope** | `out` |
| **Description** | The data-store layer records `enforced: false` for such a check. The domain layer does not read this key. The STE sentence was wrong before the change, and the DSL text repeats it. |
| **Evidence** | A check with `"enforced": false` gives `require paid <= total else stop`. |
| **Recommendation** | Read the key, in a later change. |
| **Reference** | Record of the domain layer |

<a id="f-2-17"></a>
#### F-2.17 — `RuleForEach` and `Include` of a validator are left out

| | |
|---|---|
| **File** | `skills/arch/arch-ontology-components-behaviour/scripts/scan_behaviour.py:40` (`RULE_FOR`) |
| **Scope** | `out` |
| **Description** | The scanner reads only `RuleFor`. Each line of the text is true, but the text does not have all the checks, and nothing says so. |
| **Evidence** | A validator with `RuleFor`, `RuleForEach` and `Include(new OtherValidator())` gives one `require`. The STE sentence says "with 1 rule". |
| **Recommendation** | Name the checks that the scanner does not read, in a later change. |
| **Reference** | Record of the behaviour layer |

## Compliance Assessment

- **Requirements:** R-1 to R-3, R-5 and R-7 to R-11 hold. R-4 is broken by F-2.3 and R-6 by F-2.1, F-2.2, F-2.4 and F-2.5. R-12 holds, except for two sentences (F-2.15).
- **Project conventions:** followed. No new dependency (`csharp_path.py` imports `re` only), no placeholder code. A search of all added lines found no name, no e-mail address and no local path. `scripts/check_guardrails.py` passes.
- **Implementation Plan alignment:** aligned. The repair did what its plan says, and Phase 05 records the two more defects that it found and corrected. No undocumented deviation was found.
- **ADR compliance:** `dsl_or_dsl_gap`, `rule_dsl_modules`, `own_cel_checker`, `statements_for_state_kinds`, `five_new_rule_kinds` and `grammar_details_of_the_rule_dsl` are honoured. `conversion_never_guesses` holds for each single condition that was tried. `facts_that_keep_a_text_exact` is not complete: F-2.1, F-2.3 and F-2.4 are facts that the writer needs and does not get. `missing_values_in_the_dsl` is honoured for SQL and broken for request checks by F-2.3.
- **Durable store:** format changes are additive and ids do not change. `configuration_values_never_recorded` holds, except for a value with a tab (F-2.14).
- **Views and pages:** the input with HTML, a script element and three backticks ran again: the views escape it, and the pages use a longer fence.
- **Older files:** T-18 passes; a model without the two keys is valid and is rendered.
- **Samples:** the request rules and all eight `derive` texts of the stored samples were compared with their source. None of them has one of the new defects. The other sample rules were not compared again.
- **Speed:** compared with the base commit, both scanners need about the same time for a long method (520 lines: 3.0 s and 3.2 s). One list with 1,000 new objects needs 55 s; it needed 41 s before. That slowness is older than this change.
- **Test adequacy:** all 25 planned tests are present with a class, a red run and a killed mutant. The suite `tests/arch-ontology` passes (176 tests). Four mutants were made again in a copy (T-21, T-22, T-23, T-25), and each was killed. The expected texts come from the scenarios. F-2.9 names what the tests do not cover.
- **Delegation:** DD-20 to DD-26 agree with the code. DD-18 has one form that the code does not see (F-2.2). DD-17 is not delivered for an `invariant` (F-2.4), and DD-19 does not name that kind. FR-20 and FR-21 hold; FR-22 holds except for F-2.14. In the gate checks of Phase 05, repair rows 3, 4, 8 and 10 agree with the evidence for the suite and the inputs that ran. Row 10 of the first check gives T-7 as evidence for R-4, but T-7 does not use the types that the scanner gives (F-2.9). DD-17 to DD-19 are marked "not material", but they decide which conditions a text states: the Architect should look at them.

**Not checked:** the official CEL parser was not available, so the comparisons with it were not repeated. The other test suites, the look of the views in a browser and the red runs in the history were not checked again.

## Change Delta (if git available)

There is no change after the last commit of the implementation, eb63a78. The repair, against ed2753e (the state of iteration 1):

| File | +/- | Type of change | Issue introduced? |
|---|---|---|---|
| `skills/arch/csharp_path.py` | +530/-0 | new reader of statements | F-2.2, F-2.6, F-2.10, F-2.11 |
| `skills/arch/arch-ontology-components-domain/scripts/scan_domain.py` | +13/-87 | uses the reader | none (F-2.7 and F-2.8 were there at iteration 1) |
| `skills/arch/arch-ontology-components-domain/scripts/domain_model.py` | +6/-3 | definitions, exits of a reaction | none (F-2.4, F-2.5 and F-2.13 were there at iteration 1) |
| `skills/arch/arch-ontology-components-behaviour/scripts/scan_behaviour.py` | +48/-38 | paths, catch blocks, validators | none (F-2.1 was there at iteration 1) |
| `skills/arch/arch-ontology-components-behaviour/scripts/behaviour_model.py` | +12/-15 | facts for the writer | none (F-2.3 was there at iteration 1) |
| `skills/arch/arch-ontology-components-domain/scripts/inspect_domain.py`, `skills/arch/arch-ontology-components-behaviour/scripts/inspect_behaviour.py` | +6/-0 | escaped values | F-2.14 |
| `skills/arch/rule_dsl_text.py`, `rule_dsl.py` | +32/-7 | gaps, SQL words, line break | none (F-2.12 was there at iteration 1) |
| `skills/arch/rule-dsl.md`, `ARCHITECTURE.md` | +31/-6 | reference | none (F-2.15 was there at iteration 1) |
| `tests/arch-ontology/test_rule_dsl.py` | +417/-1 | T-21 to T-25 | F-2.9 |

## Recommendations

- **Must Fix (blocking):** F-2.1 to F-2.5
- **Should Fix (non-blocking):** F-2.6 to F-2.9
- **Consider (optional):** F-2.10 to F-2.17

Each HIGH finding has a small correction: a gap for a form that is not certain, or one fact that goes to the writer. No new design is necessary.

## Approval Status

| | |
|---|---|
| Status | CHANGES REQUESTED |
| Rationale | The promise of the feature is that a DSL text is never wrong. Five ordinary inputs give a wrong text. |
| Next steps | Repair the HIGH findings with a test for each input, through the real scanners. The Architect decides on the draft pull request. |
