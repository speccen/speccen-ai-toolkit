---
type: Retrospective
phase: "07 — Retrospective"
status: COMPLETE
assessment: CHANGES REQUESTED
description: Iteration 3 — one form of F-1.6 is still there (high); all findings of iteration 2 are corrected or decided; 3 medium, 6 low and 1 info new findings
---

# Rule DSL column — Retrospective, iteration 3

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Date:** 2026-12-24
**Reviewer:** Software Architect (review of the draft pull request pending), with AI co-review
**Branch/Commit:** `speccen/factory/2026-12-24.rule_dsl_column`, 15222f0 (base a3074a8)

## Summary

| Field | Value |
|---|---|
| Overall Assessment | CHANGES REQUESTED |
| Critical | 0 |
| High | 1 |
| Medium | 3 |
| Low | 6 |
| Info | 1 |

**Key findings:** The second repair holds: the five HIGH findings of iteration 2 do not occur again. **One form of F-1.6 is still there** (F-3.1): a comma in the type arguments of a generic type, or in an `orderby`, hides the condition before it. The text then leaves out a condition that the code has. Also, a comment of four lines in a chain of calls makes the scan take 27 seconds (F-3.2).

**Method.** The review looked at the whole change, not only the repair. Most inputs of iterations 1 and 2 ran again. Then about 200 new C# methods, validators, configurations and save hooks and about 55 SQL conditions ran through the real scanners, models and writer. Each finding below was reproduced. Times were compared with the code of a3074a8 and of eb63a78. Severity as in the earlier iterations: a wrong text is HIGH in ordinary code when it breaks a scenario, and MEDIUM when the form is less usual or the rule is only incomplete.

<a id="status-of-iteration-1"></a>
## Status of the findings of iteration 1

| Finding | Status | Now |
|---|---|---|
| [F-1.1](./retrospective-1.md#f-1-1) to [F-1.5](./retrospective-1.md#f-1-5) | corrected | a right text or a gap |
| [F-1.6](./retrospective-1.md#f-1-6) | **still there in one form** | the inputs of the report give a gap. With a comma between the condition and the statement, the condition is lost: F-3.1 (HIGH). Same reference (R-6, "no wrong text"). The code moved from `scan_domain.py` and `scan_behaviour.py` to `csharp_path.py`, `_expression`. Iteration 2 did not find this form |
| [F-1.7](./retrospective-1.md#f-1-7) to [F-1.10](./retrospective-1.md#f-1-10) | corrected | `FindAll` gives a gap too |
| [F-1.11](./retrospective-1.md#f-1-11) | corrected | a small different form, in the head of a loop, remains: F-3.6 (LOW) |
| [F-1.12](./retrospective-1.md#f-1-12) | corrected | two definitions give a gap |
| [F-1.13](./retrospective-1.md#f-1-13) | corrected | for a backslash, a quote, a tab and a line break. Two spaces are a different cause: F-3.3 |
| [F-1.14](./retrospective-1.md#f-1-14) | corrected, but slower again | the third-power growth is gone (260 lines: 18.6 s then, 3.5 s now). Iteration 2 had 0.94 s: F-3.9 (LOW) |
| [F-1.15](./retrospective-1.md#f-1-15) | corrected | T-21 to T-32 have the inputs |
| [F-1.16](./retrospective-1.md#f-1-16) to [F-1.18](./retrospective-1.md#f-1-18) | corrected | as in iteration 2 |
| [F-1.19](./retrospective-1.md#f-1-19) | corrected in the DSL | the rule has a gap; the record is as before, as DD-25 decided |

<a id="status-of-iteration-2"></a>
## Status of the findings of iteration 2

| Finding | Status | Now |
|---|---|---|
| [F-2.1](./retrospective-2.md#f-2-1) | corrected | a calculation, `Math.Round(…)` and a sum give a gap |
| [F-2.2](./retrospective-2.md#f-2-2) | corrected | a gap that names the earlier `case` |
| [F-2.3](./retrospective-2.md#f-2-3) | corrected | through the scanners: `Rank == null \|\| (Rank >= 1 && Rank <= 9)`, `Disc == null \|\| Disc <= 40`, `Code != null` |
| [F-2.4](./retrospective-2.md#f-2-4) | corrected | the check states its own path |
| [F-2.5](./retrospective-2.md#f-2-5) | corrected | a pair that is not certain gives a gap |
| [F-2.6](./retrospective-2.md#f-2-6) to [F-2.8](./retrospective-2.md#f-2-8) | corrected | a gap |
| [F-2.9](./retrospective-2.md#f-2-9) | corrected | T-26 to T-32 use the real scanners. F-3.10 names the inputs that they do not have |
| [F-2.10](./retrospective-2.md#f-2-10) to [F-2.13](./retrospective-2.md#f-2-13) | corrected | a gap, or the right text |
| [F-2.14](./retrospective-2.md#f-2-14) | corrected | a value with a tab, a line break or a quote gives exit 4 in both layers |
| [F-2.15](./retrospective-2.md#f-2-15) | corrected | both sentences |
| [F-2.16](./retrospective-2.md#f-2-16) | corrected in the DSL | a check that is off gives a gap (T-30 has the input). The STE sentence is as before |
| [F-2.17](./retrospective-2.md#f-2-17) | not changed, as DD-32 decided | `rule-dsl.md` states it as a limit |

## Findings by Severity

### HIGH

<a id="f-3-1"></a>
#### F-3.1 — A comma hides a condition inside an expression (remaining form of F-1.6)

| | |
|---|---|
| **File** | `skills/arch/csharp_path.py:414` (`_expression`) |
| **Scope** | `in` |
| **Description** | The function collects the part of the statement before the write or the call, and looks for `?`, `??`, `&&` or `where` in it. Each comma at the same level clears this part. The comma of `Dictionary<int, string>` or of `orderby d.Date, d.Id` does this too, so a condition before it is not seen. There is no gap. |
| **Evidence** | `if (a) { var d = dryRun ? new Dictionary<int, string>() : await _customers.Load(order.Id); }` gives `when a` and `call CustomerAccess.Load`; no text names `dryRun`. The same line with `List<string>` gives the correct gap. In the domain layer, `var o = reuse ? Lookup<long, Order>(id) : new Order { Status = OrderStatus.Draft };` gives only `set Order.Status = OrderStatus.Draft`. Also `(from d in dtos where d.Active orderby d.Date, d.Id select new Order { Status = OrderStatus.Draft }).ToList()` gives no condition; with one name in the `orderby` it gives the gap. A `route`, a `sequence` and a `derive` have the same defect. |
| **Recommendation** | Do not clear the text at a comma in type arguments or in a query. The simplest safe form: clear it only at a comma that is directly in an open bracket or between two variables of a declaration, and give a gap in all other cases. |
| **Reference** | [R-6, scenarios "no wrong text" and "path to a statement"](../phase-04-specification/specification.md) (a condition inside an expression); [F-1.6](./retrospective-1.md#f-1-6) |

### MEDIUM

<a id="f-3-2"></a>
#### F-3.2 — A comment in a chain of calls makes the scan very slow

| | |
|---|---|
| **File** | `skills/arch/csharp_path.py:29` (`LOCAL_FUNCTION`), `:178` (`_local_function`) |
| **Scope** | `in` |
| **Description** | The pattern for a local function has many optional spaces after each other. A comment becomes spaces before the pattern runs. The time then grows with about the fourth power of the length of the comment. The pattern came with repair 1, and iteration 2 did not find this. |
| **Evidence** | `services`, then comment lines of 93 characters, then `.AddThing(1);`: 1 line 0.2 s, 2 lines 2.1 s, 3 lines 9.1 s, 4 lines 27.4 s. The code of a3074a8 needs 0.01 s or less for each. The profile shows all the time in this one pattern. By this growth, ten lines need many minutes (estimated, not measured). |
| **Recommendation** | Replace each run of spaces by one space before the pattern runs, or read the words one at a time. Add a test with a long comment and a time limit. |
| **Reference** | Quality of the change; Phase 02, performance. The specification has no scenario for time, therefore not HIGH |

<a id="f-3-3"></a>
#### F-3.3 — More than one space in a text becomes one space

| | |
|---|---|
| **File** | `skills/arch/csharp_path.py:54` (`_squash`), `skills/arch/arch-ontology-components-domain/scripts/scan_domain.py:89`, `skills/arch/arch-ontology-components-behaviour/scripts/scan_behaviour.py:59` |
| **Scope** | `in` for the DSL text; the condition in the record and in the STE sentence was changed in this way before |
| **Description** | The scanners make each run of white space one space, also between quotes. The DSL text then compares with, or sets, a different value. The leak check looks for the exact value of a setting, so it does not find the changed value. |
| **Evidence** | `if (code == "A  B") { invoice.StatusCode = "in  progress"; }` (two spaces) gives `when code == "A B"` and `set Invoice.StatusCode = "in progress"`. `[RegularExpression("^A  B$")]` gives a pattern with one space. With the setting `s3cret  value-7f3` and the same text in a condition: exit 0, and the text has `s3cret value-7f3`. With one space or a tab, the exit is 4. |
| **Recommendation** | Keep the text between quotes as it is. A check constraint already does this correctly. |
| **Reference** | [R-6, scenario "no wrong text"](../phase-04-specification/specification.md); `2026-12-13.configuration_values_never_recorded` |

<a id="f-3-4"></a>
#### F-3.4 — A branch of a `route` does not show a second call that the record does not hold

| | |
|---|---|
| **File** | `skills/arch/arch-ontology-components-behaviour/scripts/behaviour_model.py:314` (`nested`), `:317` (`hidden`) |
| **Scope** | `in` |
| **Description** | The reference says that a `route` has a gap when a branch has a call that can use a component and that the record does not hold. The code looks at this only for a branch with no known call. |
| **Evidence** | `if (a) { await _mail.Send(order.Id); } else { await _audit.Log(order.Id); await Notify(order); }`, where the own method `Notify` calls `ShippingAccess.Ship`, gives `other: call AuditAccess.Log`. Nothing shows the shipping. |
| **Recommendation** | Give the gap also when the branch has a known call, or correct the reference. |
| **Reference** | `skills/arch/rule-dsl.md:184`; [R-6, scenario "no wrong text"](../phase-04-specification/specification.md); [DD-33](../decisions.md#dd-33) |

### LOW

<a id="f-3-5"></a>
#### F-3.5 — A validator with the local time has a text, not the gap that the reference promises

| | |
|---|---|
| **File** | `skills/arch/rule_dsl_text.py:879` (`_fixed`) |
| **Scope** | `in` |
| **Description** | The check looks only for `now()`, which comes from `UtcNow`. |
| **Evidence** | `RuleFor(x => x.Due).GreaterThan(DateTime.Now)` gives `require Due > DateTime.Now else stop`. `DateTime.Today`, `DateTimeOffset.Now` and `DateTime.Now.Date` give a text too. `DateTime.UtcNow` gives the gap. |
| **Recommendation** | Give the gap for these names too. |
| **Reference** | `skills/arch/rule-dsl.md:186`; [R-4, scenario "request checks"](../phase-04-specification/specification.md) |

<a id="f-3-6"></a>
#### F-3.6 — A `throw` in the head of a loop is not seen as an exit

| | |
|---|---|
| **File** | `skills/arch/csharp_path.py:289` (`_find_exits`) |
| **Scope** | `in` |
| **Description** | The function looks at the body of a loop, an `if` or a `using`, and not at its head. |
| **Evidence** | `foreach (var l in xs ?? throw new ArgumentException("x")) { order.Total += l; } order.Status = OrderStatus.Approved;` gives only `set Order.Status = OrderStatus.Approved`. A gate after such a loop has the same defect. |
| **Recommendation** | Give a gap when a head has a `throw`. |
| **Reference** | [R-6, scenario "path to a statement"](../phase-04-specification/specification.md) |

<a id="f-3-7"></a>
#### F-3.7 — `ExceptionDispatchInfo` is not seen as a `throw`

| | |
|---|---|
| **File** | `skills/arch/csharp_path.py:617` (`_ends`), `skills/arch/arch-ontology-components-behaviour/scripts/scan_behaviour.py:177` (`_tries`) |
| **Scope** | `in` |
| **Description** | A handler without `throw` means that the exception stops there. These calls throw it again. |
| **Evidence** | `catch (Exception ex) { await _orders.Cancel(order.Id); ExceptionDispatchInfo.Capture(ex).Throw(); }` gives a handler with only `call OrderAccess.Cancel`. `ExceptionDispatchInfo.Throw(ex)` gives the same. |
| **Recommendation** | Give a gap for these two forms. |
| **Reference** | `skills/arch/rule-dsl.md:79`; [R-6, scenario "no wrong text"](../phase-04-specification/specification.md) |

<a id="f-3-8"></a>
#### F-3.8 — A call in a cache function looks as if it always occurs

| | |
|---|---|
| **File** | `skills/arch/csharp_path.py:36` (`NOT_ALWAYS`) |
| **Scope** | `in` |
| **Description** | A lambda in `ContinueWith` gives a gap, because the method does not show when it runs. The list of such names does not have the functions of a cache or of a dictionary, which run the lambda only when the value is not there. |
| **Evidence** | `if (a) { var c = await _cache.GetOrCreateAsync(order.Id, _ => _customers.Get(order.Id)); }` gives `when a` and `call CustomerAccess.Get`. `GetOrAdd` with a new object gives a state change without a condition. |
| **Recommendation** | Add `GetOrCreate`, `GetOrCreateAsync`, `GetOrAdd` and `AddOrUpdate`. |
| **Reference** | `skills/arch/rule-dsl.md:168` |

<a id="f-3-9"></a>
#### F-3.9 — [Delegation] Repair 2 made the scan of a long method slower, and the record says that it did not

| | |
|---|---|
| **File** | `skills/arch/arch-ontology-components-domain/scripts/scan_domain.py:555`; `phase-05-implementation/phase.md:101` |
| **Scope** | `in` |
| **Description** | The new checks read the full method for each write or call. Phase 05 says that the time is "the same as before the checks". That is not so against eb63a78, the code before repair 2. |
| **Evidence** | Domain scanner, 260 lines `if (dto.X != null) { order.X = dto.X; }`: 0.8 s at a3074a8, 0.9 s at eb63a78, 3.5 s now. 260 lines with a component call: 0.1 s, 0.1 s and 3.0 s. 400 lines of the first form: 1.8 s, 2.0 s and 8.0 s. |
| **Recommendation** | Calculate the facts of a method one time. Correct the sentence in Phase 05. |
| **Reference** | Quality of the change; Phase 02, performance; [Deviation 2](../phase-05-implementation/phase.md#deviations) |

<a id="f-3-10"></a>
#### F-3.10 — The tests do not have the inputs of F-3.1 to F-3.8

| | |
|---|---|
| **File** | `tests/arch-ontology/test_rule_dsl.py:964` (T-21), `:1012` (T-23), `:1162` (T-27) |
| **Scope** | `in` |
| **Description** | No test has a generic type with two arguments or a query with `orderby` before a statement, a text with two spaces, a local time in a validator, or a time limit. The random methods of T-23 have statements only, and no condition inside an expression. |
| **Evidence** | All 183 tests of the suite pass while F-3.1 to F-3.8 occur. A search of the test file for `Dictionary<`, `orderby`, `DateTime.Now`, `GetOrCreate` and `ExceptionDispatch` finds nothing. |
| **Recommendation** | Add the input of each repaired finding, through the real scanners. Add conditions inside an expression to the random methods. |
| **Reference** | [Test Plan](../phase-04-specification/phase.md#test-plan), T-21, T-23 and T-27 |

### INFO

<a id="f-3-11"></a>
#### F-3.11 — Quotes inside an interpolated text can hide the rest of a line

| | |
|---|---|
| **File** | `skills/arch/arch-ontology-components/scripts/scan_csharp.py:60` (`mask`) |
| **Scope** | `out` |
| **Description** | The function does not know that `{…}` in an interpolated text can have its own quotes. This change did not touch the file. |
| **Evidence** | In a method with `_log.Info($"{string.Join("}", order.Tags)} \"");`, the gate after it has no record. A missing rule is not a wrong text. The usual form `$"{string.Join(", ", order.Tags)}"` gives the right text. |
| **Recommendation** | Correct it in a later change. |
| **Reference** | Record of the components layer |

## Compliance Assessment

- **Requirements:** R-1 to R-5 and R-7 to R-12 hold, except for the small forms of F-3.5 (R-4). R-6 is broken by F-3.1; F-3.3, F-3.4, F-3.6 and F-3.7 are less usual forms or incomplete rules.
- **Project conventions:** followed. No new dependency. A search of the added lines found no person's name, no e-mail address and no local path of a person. `scripts/check_guardrails.py` passes.
- **Implementation Plan alignment:** aligned. Deviations 1 and 2 are recorded, with a decision. No undocumented deviation was found.
- **ADR compliance:** `dsl_or_dsl_gap`, `five_new_rule_kinds` and `missing_values_in_the_dsl` are honoured in all inputs that ran. `conversion_never_guesses` and `facts_that_keep_a_text_exact` are not complete: F-3.1 and F-3.3.
- **Durable store:** format changes are additive. `configuration_values_never_recorded` holds, except for a value with two spaces next to each other (F-3.3).
- **Views and pages:** the input with HTML, a script element and three backticks ran again: the views escape it, and the pages use a longer fence.
- **Older files:** T-18 passes; a model without the two keys is valid and is rendered.
- **Samples:** T-19 passes: the samples are equal to a new run. Their texts were not compared with their source again.
- **SQL:** about 55 conditions gave a right text or a gap; no wrong text and no crash.
- **Speed:** F-3.2 and F-3.9. 150 `case` sections, a chain of 150 calls, 60 `if` in each other and a condition of 300 parts each need less than 0.6 s.
- **Test adequacy:** all 32 planned tests are present, with a class, a red run and a killed mutant in the register. The suite `tests/arch-ontology` passes (183 tests). Four mutants were made in a copy (`FindAll`, the earlier `case`, the time in a validator, a lambda in a variable), and each was killed. F-3.10 names what the tests do not cover.
- **Delegation:** DD-27 to DD-32 agree with the code for all inputs that ran. DD-17 and DD-18 ask that each step to a statement has a known form; F-3.1 is a form that the code does not see. DD-33 is not complete for a `route` (F-3.4). FR-23, FR-24, FR-26 and FR-27 hold; FR-25 holds except for F-3.3. In the gate check of repair 2, rows 3, 5 and 9 agree with the evidence that ran again; the sentence about time in Phase 05 does not (F-3.9). DD-17 to DD-19 and DD-33 are marked "not material", but they decide which conditions a text states and which rules have no text: the Architect should look at them.

**Not checked:** the official CEL parser was not available. The look of the views in a browser, the red runs in the history, the test register script and the about 570 inputs of the own searches of repair 2 were not checked again. No database was available: SQL Server can compare texts without a difference between capital and small letters, and `rule-dsl.md` does not say this. Test suites outside `tests/arch-ontology` did not run.

## Change Delta (if git available)

Repair 2, against eb63a78 (the state of iteration 2):

| File | +/- | Type of change | Issue introduced? |
|---|---|---|---|
| `skills/arch/csharp_path.py` | +103/-9 | more forms that give a gap | F-3.8 (F-3.1, F-3.2, F-3.3, F-3.6 and F-3.7 were there at iteration 2) |
| `skills/arch/rule_dsl_text.py` | +139/-38 | certain values, time in a validator | F-3.5 |
| `skills/arch/arch-ontology-components-domain/scripts/scan_domain.py` | +289/-33 | certain objects, configuration in an `if` | F-3.9 |
| `skills/arch/arch-ontology-components-domain/scripts/domain_model.py` | +71/-38 | path of a check, reactions | none |
| `skills/arch/arch-ontology-components-behaviour/scripts/scan_behaviour.py` | +125/-15 | certain components and values | none |
| `skills/arch/arch-ontology-components-behaviour/scripts/behaviour_model.py` | +40/-10 | optional types, hidden calls | F-3.4 |
| `skills/arch/arch-ontology-components-domain/scripts/inspect_domain.py`, `skills/arch/arch-ontology-components-behaviour/scripts/inspect_behaviour.py` | +4/-4 | escaped values | none |
| `skills/arch/rule-dsl.md` | +30/-10 | gaps of each kind, limits | none |
| `tests/arch-ontology/test_rule_dsl.py` | +500/-8 | T-26 to T-32 | F-3.10 |

## Recommendations

- **Must Fix (blocking):** F-3.1
- **Should Fix (non-blocking):** F-3.2, F-3.3, F-3.4
- **Consider (optional):** F-3.5 to F-3.11

F-3.1 and F-3.2 each have a small correction in one function.

## Approval Status

| | |
|---|---|
| Status | CHANGES REQUESTED |
| Rationale | The promise of the feature is that a DSL text is never wrong. One form of F-1.6 still gives a wrong text in ordinary code. |
| Next steps | Correct F-3.1 with a test for each input. Correct F-3.2 in the same change. The Architect decides on the draft pull request. |
