---
type: Retrospective
phase: "07 — Retrospective"
status: COMPLETE
assessment: CHANGES REQUESTED
description: Iteration 4 — F-3.1 is corrected; one part of F-1.10 is still there and gives a wrong text in a save hook (high); 2 medium and 1 low new findings
---

# Rule DSL column — Retrospective, iteration 4

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Date:** 2026-12-25
**Reviewer:** Software Architect (review of the draft pull request pending), with AI co-review
**Branch/Commit:** `speccen/factory/2026-12-24.rule_dsl_column`, a9b539a (base a3074a8)

## Summary

| Field | Value |
|---|---|
| Overall Assessment | CHANGES REQUESTED |
| Critical | 0 |
| High | 1 |
| Medium | 2 |
| Low | 1 |

**Key findings:** The third repair holds: F-3.1 to F-3.10 do not occur again with their inputs. **One part of F-1.10 is still there** (F-4.1): when a save hook puts the filtered rows in a variable first, the text says that each save sets the property. The reference names this as a limit, but the specification asks for a gap. Also, a chain of properties on separate lines can stop the scan (F-4.2), and a `throw` in an earlier lambda is not seen (F-4.3).

**Method.** The review looked at the whole change.

- The inputs of iterations 1 to 3 ran again, and 732 rules were compared with their earlier text. Each difference is a correction, or a gap where a text was possible.
- About 170 new C# methods, 19 validators, 16 request attributes, 21 configurations and save hooks and 90 SQL conditions ran through the real scanners, models and writer.
- A new generator made random methods with forms that T-23 does not have: `?? throw`, `finally`, local functions, lambdas with exits, texts with brackets and comments. 2,412 texts were compared with a run of the method. None was wrong, when an exception from an earlier lambda is left out. That exception is F-4.3.
- 3,214 methods with random damage ran in both scanners. None gave a crash that the code of a3074a8 does not give.

Severity as in the earlier iterations: a lost condition is HIGH in ordinary code when it breaks a scenario and no other rule shows it, and MEDIUM when the form is less usual.

<a id="status-of-iteration-1"></a>
## Status of the findings of iteration 1

| Finding | Status | Now |
|---|---|---|
| [F-1.1](./retrospective-1.md#f-1-1) to [F-1.9](./retrospective-1.md#f-1-9) | corrected | a right text or a gap; for F-1.6 also with a comma before the statement |
| [F-1.10](./retrospective-1.md#f-1-10) | **still there in one part** | the inputs in its evidence are corrected. Its description also names "a list that was filtered before": that form has no gap → F-4.1 (HIGH in a save hook). Same reference (R-6, "no wrong text"). The code moved from `scan_domain.py`, `_path`, to `csharp_path.py`, `_loop`. Iterations 2 and 3 did not report this |
| [F-1.11](./retrospective-1.md#f-1-11) to [F-1.18](./retrospective-1.md#f-1-18) | corrected | as in iteration 3 |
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
| [F-3.1](./retrospective-3.md#f-3-1) | corrected | a gap for type arguments, `orderby`, a tuple type and a declaration of two variables; T-34 has random expressions |
| [F-3.2](./retrospective-3.md#f-3-2) | corrected | four comment lines: less than 0.1 s. A different pattern has the same kind of defect: F-4.2 |
| [F-3.3](./retrospective-3.md#f-3-3) | corrected | the text keeps two spaces. The leak check found each of 14 kinds of value (162 inputs), or the rule had a gap without the value |
| [F-3.4](./retrospective-3.md#f-3-4) to [F-3.8](./retrospective-3.md#f-3-8) | corrected | a gap |
| [F-3.9](./retrospective-3.md#f-3-9) | corrected for the larger part | 260 lines: 1.6 s (3.5 s at iteration 3, 0.9 s at a3074a8). The record in Phase 05 is corrected |
| [F-3.10](./retrospective-3.md#f-3-10) | corrected | T-33 to T-37 have the inputs. F-4.4 names what they do not have |
| [F-3.11](./retrospective-3.md#f-3-11) | not changed | out of scope |

## Findings by Severity

### HIGH

<a id="f-4-1"></a>
#### F-4.1 — A save hook with a filtered list in a variable is written as a rule for each save (remaining part of F-1.10)

| | |
|---|---|
| **File** | `skills/arch/csharp_path.py:477` (`_loop`), `skills/arch/rule_dsl_text.py:1091` (`_side_effect`) |
| **Scope** | `in` for the DSL text. The STE sentence "Each save sets …" was there before |
| **Description** | `_loop` looks for a filter only in the head of the loop. When the filter is in the statement before the loop, there is no gap. In a save hook, the first line of the text says which change of the entity starts the rule. That line is then not true. |
| **Evidence** | `var deleted = ChangeTracker.Entries<Order>().Where(e => e.State == EntityState.Deleted).ToList(); foreach (var entry in deleted) { entry.State = EntityState.Modified; entry.Entity.IsDeleted = true; }` gives `on Order.save` and `set Order.IsDeleted = true`. The code does this only for a delete. No other text names the condition. The same occurs without `ToList()`, with `.Select(e => e.Entity)`, and for `EntityState.Added` with `ModifiedAt`. With the filter in the head of the `foreach`, the rule has the correct gap. With an `if` in the loop, it has the correct text. A state change has the same form: `var late = await _db.Orders.Where(o => o.Paid < o.Total).ToListAsync(); foreach (var order in late) { order.Status = OrderStatus.Cancelled; }` gives only the `set`. There the first line is true, and the text is only incomplete. |
| **Documented limit** | `rule-dsl.md:200` says that a text does not show "how the list of the loop was made". With this sentence the text of the state change can be accepted. It does not make `on Order.save` true, and nothing in the text shows the reader that there is a list. The specification asks for the condition or a gap for "a list with its own condition around or before a statement". No decision in `decisions.md` accepts the difference: the sentence came with repair 1 (11c9f70). |
| **Recommendation** | In a save hook, give a gap when the list of the loop is a variable whose value has a filter, or is not exactly `Entries<…>()`. For the other kinds, decide: a gap too, or a correction of the scenario. |
| **Reference** | [R-6, scenarios "no wrong text" and "path to a statement"](../phase-04-specification/specification.md); [F-1.10](./retrospective-1.md#f-1-10) |

### MEDIUM

<a id="f-4-2"></a>
#### F-4.2 — A chain of properties on separate lines makes the scan very slow

| | |
|---|---|
| **File** | `skills/arch/arch-ontology-components-domain/scripts/scan_domain.py:569` (`_conditions`) |
| **Scope** | `in` |
| **Description** | The pattern for a name with a property permits white space at two places before each point. For each part of a chain, all divisions of that white space are tried, and the numbers multiply. A comment becomes white space. The pattern runs only when the method compares a state property and the same statement also names that property. Both layers use this function. The pattern came with repair 2 (974d711), and iteration 3 did not find it. |
| **Evidence** | A method with `if (order.Status == OrderStatus.Draft) …` and the statement `var q = new Row { A = order.Customer.Address.City.Country, S = order.Status };`, with each part of the chain on its own line. Without comments: 4 parts 0.3 s, 5 parts 4.6 s, 6 parts more than 25 s. With one comment line before each part: 3 parts 1.9 s, 4 parts more than 25 s. With two comments of ten lines and 4 parts: 6.4 s. The code of a3074a8 needs 0.02 s for each. |
| **Recommendation** | Make white space short before the pattern runs, or permit it at one place only. Add this method to T-37. |
| **Reference** | [R-6, scenario "a long comment"](../phase-04-specification/specification.md); [DD-39](../decisions.md#dd-39). The scenario is broken, but a chain in this form is not ordinary code, therefore not HIGH |

<a id="f-4-3"></a>
#### F-4.3 — A `throw` in an earlier lambda is not seen as an exit

| | |
|---|---|
| **File** | `skills/arch/csharp_path.py:278` (`_outer`), `:330` (`_find_exits`) |
| **Scope** | `in` |
| **Description** | The search for exits leaves out the body of each lambda. That is right for a `return`. A `throw` in a lambda that the method runs at once also leaves the method. The code already has a list of the methods that run a lambda (DD-35), but it does not use the list here. |
| **Evidence** | `order.Lines.ForEach(l => { if (l.Quantity <= 0) throw new InvalidOperationException("x"); }); order.Status = OrderStatus.Approved;` gives only the `set`. The same check in a `foreach` gives the gap "can leave before this statement". `await _strategy.ExecuteAsync(async () => { if (a) throw …; … });` before the write does the same. In the behaviour layer, a lambda that only throws has a `reject` rule with a gap. When it first writes to the log, no rule and no text names the condition. |
| **Recommendation** | Give a gap when a `throw` is in a lambda before the statement, except in a lambda that is only kept in a variable. |
| **Reference** | [R-6, scenario "path to a statement"](../phase-04-specification/specification.md) (an early exit); `skills/arch/rule-dsl.md:165` ("an exit in an inner block"). The sentence about "an exception that another call throws" can be read to include this form, and the form is less usual, therefore not HIGH |

### LOW

<a id="f-4-4"></a>
#### F-4.4 — The tests do not have the inputs of F-4.1 to F-4.3

| | |
|---|---|
| **File** | `tests/arch-ontology/test_rule_dsl.py:966` (T-21), `:1014` (T-23), `:1715` (T-37) |
| **Scope** | `in` |
| **Description** | T-21 has a filter in the head of a loop only. The random methods of T-23 have no lambda. The method of T-37 compares no state property, so the slow pattern does not run. Phase 04 says that each input of the three reports gives a right text or a gap. For F-1.10 this is true for the evidence, and not for the form that only its description names. |
| **Evidence** | All 188 tests of the suite pass while F-4.1 to F-4.3 occur. |
| **Recommendation** | Add the input of each repaired finding, through the real scanners. Add lambdas with exits to T-23. |
| **Reference** | [Test Plan](../phase-04-specification/phase.md#test-plan), T-21, T-23 and T-37 |

## Compliance Assessment

- **Requirements:** R-1 to R-5 and R-7 to R-12 hold for all inputs that ran. R-6 is broken by F-4.1; F-4.2 and F-4.3 are less usual forms.
- **Project conventions:** followed. No new dependency and no placeholder code. A search of the added lines found no person's name, no e-mail address and no local path. `scripts/check_guardrails.py` passes.
- **Implementation Plan alignment:** aligned. Deviations 1 to 3 are recorded, each with a decision. No undocumented deviation was found. Repair 3 is above the two repairs of the configuration; the plan says that the Architect let it go on.
- **ADR compliance:** `conversion_never_guesses`, `dsl_or_dsl_gap`, `five_new_rule_kinds`, `grammar_details_of_the_rule_dsl`, `missing_values_in_the_dsl`, `own_cel_checker`, `rule_dsl_modules` and `statements_for_state_kinds` are honoured. `facts_that_keep_a_text_exact` is not complete: F-4.1 and F-4.3.
- **Durable store:** format changes are additive, and an id ignores white space. `configuration_values_never_recorded` holds: values with quotes, `&`, `<`, backslashes, tabs, line breaks, two spaces, digits with `_` and other letters give exit 4, or a gap that does not have the value.
- **Views and pages:** a condition with HTML, a script element, an image element, three backticks and a line break was rendered in both layers. The views escape it, and the pages use a longer fence.
- **Older files:** T-18 passes.
- **Documents:** the list of methods that run a lambda, and the list of functions and actions, are the same in the reference and in the code. The limit on lists does not agree with the specification (F-4.1).
- **SQL:** 90 conditions gave a right text or a gap; no wrong text and no crash.
- **Speed:** F-4.2. 22 other long or unusual methods (up to 3,000 lines of text, 250 branches, 150 `try` blocks) need at most 1.5 s, and about two times the time of a3074a8 or less, except 150 pairs of calls with a local variable (0.9 s against 0.2 s).
- **Test adequacy:** all 37 planned tests are present, with a class, a red run and a killed mutant in the register. The suite `tests/arch-ontology` passes (188 tests). Five mutants were made in a copy (type arguments, an exit in a head, the white space of the leak check, a hidden call in a branch, the filter of a loop), and each was killed. The expected texts of T-33 to T-37 come from the scenarios. F-4.4 names what the tests do not cover.
- **Delegation:** DD-34 to DD-40 agree with the code for all inputs that ran. DD-39 is not complete (F-4.2). FR-28 to FR-33 hold. In the gate check of repair 3, rows 3, 5, 9 and 12 agree with the evidence that ran again; for row 3, see F-4.4. The limit on lists in `rule-dsl.md` has no decision (F-4.1). DD-17 to DD-19, DD-33 and DD-35 are marked "not material", but they decide which conditions a text states: the Architect should look at them.

**Not checked:** the official CEL parser and a .NET compiler were not available. The look of the views in a browser, the red runs in the history, the test register script and the test suites outside `tests/arch-ontology` were not checked again.

## Change Delta (if git available)

Repair 3, against 15222f0 (the state of iteration 3):

| File | +/- | Type of change | Issue introduced? |
|---|---|---|---|
| `skills/arch/csharp_path.py` | +67/-21 | commas, lambdas, heads, white space | none (F-4.1 and F-4.3 were there at iteration 3) |
| `skills/arch/arch-ontology-components-domain/scripts/scan_domain.py` | +26/-14 | faster search, white space, arguments | none (F-4.2 was there at iteration 3) |
| `skills/arch/arch-ontology-components-behaviour/scripts/scan_behaviour.py`, `behaviour_model.py` | +11/-10 | own methods with a lambda, hidden calls | none |
| `skills/arch/arch-ontology-components/scripts/scan_csharp.py` | +9/-3 | white space of a text in an attribute | none |
| `skills/arch/arch-ontology-components-domain/scripts/inspect_domain.py`, `skills/arch/arch-ontology-components-behaviour/scripts/inspect_behaviour.py` | +6/-0 | the leak check ignores white space | none |
| `skills/arch/rule_dsl_text.py`, `rule_model.py` | +4/-2 | times in a validator, white space of an id | none |
| `skills/arch/rule-dsl.md` | +10/-3 | known methods, limits | none |
| `tests/arch-ontology/test_rule_dsl.py` | +163/-1 | T-33 to T-37 | F-4.4 |

## Recommendations

- **Must Fix (blocking):** F-4.1, for save hooks
- **Should Fix (non-blocking):** F-4.2, F-4.3
- **Consider (optional):** F-4.4

## Approval Status

| | |
|---|---|
| Status | CHANGES REQUESTED |
| Rationale | The promise of the feature is that a DSL text is never wrong. A usual form of a soft delete still gives a text that is not true. |
| Next steps | Correct F-4.1 with a test for each input, and decide about a filtered list outside a save hook. The Architect decides on the draft pull request. |
