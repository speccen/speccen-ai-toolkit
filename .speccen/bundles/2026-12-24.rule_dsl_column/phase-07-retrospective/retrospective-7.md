---
type: Retrospective
phase: "07 — Retrospective"
status: COMPLETE
assessment: APPROVED
description: Iteration 7 — all in-scope findings of iterations 1 to 6 are corrected and none came back; no critical or high finding; 3 medium and 4 low findings in scope, in less usual forms of code
---

# Rule DSL column — Retrospective, iteration 7

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Date:** 2026-12-25
**Reviewer:** Software Architect (review of the draft pull request pending), with AI co-review
**Branch/Commit:** `speccen/factory/2026-12-24.rule_dsl_column`, 372b85f (base a3074a8)

## Summary

| Field | Value |
|---|---|
| Overall Assessment | APPROVED |
| Critical | 0 |
| High | 0 |
| Medium | 3 |
| Low | 4 |
| Info | 0 |

**Key findings:** The sixth repair holds: a method with `=>` and a lambda with statements does not stop the scan. No in-scope finding of the first six iterations came back. **But the promise "a DSL text is never wrong" does not hold for all code.** Three less usual forms give a wrong text: a `?? throw` in a lambda or in a second variable (F-7.1), a component call in a handler that the scanner does not know, such as `this._orders.Cancel(…)` (F-7.2), and a `try` or an `await foreach` directly after `else` (F-7.3). Three rare forms also give one (F-7.4 to F-7.6). All six are older than repair 6, and the earlier iterations did not find them.

**Method.** The review looked at the whole change.

- The evidence inputs of the earlier findings ran again through the real scanners, models and writer. The status tables name the findings for which only the tests ran again, or no work was decided.
- About 330 new C# methods, 26 save hooks, 24 request attributes, 45 validators and 60 SQL conditions ran through the same code. Each text was compared with the code by reading.
- About 3,960 files with random changes ran in both layers: no error, and no scan of more than 3 s.
- 13 large files ran at a3074a8 and at 372b85f, to compare the time.
- Each new finding was reproduced. The inputs of F-7.2 to F-7.6 also ran at a3074a8, where no DSL text exists.

Severity as in the earlier iterations: a broken scenario is HIGH in ordinary code, and MEDIUM when the form is less usual. A form that is rare is LOW.

<a id="status-of-iteration-1"></a>
## Status of the findings of iteration 1

| Finding | Status | Now |
|---|---|---|
| [F-1.1](./retrospective-1.md#f-1-1) to [F-1.11](./retrospective-1.md#f-1-11) | corrected | a right text or a gap. F-7.1 is another defect in the code that corrected F-1.11 |
| [F-1.12](./retrospective-1.md#f-1-12), [F-1.15](./retrospective-1.md#f-1-15), [F-1.17](./retrospective-1.md#f-1-17) | corrected | their tests pass; the evidence did not run separately |
| [F-1.13](./retrospective-1.md#f-1-13) | corrected | exit 4 in both layers for a backslash, a tab and two spaces; exit 4 in the domain layer also for quotes, HTML signs and characters that are not ASCII |
| [F-1.14](./retrospective-1.md#f-1-14) | corrected | the largest file: 7.5 s at a3074a8, 11.3 s now |
| [F-1.16](./retrospective-1.md#f-1-16), [F-1.18](./retrospective-1.md#f-1-18) | corrected | a gap with a correct sentence |
| [F-1.19](./retrospective-1.md#f-1-19) | corrected in the DSL | the rule has a gap; the record is as before, as DD-25 decided |

<a id="status-of-iteration-2"></a>
## Status of the findings of iteration 2

| Finding | Status | Now |
|---|---|---|
| [F-2.1](./retrospective-2.md#f-2-1) to [F-2.8](./retrospective-2.md#f-2-8), [F-2.10](./retrospective-2.md#f-2-10) to [F-2.15](./retrospective-2.md#f-2-15) | corrected | a right text, a gap, exit 4, or a correct sentence in the reference |
| [F-2.9](./retrospective-2.md#f-2-9) | corrected | its tests pass |
| [F-2.16](./retrospective-2.md#f-2-16) | corrected in the DSL | a check that is off gives a gap (in the tests); the STE sentence is as before |
| [F-2.17](./retrospective-2.md#f-2-17) | not changed, as DD-32 decided | `rule-dsl.md` states it as a limit |

<a id="status-of-iteration-3"></a>
## Status of the findings of iteration 3

| Finding | Status | Now |
|---|---|---|
| [F-3.1](./retrospective-3.md#f-3-1) to [F-3.8](./retrospective-3.md#f-3-8) | corrected | a right text, a gap, or a short time. For F-3.4, a branch of a `route` has the gap; F-7.2 is the same question for a handler |
| [F-3.9](./retrospective-3.md#f-3-9) | corrected for the larger part | a large file needs up to 1.5 times the time of a3074a8, and one form 2.3 times (2.1 s) |
| [F-3.10](./retrospective-3.md#f-3-10) | corrected | its tests pass |
| [F-3.11](./retrospective-3.md#f-3-11) | not changed | out of scope |

<a id="status-of-iteration-4"></a>
## Status of the findings of iteration 4

| Finding | Status | Now |
|---|---|---|
| [F-4.1](./retrospective-4.md#f-4-1) to [F-4.3](./retrospective-4.md#f-4-3) | corrected | a right text, a gap, or a short time. F-7.1 has a `throw` in a lambda too, but another cause |
| [F-4.4](./retrospective-4.md#f-4-4) | corrected | its tests pass |

<a id="status-of-iteration-5"></a>
## Status of the findings of iteration 5

| Finding | Status | Now |
|---|---|---|
| [F-5.1](./retrospective-5.md#f-5-1) to [F-5.4](./retrospective-5.md#f-5-4) | corrected | a right text or a gap; the scan ends |
| [F-5.5](./retrospective-5.md#f-5-5) | corrected | its tests pass |
| [F-5.6](./retrospective-5.md#f-5-6) | not changed | for information; no work was decided |

<a id="status-of-iteration-6"></a>
## Status of the findings of iteration 6

| Finding | Status | Now |
|---|---|---|
| [F-6.1](./retrospective-6.md#f-6-1) | corrected | five forms in the domain layer and three in the behaviour layer: the scan ends, and each rule has a gap |
| [F-6.2](./retrospective-6.md#f-6-2) | not changed | out of scope. The file of the evidence still does not end within 8 s, now and at a3074a8 |
| [F-6.3](./retrospective-6.md#f-6-3) | not changed | out of scope. The later statements still have no rule |
| [F-6.4](./retrospective-6.md#f-6-4) | corrected | T-46 puts 32 forms of statements in 39 forms of a member, in both layers |
| [F-6.5](./retrospective-6.md#f-6-5) | not changed | for information; no work was decided |

## Findings by Severity

### MEDIUM

<a id="f-7-1"></a>
#### F-7.1 — A `?? throw` in a lambda or in a second variable is written as a check of the first name

| | |
|---|---|
| **File** | `skills/arch/csharp_path.py:34` (`OR_THROW`), `:435` (`_before`) |
| **Scope** | `in` — since repair 1 (11c9f70) |
| **Description** | The pattern for `x = value ?? throw new E()` accepts any text as the value. The value can then hold the `=>` of a lambda, the start of a query, or a comma and a second variable. The text gives the check to the first name of the statement. In a lambda, the `throw` does not occur at that line. With two variables, the check is on the wrong variable, and the real check is missing. |
| **Evidence** | `Func<string, string> get = n => _cfg[n] ?? throw new InvalidOperationException(n); … if (a) await _mail.Send(1);` gives `require get != null else throw InvalidOperationException`. `var q = from o in os select o.Name ?? throw new InvalidOperationException();` gives `require q != null`. `string x = order.Name?.Trim(), y = b ?? throw new InvalidOperationException(); order.Status = OrderStatus.Closed;` gives `require x != null`; in the code, `x` can be null, and `y` has the check. Both layers do this. |
| **Consequence** | A reader sees a condition that the code does not have. With two variables, a condition of the code is also lost. |
| **Recommendation** | Give the gap when the value has a `=>`, a query, or a comma outside all brackets. |
| **Reference** | [R-6, scenarios "no wrong text" and "path to a statement"](../phase-04-specification/specification.md); `skills/arch/rule-dsl.md` (a `throw` in a lambda gives a gap for the code after it) |

<a id="f-7-2"></a>
#### F-7.2 — A handler does not show a component call that the record does not hold

| | |
|---|---|
| **File** | `skills/arch/arch-ontology-components-behaviour/scripts/scan_behaviour.py:387` (`scan`), `:129` (`_hidden`) |
| **Scope** | `in` for the DSL text; the record and the STE sentence did not have the call before |
| **Description** | The reference says that a `sequence` has a gap when the handler has a call that the record does not hold. `_hidden` finds two things: a known component, and any other call that can use a component. For a branch of a `route` the code uses both. For a `catch` and a `finally` it uses only the first. `_hidden` also does not know `this._orders` as the component `_orders`. |
| **Evidence** | `catch (PaymentFailedException) { await _mail.Send(1); await this._orders.Cancel(1); throw; }` gives `call MailAccess.Send` and `throw`. The cancel is not there. The same occurs with `_sp.GetRequiredService<IOrderAccess>().Cancel(1)`, with `order.CancelAsync(this._orders)`, with a method of a base class such as `RollbackOrder(order)`, and with `this._mail.Send(1)` in a `finally`. `base.Undo(order)`, `_uow.Orders.Cancel(1)` and `_orders?.Cancel(1)` give the gap. |
| **Consequence** | The text says that the operation does not undo the order, and it does. This is the main fact of a `sequence`. The form is less usual: a class that writes `this.` before each component gets no rule, so the class must use both styles. |
| **Recommendation** | Use both results of `_hidden` for a handler, as for a branch, and read `this.` before the name of a component. If this gives too many gaps for a call of a logger or a helper, state the limit in the reference. |
| **Reference** | `skills/arch/rule-dsl.md:193`; [R-6, scenario "no wrong text"](../phase-04-specification/specification.md). [F-3.4](./retrospective-3.md#f-3-4) had the same severity for a `route` |

<a id="f-7-3"></a>
#### F-7.3 — A `try` or an `await foreach` directly after `else` takes the next statement into the branch

| | |
|---|---|
| **File** | `skills/arch/arch-ontology-components-domain/scripts/scan_domain.py:173` (`_body_end`), `:60` (`HEAD`) |
| **Scope** | `in` for the DSL text; the branches in the record and the STE sentence were wrong in the same way before |
| **Description** | `_body_end` finds the end of a branch without `{ }`. It knows `foreach`, `for`, `while`, `using`, `lock` and `switch`. It does not know `try`, `await foreach`, `checked`, `unchecked` and `unsafe`. For these it reads to the next `;` outside all brackets, which is the end of the next statement. |
| **Evidence** | `if (k == 1) await _mail.Send(1); else try { await _audit.Log(1); } catch (Exception) { order.Total = 1; } await _reviews.Flag(1);` gives `other:` with `call AuditAccess.Log` and `call ReviewAccess.Flag`. The code calls `ReviewAccess.Flag` also when `k == 1`. `else await foreach (var x in xs) { … }` gives the same, and so does `else if (k == 2) await foreach (…) { … }`. With `foreach`, `for`, `while`, `do` and `lock`, and with `{ }` after `else`, the text is right. |
| **Consequence** | The text says that a call has a condition. In the code it always occurs. |
| **Recommendation** | Let `_body_end` read these forms, with all `catch` and `finally` blocks, or give the `route` a gap when a branch starts with one of them. |
| **Reference** | [R-6, scenarios "no wrong text" and "path to a statement"](../phase-04-specification/specification.md); [DD-37](../decisions.md#dd-37) |

### LOW

<a id="f-7-4"></a>
#### F-7.4 — `? default :` in a `case` is read as the `default` of the `switch`

| | |
|---|---|
| **File** | `skills/arch/arch-ontology-components-domain/scripts/scan_domain.py:62` (`CASE_LABEL`), `:225` (`_chains`) |
| **Scope** | `in` for the DSL text; the branches in the record and the STE sentence were wrong in the same way before |
| **Description** | The pattern takes each `default` with a colon after it as a label. In `a ? default : 5` it is a value. The `case` then ends there, and the rest of its code becomes the `other` line. |
| **Evidence** | `switch (k) { case 1: var v = a ? default : order.Id; await _mail.Send(v); break; case 2: await _audit.Log(1); break; }` gives `1: skip`, `2: call AuditAccess.Log` and `other: call MailAccess.Send`. In the code, `case 1` sends the mail, and each other value does nothing. |
| **Recommendation** | Take `default` as a label only at the start of a statement. |
| **Reference** | [R-6, scenario "no wrong text"](../phase-04-specification/specification.md) |

<a id="f-7-5"></a>
#### F-7.5 — A condition with the name `other` reads as the last line of a `route`

| | |
|---|---|
| **File** | `skills/arch/rule_dsl_text.py:1154` (`_route`) |
| **Scope** | `in` |
| **Description** | A branch line starts with its condition. When the condition is only a variable with the name `other`, the line is the same as the `other` line of the grammar. |
| **Evidence** | `if (phone) await _mail.Send(1); else if (email) await _audit.Log(1); else if (other) await _reviews.Flag(1);` gives `other: call ReviewAccess.Flag`. This reads as "in all other cases". When such a branch is not the last one, the checker refuses the text, and the rule has a gap. |
| **Recommendation** | Give the gap when a condition is exactly `other`, or write it in brackets if the grammar reads that as a condition. |
| **Reference** | [R-6, scenario "no wrong text"](../phase-04-specification/specification.md); `skills/arch/rule-dsl.md:46` |

<a id="f-7-6"></a>
#### F-7.6 — A line with `#` between `}` and `else` hides the rest of the chain

| | |
|---|---|
| **File** | `skills/arch/arch-ontology-components-domain/scripts/scan_domain.py:210` (`_chains`) |
| **Scope** | `in` for the DSL text; the record and the STE sentence did not have the branch before |
| **Description** | After a branch, the scanner looks for the word `else`. It goes past spaces and comments, but not past a `#region` or a `#pragma` line. |
| **Evidence** | `if (k == 1) { await _mail.Send(1); } else if (k == 2) { await _audit.Log(1); }`, then a line `#region rest`, then `else { await _shipping.Ship(1); }`, gives a `route` with two lines and no `other`. Nothing shows the shipping. |
| **Recommendation** | Go past such a line, or give a gap when one follows a branch. |
| **Reference** | [R-6, scenario "no wrong text"](../phase-04-specification/specification.md); [DD-37](../decisions.md#dd-37) |

<a id="f-7-7"></a>
#### F-7.7 — The tests do not have the inputs of F-7.1 to F-7.6

| | |
|---|---|
| **File** | `tests/arch-ontology/test_rule_dsl.py:1013` (T-21), `:1537` (T-32), `:1728` (T-36), `:1847` (T-40), `:1934` (T-46) |
| **Scope** | `in` |
| **Description** | The tests for an exit, a handler, a branch and a member have no input with these forms. T-46 has `await foreach` as a statement, but not after `else`. |
| **Evidence** | All 197 tests of `tests/arch-ontology` pass while F-7.1 to F-7.6 occur. |
| **Recommendation** | Add each input together with its correction. |
| **Reference** | [Test Plan](../phase-04-specification/phase.md#test-plan), T-21, T-32, T-36, T-40 and T-46 |

## Compliance Assessment

- **Requirements:** R-1 to R-5 and R-7 to R-12 hold for all inputs that ran. R-6 is broken by F-7.1 to F-7.6, in less usual and rare forms. No ordinary form was found that breaks it.
- **Project conventions:** followed. No new dependency and no placeholder code. A search of the added lines found no person's name, no e-mail address and no local path. `scripts/check_guardrails.py` passes.
- **Implementation Plan alignment:** aligned. Repair 6 changed three files, and all are in its plan or in Deviation 5. No deviation was found that is not recorded.
- **ADR compliance:** `dsl_or_dsl_gap` holds: each rule that was generated has a text or a gap. `conversion_never_guesses` and `facts_that_keep_a_text_exact` are not honoured for the inputs of F-7.1 to F-7.6. No conflict was found with the other ADRs of the bundle.
- **Durable store:** format changes are additive. `configuration_values_never_recorded` holds: each configuration value that was put in a condition gave exit 4, and nothing was written.
- **Views and pages:** a text with HTML, a script element, an image element and four backticks was rendered in both layers. The views escape it, and the pages keep it in a longer fence or in inline code.
- **Older files:** a model without `dsl` and `dsl_gap` gives a view and pages in both layers.
- **Documents:** `rule-dsl.md:193` promises a gap that F-7.2 does not give. The other limits agree with the code for all inputs that ran, except the forms of the findings.
- **SQL:** 60 conditions gave a right text or a gap. No crash.
- **Speed:** no new very slow input. The 13 large files need between 1.0 and 2.3 times the time of a3074a8; the longest scan is 11.3 s (7.5 s before).
- **Test adequacy:** the markers of all 46 planned tests are present, and `tests/arch-ontology` passes (197 tests). The tests assert texts and gaps from the requirement. F-7.7 names what they do not cover.
- **Samples:** the four ontology samples were made again in a copy: no difference.
- **Delegation:** DD-49 to DD-51 agree with the code: T-46 has the 32 and 39 forms that DD-49 names. FR-38 and FR-39 hold: no key of a record changed, and only the standard library is used. In the gate check of repair 6, rows 3, 5, 6, 9 and 12 agree with the evidence that was looked at again. DD-37 says that a `route` states each branch in full or has a gap; F-7.3 to F-7.6 are forms for which this is not so. DD-17 to DD-19, DD-33, DD-35, DD-37, DD-41 to DD-43 and DD-46 to DD-51 are marked "not material", but they decide which conditions a text states: the Architect should look at them.

**Not checked:** the official CEL parser and a .NET compiler were not available. The look of the views in a browser, the red runs in the history, the mutants, the test register script and the test suites outside `tests/arch-ontology` were not checked again. The random comparison of conditions by value from iteration 6 did not run again; repair 6 did not change that code.

## Change Delta (if git available)

Repair 6, against 444d340 (the state of iteration 6):

| File | +/- | Type of change | Issue introduced? |
|---|---|---|---|
| `skills/arch/csharp_path.py` | +21/-1 | the end of a lambda that the text cuts off; the block of a lambda is not a body | none (F-7.1 came with repair 1) |
| `skills/arch/rule-dsl.md` | +2/-0 | what `depends on` does not show | none |
| `tests/arch-ontology/test_rule_dsl.py` | +65/-0 | T-46 | none (F-7.7 is older) |

## Recommendations

- **Must Fix (blocking):** none
- **Should Fix (non-blocking):** F-7.1, F-7.2 and F-7.3, each with its input in a test (F-7.7)
- **Consider (optional):** F-7.4, F-7.5 and F-7.6. F-6.2 and F-6.3 are older than this change: a separate issue for each

## Approval Status

| | |
|---|---|
| Status | APPROVED |
| Rationale | There is no critical or high finding, and no in-scope finding came back. Six less usual or rare forms still give a wrong text, so the sentence "a DSL text is never wrong" is not yet true for all code. |
| Next steps | Name F-7.1 to F-7.7 in the pull request, or correct them first. The Architect decides on the draft pull request. |
