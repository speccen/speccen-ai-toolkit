---
type: Retrospective
phase: "07 — Retrospective"
status: COMPLETE
assessment: APPROVED
description: Iteration 8 — F-7.1 to F-7.7 are corrected and no in-scope finding came back; no critical or high finding; 3 medium and 4 low findings in scope, one of them about texts that repair 7 took away
---

# Rule DSL column — Retrospective, iteration 8

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Date:** 2026-12-25
**Reviewer:** Software Architect (review of the draft pull request pending), with AI co-review
**Branch/Commit:** `speccen/factory/2026-12-24.rule_dsl_column`, 8328bef (base a3074a8)

## Summary

| Field | Value |
|---|---|
| Overall Assessment | APPROVED |
| Critical | 0 |
| High | 0 |
| Medium | 3 |
| Low | 4 |
| Info | 0 |

**Key findings:** Repair 7 corrects F-7.1 to F-7.7. No in-scope finding of the first seven iterations came back. **But the promise "a DSL text is never wrong" still does not hold for all code.** A component call is not seen when the code gives an own method by its name, such as `xs.Select(RefundAsync)` (F-8.1). A result of a call can be connected to a lambda parameter with the same name (F-8.3). Both are older than repair 7. **Repair 7 also has a cost:** a `try` that uses an EF Core `DbContext`, and a handler that rolls back a transaction or writes with a static logger, had a right text and now have a gap (F-8.2).

**Method.** The review looked at the whole change, and most at repair 7.

- The evidence inputs of the earlier findings ran again through the real scanners, models and writer. The status tables name the findings for which only the tests ran again.
- About 360 new C# methods, 23 save hooks, 39 validators and 63 SQL conditions ran through the same code. Each text was compared with the code by reading.
- The handler forms ran at 6a7ecfc (before repair 7) and at 8328bef, to find the texts that repair 7 took away.
- 6,247 files with random changes ran in both layers: no error, and no scan of more than 1 s.
- 20 large methods ran at a3074a8, at 6a7ecfc and at 8328bef, to compare the time.
- The complete suite `tests/arch-ontology` ran: 201 tests pass. T-47 to T-50 also ran on the code before repair 7: each one fails there, for the right reason.

Severity as in the earlier iterations: a broken scenario is HIGH in ordinary code, and MEDIUM when the form is less usual. A form that is rare is LOW. F-8.2 breaks no scenario; it is MEDIUM because the code is ordinary and the text was right.

<a id="status-of-iteration-1"></a>
## Status of the findings of iteration 1

| Finding | Status | Now |
|---|---|---|
| [F-1.1](./retrospective-1.md#f-1-1) to [F-1.6](./retrospective-1.md#f-1-6), [F-1.8](./retrospective-1.md#f-1-8) to [F-1.11](./retrospective-1.md#f-1-11) | corrected | a right text or a gap |
| [F-1.7](./retrospective-1.md#f-1-7), [F-1.16](./retrospective-1.md#f-1-16), [F-1.18](./retrospective-1.md#f-1-18) | corrected | a gap with a correct sentence |
| [F-1.13](./retrospective-1.md#f-1-13) | corrected | exit 4, and nothing is written |
| [F-1.14](./retrospective-1.md#f-1-14) | corrected | 260 lines: about 2 s now, 0.9 s at a3074a8 |
| [F-1.12](./retrospective-1.md#f-1-12), [F-1.15](./retrospective-1.md#f-1-15), [F-1.17](./retrospective-1.md#f-1-17) | corrected | their tests pass; the evidence did not run separately |
| [F-1.19](./retrospective-1.md#f-1-19) | corrected in the DSL | the rule has a gap; the record is as before, as DD-25 decided |

<a id="status-of-iteration-2"></a>
## Status of the findings of iteration 2

| Finding | Status | Now |
|---|---|---|
| [F-2.1](./retrospective-2.md#f-2-1) to [F-2.4](./retrospective-2.md#f-2-4), [F-2.6](./retrospective-2.md#f-2-6) to [F-2.8](./retrospective-2.md#f-2-8), [F-2.10](./retrospective-2.md#f-2-10) to [F-2.13](./retrospective-2.md#f-2-13) | corrected | a right text or a gap. F-8.3 has the same consequence as F-2.1, but another cause |
| [F-2.5](./retrospective-2.md#f-2-5), [F-2.9](./retrospective-2.md#f-2-9), [F-2.14](./retrospective-2.md#f-2-14), [F-2.15](./retrospective-2.md#f-2-15) | corrected | their tests pass; the evidence did not run separately |
| [F-2.16](./retrospective-2.md#f-2-16) | corrected in the DSL | a check that is off gives a gap (in the tests); the STE sentence is as before |
| [F-2.17](./retrospective-2.md#f-2-17) | not changed, as DD-32 decided | `rule-dsl.md` states it as a limit |

<a id="status-of-iteration-3"></a>
## Status of the findings of iteration 3

| Finding | Status | Now |
|---|---|---|
| [F-3.1](./retrospective-3.md#f-3-1) to [F-3.8](./retrospective-3.md#f-3-8) | corrected | a right text, a gap, or a short time. For F-3.4, the form of the evidence, `await Notify(order)`, gives the gap; F-8.1 is another form of the same question |
| [F-3.9](./retrospective-3.md#f-3-9) | corrected for the larger part | 260 lines with a component call: 1.3 s now, 0.3 s at a3074a8, 3.0 s when it was found |
| [F-3.10](./retrospective-3.md#f-3-10) | corrected | its tests pass |
| [F-3.11](./retrospective-3.md#f-3-11) | not changed | out of scope; it is in the plan of older defects (O-11) |

<a id="status-of-iteration-4"></a>
## Status of the findings of iteration 4

| Finding | Status | Now |
|---|---|---|
| [F-4.1](./retrospective-4.md#f-4-1) to [F-4.3](./retrospective-4.md#f-4-3) | corrected | a gap, or a short time |
| [F-4.4](./retrospective-4.md#f-4-4) | corrected | its tests pass |

<a id="status-of-iteration-5"></a>
## Status of the findings of iteration 5

| Finding | Status | Now |
|---|---|---|
| [F-5.1](./retrospective-5.md#f-5-1) to [F-5.4](./retrospective-5.md#f-5-4) | corrected | a gap; the scan ends |
| [F-5.5](./retrospective-5.md#f-5-5) | corrected | its tests pass |
| [F-5.6](./retrospective-5.md#f-5-6) | not changed | for information; no work was decided |

<a id="status-of-iteration-6"></a>
## Status of the findings of iteration 6

| Finding | Status | Now |
|---|---|---|
| [F-6.1](./retrospective-6.md#f-6-1) | corrected | the scan ends in both layers; the rule has a gap |
| [F-6.2](./retrospective-6.md#f-6-2) | not changed | out of scope (O-13). The file of the evidence still does not end within 8 s |
| [F-6.3](./retrospective-6.md#f-6-3) | not changed | out of scope (O-14). The later statements still have no rule |
| [F-6.4](./retrospective-6.md#f-6-4) | corrected | T-46 passes |
| [F-6.5](./retrospective-6.md#f-6-5) | not changed | for information; no work was decided |

<a id="status-of-iteration-7"></a>
## Status of the findings of iteration 7

| Finding | Status | Now |
|---|---|---|
| [F-7.1](./retrospective-7.md#f-7-1) | corrected | the three inputs give a gap in both layers. 27 more forms of the value before `?? throw` give a right `require` or a gap |
| [F-7.2](./retrospective-7.md#f-7-2) | corrected | each input of the evidence gives a gap. F-8.1 has two forms that no finding named before |
| [F-7.3](./retrospective-7.md#f-7-3) | corrected | the branch ends at the right place; the record and the STE sentence are right too |
| [F-7.4](./retrospective-7.md#f-7-4) | corrected | `1: call MailAccess.Send`, `2: call AuditAccess.Log`, and no `other` line |
| [F-7.5](./retrospective-7.md#f-7-5) | corrected | a gap that names the word |
| [F-7.6](./retrospective-7.md#f-7-6) | corrected | the `other` line is there |
| [F-7.7](./retrospective-7.md#f-7-7) | corrected | T-47 to T-50 have these inputs, and are red on the code before repair 7 |

## Findings by Severity

### MEDIUM

<a id="f-8-1"></a>
#### F-8.1 — An own method that the code gives by its name, or a delegate from a list, hides a component call

| | |
|---|---|
| **File** | `skills/arch/arch-ontology-components-behaviour/scripts/scan_behaviour.py:124` (`_hidden`), `:121` (`CALL`) |
| **Scope** | `in` for the DSL text; the record and the STE sentence did not have the call before. Not from repair 7: the text is the same at 6a7ecfc |
| **Description** | `_hidden` finds a call only as a name with a `(` after it. Two forms run a method without this. In the first, the code gives an own method by its name to `Select`, `ForEach` or `Task.Run`. In the second, the code takes a delegate from a list and calls it: `undo[0]()` or `undo.Pop()()`. With a lambda (`xs.Select(x => RefundAsync(x))`) the rule has the correct gap. |
| **Evidence** | `if (a) { await _mail.Send(1); } else if (k == 1) { await _orders.Cancel(1); } else { await Task.WhenAll(xs.Select(RefundAsync)); }`, where the own method `RefundAsync` calls `_payments.Charge`, gives `other: skip`. The reference says that `skip` means "the line calls no component". In a handler: `catch (PaymentFailedException) { ids.ForEach(Restore); await _mail.Send(1); throw; }` gives only `call MailAccess.Send` and `throw`. `while (undo.Count > 0) await undo.Pop()();`, a usual way to undo earlier steps, is also not in the text. |
| **Consequence** | The text says that a branch does nothing, or that a handler does not undo a step, and the code does. |
| **Recommendation** | Give the gap when the name of an own method stands in the part without a `(` after it, and when a `(` follows a `)` or a `]`. |
| **Reference** | [R-6, scenarios "no wrong text" and "a call in a handler that the record does not hold"](../phase-04-specification/specification.md); ADR [facts_that_keep_a_text_exact](../adrs/2026-12-24.facts_that_keep_a_text_exact.md); `skills/arch/rule-dsl.md:194`, `:196` |

<a id="f-8-2"></a>
#### F-8.2 — Repair 7 takes away right texts: a `DbContext` in the `try`, a transaction or a static logger in the handler

| | |
|---|---|
| **File** | `skills/arch/arch-ontology-components-behaviour/scripts/scan_behaviour.py:129` (`_hidden`, `mine`), `:161` (`_of_a_library`); `behaviour_model.py:375` (`in_try`) |
| **Scope** | `in` — repair 7 (df35876). No text is wrong |
| **Description** | `_hidden` counts each field whose type is in the codebase as a component, also a `DbContext`. The model does not: `behaviour_model.py` leaves a context out of the components. Before repair 7 this had an effect only in a handler and in a branch. Now it also has an effect in each `try`. In a handler, each call on an object with an unknown type now gives a gap too. |
| **Evidence** | `try { _db.Orders.Add(order); await _db.SaveChangesAsync(); await _payments.Charge(order.Id, 1); } catch (PaymentFailedException) { await _orders.Cancel(order.Id); throw; }` had the right text at 6a7ecfc, and now gives "The code at line … does more than the record holds". The same occurs in a `try` with `_db.Orders.FindAsync(…)`, a query on `_db.Orders`, `_db.Database.BeginTransactionAsync()`, `this.Validate(order)` or `_pricing.Rate`. `Validate(order)` without `this.` still has a text. In a handler, these calls lose the text: `tx.RollbackAsync()`, `Log.Error(ex, "x")`, `Activity.Current?.SetStatus(…)`, `sw.Stop()`, `order.MarkFailed("x")` and `order.Lines.First()`. |
| **Consequence** | A manager that uses EF Core and one more component gets few `sequence` texts. The reason in the gap is not exact: a context is not a component, and a stopwatch cannot use one. The four samples do not have this code, so they do not show it, and the record of repair 7 does not name it. |
| **Recommendation** | Leave the contexts out of `mine`, as the model does. Read the type of `var tx = await _db.Database.BeginTransactionAsync()`, and add usual static classes such as `Log`, `Activity` and `Stopwatch` to `LIBRARY`. Or say in the reference that these forms give a gap. |
| **Reference** | `skills/arch/rule-dsl.md:194` ("a component in the `try` that the record does not hold", "a call in the handler that can use a component"); [R-6, scenario "a call in a handler that the record does not hold"](../phase-04-specification/specification.md) |

<a id="f-8-3"></a>
#### F-8.3 — The result of a call is connected to a lambda parameter with the same name

| | |
|---|---|
| **File** | `skills/arch/arch-ontology-components-behaviour/scripts/scan_behaviour.py:168` (`_names_again`) |
| **Scope** | `in` for the DSL text; the record named the same source before |
| **Description** | A `derive` text says that an argument is the result of an earlier call. `_names_again` gives a gap when the method has more than one variable with that name. It looks for a word before the name, such as `var` or a type. It does not see the parameter of a lambda without a type: `id => …` or `(id) => …`. With `async id => …` or `(int id) => …` the rule has the correct gap. |
| **Evidence** | `foreach (var x in xs) { var id = await _orders.Create(x, 1); order.Total += 1; } await Task.WhenAll(xs.Select(id => _reviews.Flag(id)));` gives `call id = OrderAccess.Create` and `call ReviewAccess.Flag(orderId: id)`. In the code, the second call gets the items of `xs`. This is correct C# in each version of the language. When the two calls have different conditions, the rule has a gap. |
| **Consequence** | A reader sees a data flow that the code does not have. |
| **Recommendation** | Count a name before `=>` as one more variable. `declared` in `scan_domain.py` already does this. |
| **Reference** | [R-6, scenario "a value from a call"](../phase-04-specification/specification.md); `skills/arch/rule-dsl.md` (`derive`) |

### LOW

<a id="f-8-4"></a>
#### F-8.4 — A list of components that the method makes with `var` counts as a list of a library

| | |
|---|---|
| **File** | `skills/arch/arch-ontology-components-behaviour/scripts/scan_behaviour.py:161` (`_of_a_library`) |
| **Scope** | `in` |
| **Description** | For `var ships = new List<IShippingAccess> { … }`, the scanner keeps only the name `List`. It does not look at the type between `<` and `>`. A call on an item of the list then counts as a call of a library. |
| **Evidence** | `var ships = new List<IShippingAccess> { _shipping }; try { await _payments.Charge(1, 2); } catch (PaymentFailedException) { await ships[0].Ship(1); await _mail.Send(1); throw; }` gives a handler without the shipping. `ships.First().Ship(1)` and a `Dictionary<string, IShippingAccess>` give the same. With `List<IShippingAccess> ships = new() { … }` and with a field, the rule has the correct gap. |
| **Recommendation** | Keep the type arguments of the `new`. |
| **Reference** | [R-6, scenario "a call in a handler that the record does not hold"](../phase-04-specification/specification.md) |

<a id="f-8-5"></a>
#### F-8.5 — A long chain of type arguments before `?? throw` makes the scan slow

| | |
|---|---|
| **File** | `skills/arch/csharp_path.py:34` (`TYPES`), `:35` (`ONE_VALUE`) |
| **Scope** | `in` — repair 7 |
| **Description** | `TYPES` accepts `.`, names, `<` and `>`. The next part of the pattern accepts a `.` and a name too. When the value does not fit the pattern, a chain `A<B>.C<D>.E<F>` without parentheses can be divided in many ways. The time becomes two times as long for each part. |
| **Evidence** | `var x = A<B>.C0<D>.C1<D>… + 1 ?? throw new InvalidOperationException();`: 14 parts 0.15 s, 18 parts 2.4 s, 22 parts 41 s. At 6a7ecfc each needs 0.02 s. A chain with calls, such as `.F<A>().G<B>()`, has no such growth, and no usual code with more than three such parts is known. |
| **Recommendation** | Let the type arguments end at the `>` that closes the first `<`, for example with `after_types`. |
| **Reference** | [DD-44](../decisions.md#dd-44); [F-3.2](./retrospective-3.md#f-3-2) and [F-4.2](./retrospective-4.md#f-4-2) had the same type of cause in ordinary code |

<a id="f-8-6"></a>
#### F-8.6 — The stored reference and specification describe the state before repair 7

| | |
|---|---|
| **File** | `.speccen/features/2026-12-24.rule_dsl_column/reference.md:365`, `:432` to `:439`; `specification.md:45`; `test-register.md:3` in the same folder; `phase-08-reference/reference.md:432`; `phase-06-close-out/doc-technical.md:52`; `pr-description.md:21` |
| **Scope** | `in` |
| **Description** | The review round and repair 7 came after Phases 06 and 08. The documents of these phases, and their copies in the durable store, were not made again. |
| **Evidence** | The reference says "A DSL text can be wrong for the six forms below" and lists F-7.1 to F-7.6 as open; they are corrected. It says that all 9 ADRs are pending; they are decided. The stored specification does not have the four new scenarios, and the stored test register has 46 tests, not 50. |
| **Recommendation** | Make these documents again after the last repair and before the merge. Put the open findings of this report in the place of F-7.1 to F-7.7. |
| **Reference** | [R-12](../phase-04-specification/specification.md) for the documents of the DSL; the durable store is the source for later work |

<a id="f-8-7"></a>
#### F-8.7 — The tests do not have the inputs of F-8.1 to F-8.5

| | |
|---|---|
| **File** | `tests/arch-ontology/test_rule_dsl.py:1175` (T-26), `:1986` (T-48), `:1967` (T-47) |
| **Scope** | `in` |
| **Description** | T-48 has eleven forms of a hidden call, but no name of a method without a `(`, no delegate from a list, and no list that the method makes. Its forms that must keep a text do not have a `DbContext`, a transaction or a static logger. T-26 has no lambda parameter with the name of a result. |
| **Evidence** | All 201 tests of `tests/arch-ontology` pass while F-8.1 to F-8.5 occur. |
| **Recommendation** | Add each input together with its correction. For F-8.2, add the forms that must have a text. |
| **Reference** | [Test Plan](../phase-04-specification/phase.md#test-plan), T-26, T-47 and T-48 |

## Compliance Assessment

- **Requirements:** R-1 to R-5 and R-7 to R-12 hold for all inputs that ran. R-6 is broken by F-8.1 and F-8.3 in less usual forms, and by F-8.4 in a rare form. No ordinary form was found that breaks it.
- **Project conventions:** followed. No new dependency and no placeholder code. A search of the added lines found no e-mail address and no local path. `scripts/check_guardrails.py` passes.
- **Implementation Plan alignment:** aligned. Repair 7 changed seven files, and all are in its plan. No deviation was found that is not recorded. The effect of F-8.2 is not in the record.
- **ADR compliance:** the nine ADRs are decided, so they are fences.
  - `dsl_or_dsl_gap`: honoured. Each rule that was generated has a text or a gap.
  - `conversion_never_guesses`: honoured by repair 7. The value before `?? throw` is now a closed form, and `other` and `unknown` give a gap that names the word.
  - `facts_that_keep_a_text_exact`: honoured by repair 7. It is not honoured for the inputs of F-8.1, F-8.3 and F-8.4, which are older than repair 7.
  - `grammar_details_of_the_rule_dsl`, `rule_dsl_modules`, `own_cel_checker`, `missing_values_in_the_dsl`, `statements_for_state_kinds` and `five_new_rule_kinds`: no conflict was found. Repair 7 does not change the grammar, the checker or a kind.
- **Durable store:** format changes are additive; repair 7 adds no key to a record. `configuration_values_never_recorded` holds: a value with a backslash and a value without one, each put in a condition, gave exit 4, and nothing was written. The nine ADRs are active entries in the store. F-8.6 names the documents that are behind.
- **Older files:** the test for a model without `dsl` and `dsl_gap` passes (T-18). Repair 7 did not change the views or the pages.
- **Documents:** `rule-dsl.md` agrees with the code for all inputs that ran, except line 194 for F-8.1 and F-8.2.
- **SQL and validators:** nothing found. 63 conditions and 39 validators gave a right text or a gap.
- **Domain layer:** nothing found in 49 methods and 23 save hooks.
- **Errors:** the behaviour scan stops with a `RecursionError` for 600 `if` statements, one in the other, without braces. No real code has this, and the result is the same at a3074a8, so it is not a finding of this change.
- **Speed:** F-8.5 is the only new slow input. The other large methods need the same time as before repair 7. A very long comment (300 lines) in one statement is slow, but it was equally slow at a3074a8.
- **Test adequacy:** the markers of all 50 planned tests are present. T-47 to T-50 assert texts, gaps and equal routes from the requirement, not the form of the code. T-49 compares each form with the same code in braces, which is a strong test. F-8.7 names what the tests do not cover.
- **Samples:** the four ontology samples were made again in a copy: no difference.
- **Delegation:** 44 of the 52 delegated decisions are adopted in the review round. DD-1, DD-2, DD-10 to DD-12, DD-15, DD-16 and DD-52 still have the status `DELEGATED`; each one is marked "not material". FR-40 to FR-43 hold: no key changed, only the standard library is used, and repair 7 adds no guess. In the check of repair 7, rows 3, 4, 5, 6, 9 and 12 agree with the evidence that was looked at again. For row 3, each input of F-7.1 to F-7.6 was run. No decision of repair 7 is recorded, because its plan says that none is open; which calls "can use a component" was such a choice (F-8.2).

**Older defects:** F-6.2 (O-13) and F-6.3 (O-14) ran again: no change. The status of the others did not change, as far as this review saw; they did not run separately.

**Not checked:** the official CEL parser and a .NET compiler were not available. The look of the views in a browser, the red runs in the history, the mutants, the test register script and the test suites outside `tests/arch-ontology` were not checked again. The large codebase of the record of repair 7 was not available, so the number of texts that F-8.2 takes away in real code is not known.

## Change Delta (if git available)

Repair 7, against 6a7ecfc:

| File | +/- | Type of change | Issue introduced? |
|---|---|---|---|
| `skills/arch/csharp_path.py` | +29/-3 | a closed form for the value before `?? throw`; the end of a statement and the labels of a `switch` | F-8.5 |
| `skills/arch/arch-ontology-components-domain/scripts/scan_domain.py` | +19/-15 | `_chains` uses the reader of the statements | none |
| `skills/arch/arch-ontology-components-behaviour/scripts/scan_behaviour.py` | +18/-14 | `this.` before a component; both results of `_hidden` for a handler; the `try` | F-8.2 (F-8.1, F-8.3 and F-8.4 are older) |
| `skills/arch/arch-ontology-components-behaviour/scripts/behaviour_model.py` | +3/-2 | the gap for a component in the `try` | F-8.2 |
| `skills/arch/rule_dsl_text.py` | +2/-0 | the words `other` and `unknown` | none |
| `skills/arch/rule-dsl.md` | +4/-3 | the reasons for a gap | none (see F-8.2 for line 194) |
| `tests/arch-ontology/test_rule_dsl.py` | +110/-0 | T-47 to T-50 | F-8.7 |

## Recommendations

- **Must Fix (blocking):** none
- **Should Fix (non-blocking):** F-8.1, F-8.2 and F-8.3, each with its input in a test (F-8.7). F-8.6 before the merge, in each case
- **Consider (optional):** F-8.4 and F-8.5. The older defects O-1 to O-14 are planned as a separate change

## Approval Status

| | |
|---|---|
| Status | APPROVED |
| Rationale | There is no critical or high finding, F-7.1 to F-7.7 are corrected, and no in-scope finding came back. Two less usual forms and one rare form still give a wrong text. Repair 7 also gives a gap for ordinary code that had a right text. |
| Next steps | The Architect decides: correct F-8.1 to F-8.3 first, or name them as known limits in the pull request. Then make the reference, the close-out and the pull request description again (F-8.6). |
