---
type: Retrospective
phase: "07 — Retrospective"
status: COMPLETE
assessment: CHANGES REQUESTED
description: Iteration 6 — all in-scope findings of iterations 1 to 5 are corrected; a method with `=>` and a lambda with statements stops the scan (high, there since repair 4); 1 low and 1 info in scope, 1 medium and 1 low out of scope
---

# Rule DSL column — Retrospective, iteration 6

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Date:** 2026-12-25
**Reviewer:** Software Architect (review of the draft pull request pending), with AI co-review
**Branch/Commit:** `speccen/factory/2026-12-24.rule_dsl_column`, 444d340 (base a3074a8)

## Summary

| Field | Value |
|---|---|
| Overall Assessment | CHANGES REQUESTED |
| Critical | 0 |
| High | 1 |
| Medium | 1 (out of scope) |
| Low | 2 (1 out of scope) |
| Info | 1 |

**Key findings:** The fifth repair holds: F-5.1 to F-5.5 are corrected, and no in-scope finding of the first four iterations came back. No wrong text was found in ordinary code. **But ordinary code can stop the scan again, for another cause** (F-6.1): a method with `=>` whose lambda starts with a component call or a write, such as `=> _strategy.ExecuteAsync(async () => { await _mail.Send(1); … })`, ends the scan with a Python error, and no file is written. The code of a3074a8 reads the same input. The defect came with repair 4. Iteration 5 and the gate of repair 5 did not find it.

**Method.** The review looked at the whole change.

- The evidence inputs of the earlier findings ran again through the real scanners, models and writer. The status tables name the findings for which only the tests ran again, or no work was decided.
- About 270 new C# methods, 73 ways to get the items of a list in both layers, about 45 request attributes, 58 validators, about 55 save hooks, 30 parts of an EF Core configuration and 75 SQL conditions ran through the same code.
- 30,000 random conditions, in C# and in SQL, were compared by value with their text: 28,803 texts are equal, 1,197 have a gap, and none is wrong.
- Methods with random statements and real statements in random blocks and lambdas ran in the scanners. At 444d340, 1,665 methods in groups of three gave 69 errors in the domain scan. All have the one cause of F-6.1. With a correction in a copy, about 6,900 methods gave no error.
- Each new finding ran again at a3074a8, and F-6.1 also at the state of each repair.

Severity as in the earlier iterations: a broken scenario is HIGH in ordinary code, and MEDIUM when the form is less usual. A form that is rare is LOW.

<a id="status-of-iteration-1"></a>
## Status of the findings of iteration 1

| Finding | Status | Now |
|---|---|---|
| [F-1.1](./retrospective-1.md#f-1-1) to [F-1.12](./retrospective-1.md#f-1-12) | corrected | a right text or a gap |
| [F-1.13](./retrospective-1.md#f-1-13) | corrected | exit 4 in both layers, for a value with a backslash, a tab, a line break or a quote |
| [F-1.14](./retrospective-1.md#f-1-14) | corrected | 260 lines: 1.6 s in the domain scan, 0.8 s at a3074a8 |
| [F-1.15](./retrospective-1.md#f-1-15) | corrected | its tests pass |
| [F-1.16](./retrospective-1.md#f-1-16) to [F-1.18](./retrospective-1.md#f-1-18) | corrected | a gap, or a problem from the checker |
| [F-1.19](./retrospective-1.md#f-1-19) | corrected in the DSL | the rule has a gap; the record is as before, as DD-25 decided |

<a id="status-of-iteration-2"></a>
## Status of the findings of iteration 2

| Finding | Status | Now |
|---|---|---|
| [F-2.1](./retrospective-2.md#f-2-1) to [F-2.8](./retrospective-2.md#f-2-8), [F-2.10](./retrospective-2.md#f-2-10) to [F-2.14](./retrospective-2.md#f-2-14) | corrected | a right text, a gap, or exit 4 |
| [F-2.9](./retrospective-2.md#f-2-9) | corrected | its tests pass |
| [F-2.15](./retrospective-2.md#f-2-15) | corrected | `rule-dsl.md` says when a check of the database is unknown, and names the computed column |
| [F-2.16](./retrospective-2.md#f-2-16) | corrected in the DSL | a check that is off gives a gap (in the tests); the STE sentence is as before |
| [F-2.17](./retrospective-2.md#f-2-17) | not changed, as DD-32 decided | `rule-dsl.md` states it as a limit |

<a id="status-of-iteration-3"></a>
## Status of the findings of iteration 3

| Finding | Status | Now |
|---|---|---|
| [F-3.1](./retrospective-3.md#f-3-1), [F-3.3](./retrospective-3.md#f-3-3) to [F-3.8](./retrospective-3.md#f-3-8) | corrected | a right text or a gap |
| [F-3.2](./retrospective-3.md#f-3-2) | corrected | 40 comment lines in a chain: 0.1 s, as at a3074a8 |
| [F-3.9](./retrospective-3.md#f-3-9) | corrected for the larger part | 260 lines with a write: 1.6 s in the domain scan (0.8 s at a3074a8); 260 lines with a call: 0.8 s (0.1 s) |
| [F-3.10](./retrospective-3.md#f-3-10) | corrected | T-33 to T-37 have the inputs |
| [F-3.11](./retrospective-3.md#f-3-11) | not changed | out of scope. F-6.2 is a worse result of the same older cause |

<a id="status-of-iteration-4"></a>
## Status of the findings of iteration 4

| Finding | Status | Now |
|---|---|---|
| [F-4.1](./retrospective-4.md#f-4-1) | corrected | 73 ways to get the items of a list ran again: a right text, a gap, or a limit that `rule-dsl.md` states |
| [F-4.2](./retrospective-4.md#f-4-2) | corrected | a chain of 6 parts with comments: 0.01 s |
| [F-4.3](./retrospective-4.md#f-4-3) | corrected | a gap |
| [F-4.4](./retrospective-4.md#f-4-4) | corrected | T-38 to T-41 have the inputs |

<a id="status-of-iteration-5"></a>
## Status of the findings of iteration 5

| Finding | Status | Now |
|---|---|---|
| [F-5.1](./retrospective-5.md#f-5-1) | corrected | the scan goes on, with a gap or a right text, in both layers. F-6.1 has the same consequence, but another cause, file and function |
| [F-5.2](./retrospective-5.md#f-5-2) | corrected | a gap for each form of the evidence; the usual forms keep their text |
| [F-5.3](./retrospective-5.md#f-5-3) | corrected | a gap |
| [F-5.4](./retrospective-5.md#f-5-4) | corrected | a gap; rule 7 of `rule-dsl.md` names the constant of a validator |
| [F-5.5](./retrospective-5.md#f-5-5) | corrected | T-42 to T-45 have the inputs. F-6.4 names what they do not have |
| [F-5.6](./retrospective-5.md#f-5-6) | not changed | for information; no work was decided |

## Findings by Severity

### HIGH

<a id="f-6-1"></a>
#### F-6.1 — A method with `=>` and a lambda with statements stops the scan, and no file is written

| | |
|---|---|
| **File** | `skills/arch/csharp_path.py:504` (`_expression`) |
| **Scope** | `in` |
| **Description** | The scanner ends the text of a method with `=>` at its first `;`. When the method has a lambda with statements, this `;` is in the lambda, so the brackets around it have no end in the text that the path reader gets. `_expression` then asks for the end of the bracket with `self.match[opened[i - 1]]`. There is none, and Python stops with `KeyError`. `path` catches `Unreadable` and `IndexError` only. This occurs when the first statement of the lambda, up to its first `;`, has a component call or a write to an entity. The line came with repair 4: da3a23d is the first commit that fails, and a9b539a reads the input. |
| **Evidence** | In the test codebase, `public Task CA(Order order) => _strategy.ExecuteAsync(async () => { await _mail.Send(1); await _payments.Charge(1, 2); });` in a manager stops `inspect_behaviour.py`. `public Task CB(Order order) => _db.Run(async () => { order.Status = OrderStatus.Approved; await _db.SaveChangesAsync(); });` stops `inspect_domain.py`. Both end with `KeyError` and a traceback. The scanners of a3074a8 read both. The same occurs with an `if`, a `foreach`, `var x = new Order { Status = … }` or `var c = await _customers.Get(1)` as the first statement, and in `public override int SaveChanges() => Save(() => { … });`. It does not occur when the method has a body with `{ }`, or when the first statement has no such call or write, such as `_log.Go();`. |
| **Consequence** | One such method in a codebase stops the complete layer, not only one rule. An execution strategy of EF Core, a retry policy or a transaction helper with `=>` is ordinary code. |
| **Recommendation** | Use the end of the text when the bracket has no end: `self.match.get(opened[i - 1], self.span[1])`. In a copy, this one change removed all errors, and the rule has the correct gap "The scanner cannot read all the statements of the method." The tests that ran on the copy pass: T-23, the layer tests, and the two other tests of the path. As a second protection, let `path` give a gap for any bracket without an end, so that a defect in one method cannot stop the scan. Add the inputs through both scanners. |
| **Reference** | [R-6, "Every rule has a text or a reason", and its scenario "path to a statement"](../phase-04-specification/specification.md) |

### MEDIUM

<a id="f-6-2"></a>
#### F-6.2 — A quote in an interpolated text, in the last method with `=>`, makes the scan endless

| | |
|---|---|
| **File** | `skills/arch/arch-ontology-components/scripts/scan_csharp.py:294` (`_members`) |
| **Scope** | `out` — the same at a3074a8 (line 288) |
| **Description** | The scanner does not know that `{…}` in an interpolated text can have its own quotes (F-3.11). It can then hide the `;` at the end of a method with `=>`. When no other `;` follows in the file, the search gives "not found", the position goes back, and the loop reads the same method again without end. |
| **Evidence** | A file with one class and one method, `public string F(Order o) => $"{o.Name.Replace("\"", "")}";`, does not end within 4 s, now and at a3074a8. The same occurs for `$"{o.Name.Trim('"')}"` and `$"{(o.A ? "\"" : "")}"`. With another method or property after it, or with a body with `{ }`, the scan ends. |
| **Recommendation** | Not in this change. A separate issue: when there is no `;`, use the end of the type as the end of the method. |
| **Reference** | The scanner of the components layer, not a requirement of this specification. The three layers that read C# use it. The form is valid C#, but less usual |

### LOW

<a id="f-6-3"></a>
#### F-6.3 — The later statements of a lambda in a method with `=>` have no rules

| | |
|---|---|
| **File** | `skills/arch/arch-ontology-components/scripts/scan_csharp.py` (`_members`) |
| **Scope** | `out` — the same at a3074a8 |
| **Description** | This is the older fact behind F-6.1: the text of such a method ends at its first `;`, and the scanner does not see the statements after it. |
| **Evidence** | `=> _db.Run(() => { _log.Go(); order.Status = OrderStatus.Approved; });` gives no `transition`. With a body with `{ }`, the same code gives one. |
| **Recommendation** | Not in this change. A separate issue: end the method at the first `;` that is outside all brackets. This also removes the cause of F-6.1, but it gives new rules, so it needs its own review. |
| **Reference** | A missing rule is not a wrong text, so no requirement of this specification is broken |

<a id="f-6-4"></a>
#### F-6.4 — The tests have no method with `=>` that has a lambda with statements

| | |
|---|---|
| **File** | `tests/arch-ontology/test_rule_dsl.py:1857` (T-42), `:1029` (T-23) |
| **Scope** | `in` |
| **Description** | T-42 puts many expressions at each place of a method, and T-23 makes random methods. All these methods have a body with `{ }`. |
| **Evidence** | All 196 tests of the suite pass while F-6.1 occurs. |
| **Recommendation** | Add the inputs of F-6.1. In T-42, write each method also as `=> Run(() => { … });` and assert that the scan ends and that each rule has a text or a gap. |
| **Reference** | [Test Plan](../phase-04-specification/phase.md#test-plan), T-23 and T-42 |

### INFO

<a id="f-6-5"></a>
#### F-6.5 — The event of a save hook is wider or narrower than the code in two unusual cases

| | |
|---|---|
| **File** | `skills/arch/rule_dsl_text.py:1063` (`_side_effect`) |
| **Scope** | `in` for the DSL text. The STE sentences "Each save sets …" and "A delete of … does not remove the row" were there before |
| **Description** | The first line of a text names the event only as `save` or `delete`. |
| **Evidence** | A class that overrides only `SaveChanges()` gives `on Order.save`, although `SaveChangesAsync()` does not run that code. The id of the rule names the method. `if (e.State == EntityState.Deleted \|\| _force) { e.State = EntityState.Modified; e.Entity.IsDeleted = true; }` gives `on Order.delete`, `when e.State == EntityState.Deleted \|\| _force`; with `_force`, a normal update also sets the flag, and the text does not say it. |
| **Recommendation** | No code change is necessary. One sentence in `rule-dsl.md` → "What a text does not say" is enough: the text of a save hook does not show which of the two save methods runs it. |
| **Reference** | [R-6, scenario "no wrong text"](../phase-04-specification/specification.md) |

## Compliance Assessment

- **Requirements:** R-1 to R-5 and R-7 to R-12 hold for all inputs that ran. R-6 is broken by F-6.1 in ordinary code.
- **Project conventions:** followed. No new dependency and no placeholder code. A search of the added lines found no person's name, no e-mail address and no local path. `scripts/check_guardrails.py` passes.
- **Implementation Plan alignment:** aligned. Deviations 1 to 4 are recorded, each with a decision. No deviation was found that is not recorded.
- **ADR compliance:** `dsl_or_dsl_gap` is not honoured for the input of F-6.1, because there is no model at all. No text was found that breaks `conversion_never_guesses` or `facts_that_keep_a_text_exact`, except the unusual second case of F-6.5. No conflict was found with the other six ADRs.
- **Durable store:** format changes are additive. `configuration_values_never_recorded` holds: five kinds of value, also with a backslash, a tab, a line break or a quote, gave exit 4 in both layers.
- **Views and pages:** a text and a gap with HTML, a script element, an image element and three and four backticks were rendered in both layers. The views escape them, and the pages use a longer fence.
- **Older files:** a model without `dsl` and `dsl_gap` gives a view and pages in both layers. T-18 passes.
- **Documents:** the limits in `rule-dsl.md` agree with the code for all inputs that ran. F-6.5 names one limit that is not there.
- **SQL:** 75 conditions gave a right text or a gap, except the odd forms of F-5.6. No crash.
- **Speed:** no new very slow input in ordinary code. A save hook with 20 soft deletes needs 0.2 s (0.05 s at a3074a8), and one with 80 needs 4.2 s (0.4 s). The gate of repair 5 already names the time for a hook with 40 loops. A hook of this length is not usual.
- **Test adequacy:** all 45 planned tests are present, with a class, a red run and a killed mutant in the register. The suite `tests/arch-ontology` passes (196 tests). F-6.4 names what the tests do not cover.
- **Delegation:** DD-45 to DD-48 agree with the code for all inputs that ran. FR-36 and FR-37 hold: no key of a record changed, and only the standard library is used. In the gate check of repair 5, rows 3, 5, 9 and 11 agree with the evidence that ran again. No gate row is false: M-7 names an index, a range and a pointer only. But no gate since repair 4 could show F-6.1, because no input had this form. DD-17 to DD-19, DD-33, DD-35, DD-41 to DD-43 and DD-46 to DD-48 are marked "not material", but they decide which conditions a text states: the Architect should look at them.

**Not checked:** the official CEL parser and a .NET compiler were not available. The look of the views in a browser, the red runs in the history, the mutants, the test register script and the test suites outside `tests/arch-ontology` were not checked again.

## Change Delta (if git available)

Repair 5, against 22bd0e3 (the state of iteration 5):

| File | +/- | Type of change | Issue introduced? |
|---|---|---|---|
| `skills/arch/arch-ontology-components-domain/scripts/scan_domain.py` | +43/-8 | names in patterns, the row that a save hook keeps | none |
| `skills/arch/arch-ontology-components-domain/scripts/domain_model.py` | +2/-2 | `keepRow` only for a kept row | none |
| `skills/arch/arch-ontology-components-behaviour/scripts/behaviour_model.py` | +7/-1 | the properties of a base class of a request | none |
| `skills/arch/csharp_path.py` | +7/-5 | three more ways to take a part of a list | none (F-6.1 came with repair 4) |
| `skills/arch/rule_dsl_text.py` | +7/-2 | a gap for a name of a validator that is also a property | none |
| `skills/arch/rule-dsl.md` | +4/-3 | rule 7, two limits | none |
| `tests/arch-ontology/test_rule_dsl.py` | +94/-1 | T-42 to T-45, more inputs in T-38 | F-6.4 |

## Recommendations

- **Must Fix (blocking):** F-6.1
- **Should Fix (non-blocking):** F-6.4, together with F-6.1
- **Consider (optional):** F-6.5. F-6.2 and F-6.3 are older than this change: a separate issue for each

## Approval Status

| | |
|---|---|
| Status | CHANGES REQUESTED |
| Rationale | The texts are right or have a gap in all ordinary code that ran. But one ordinary form of a method stops the scan, and the code before this change reads it. |
| Next steps | Correct F-6.1 with a test for each input. The correction is one line. The Architect decides on the draft pull request. |
