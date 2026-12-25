---
type: Retrospective
phase: "07 — Retrospective"
status: COMPLETE
assessment: APPROVED
description: Iteration 5 — approved; 2 medium, 3 low, on the small repair after iteration 4
---

<a id="phase-top"></a>
# Operation sequence diagrams — Retrospective, iteration 5

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Date:** 2026-12-25

## Assessment

**APPROVED**: 0 CRITICAL, 0 HIGH, 2 MEDIUM, 3 LOW, 0 INFO.

I reviewed `git diff d4aa670..HEAD -- skills tests` (HEAD 1362357). I ran 74 small C# operations through the `Shop` helper, and the same operations on an export of d4aa670.
- **Ordinary operations:** all ten have the right steps in the right order.
- **Tests:** four tests picked by name pass, among them `test_ordinary_forms_of_code`.
- **Compared with d4aa670:** the change adds false steps in two rare forms only (F-5.3 and the attribute in F-5.4). I found no step that it lost.
- **Recommendation:** stop. Both MEDIUM findings are narrow remainders of F-4.1. Two small edits or two lines in "What it cannot see" close them, without another review round.

## Earlier findings

| Finding | State | Evidence from my run |
|---|---|---|
| F-4.1 MEDIUM, a method as a value | Repaired for the four reported forms | Variable, table entry and `work: _mail.Send` give `Send`; `work: Handle` gives `Handle Send Run`. On d4aa670 these steps were absent. Other value forms are still open: F-5.1, F-5.2, F-5.5 |
| F-4.1, a local variable with a component | Documented | `var q = _orders; await q.Touch(1);` gives no `Touch`; SKILL.md "Some calls" says so |
| F-4.2 LOW, a bracket as a character | Repaired | `$"n {s.TrimStart('(')}"` gives `Text Send`; d4aa670 gave `Text Send Text`. `')'`, `'\''` and two parts in one text are also right |
| F-4.3 LOW, raw texts and parts with quotes | Documented | `$"""a {_mail.Send(1)}"""` gives no `Send`; SKILL.md says so. I did not run a call in a part with quotes |
| F-4.4 LOW, the remark on an own method | Repaired | The row reads `runs Handle (another method runs it)`. A second use reads `another method runs it; its steps are above` |
| F-4.5 INFO | Documented | SKILL.md names the extension method and the interface implemented by its full name. Read only, not run |

## Findings

<a id="f-5-1"></a>
#### F-5.1 · MEDIUM · An own method after `=>` or `??` removes all value steps of that method name

**Where:** `skills/arch/arch-ontology-components-behaviour/scripts/scan_flow.py:188`. The test for "a variable with the name" is `[\w>\]?]\s+Name\s*(…|[;,)]…)`. It also matches `=> Handle,` and `?? Handle;`.

| Code | Steps | Expected |
|---|---|---|
| `f = k switch { 1 => Handle, _ => Cancel };` | `Cancel Touch` | `Handle Send Cancel Touch` |
| `f = g ?? Handle;` | none | `Handle Send` |
| `ids.Select(Handle)`, and later `ids.Count switch { 1 => Handle, _ => null }` | none | `Handle Send`, then `Handle` |

**Harm:** a reader sees one branch of a `switch` and not the other, with no remark. In the last row, an ordinary `Select(Handle)` also disappears. The same forms with a component (`1 => _mail.Send`, `g ?? _mail.Send`) are right.

**How often:** plausible, not seen in a real codebase. The test existed before this change, and d4aa670 showed none of these steps.

**Recommendation:** do not count `=>` and `??` as the type before a variable name, for example with `(?<!=)>` and `(?<!\?)\?`. Add the first row to `FORMS`.

<a id="f-5-2"></a>
#### F-5.2 · MEDIUM · The first method in a list with `{ }` has no step

**Where:** `scan_flow.py:181`. The places for a value include `(`, `,` and `[`, but not `{`.

| Code | Steps | Expected |
|---|---|---|
| `new List<Func<long, Task>> { _mail.Send, _orders.Touch }` | `Touch` | `Send Touch` |
| `new Func<long, Task>[] { _mail.Send, _orders.Touch }` | `Touch` | `Send Touch` |
| `new List<Func<long, Task>> { _mail.Send }` | none | `Send` |

**Harm:** the diagram shows the second and later entries, so the list looks complete while its first entry is absent, with no remark. The form `[_mail.Send, _orders.Touch]` and the form `{ "a", Handle }` are right.

**How often:** plausible, not seen.

**Recommendation:** add `{` to the places, and one row to `FORMS`.

<a id="f-5-3"></a>
#### F-5.3 · LOW · `-=` gives a step

**Where:** `scan_flow.py:181`. `-=` ends with `=`.

`b.Click -= Handle; await _orders.Touch(1);` gives `Handle Send Touch`; the expected step is `Touch`. `b.Click -= _mail.Send` does the same.

**Harm:** the code removes the handler, but the diagram says that another method runs it. `+=` correctly gives the step. This is new since d4aa670. It is rare in a backend operation.

**Recommendation:** exclude `-=` in the same place as `==` and `!=`.

<a id="f-5-4"></a>
#### F-5.4 · LOW · A type or an attribute with the name of an own method gives a step

**Where:** `scan_flow.py:181` and `:187`.

With a private method `Fault` and a type `Fault`, these forms give a false `Fault Send`: `typeof(Fault)`, `default(Fault)`, `(Fault)o` and `Func<long, Fault, Task>`. The same results come from d4aa670. New since then: an attribute `[Handle]` on a local function or its parameter.

**Harm:** a false step, but only when a class has a method and uses a type or an attribute with exactly the same name.

**Recommendation:** leave it, or exclude `typeof(` and `default(` together with `nameof(`.

<a id="f-5-5"></a>
#### F-5.5 · LOW · Three rare value forms have no step

`return _mail.Send;`, `(Func<long, Task>)_mail.Send` and `() => Handle;` give no step. d4aa670 was the same. The third has the cause of F-5.1.

**Harm:** a missing step without a remark, in rare code.

**Recommendation:** one sentence in "What it cannot see" is enough.

**Forms that gave no false step:**
- **Names and values:** object initializers (also nested), named arguments, enum values as value, argument, ternary and index, `case X:`, property patterns, and members of anonymous types.
- **Comparisons:** `==` and `!=` with a method.
- **Declarations:** tuple names, a local function or variable with the same name, lambda parameters, and a `goto` label.
- **Text:** `nameof` in an argument and in an index, a format such as `{id:N0}`, and names in texts and comments.

## Delegation audit

DD-15 to DD-17 are recorded as `DELEGATED` and not material. I saw nothing in this change that contradicts them, but did not re-verify them.
The bundle has no record of iteration 4 yet: no `retrospective-4.md`, no decision for the newly documented limits, and the T-16 "green" row cites d4aa670, not 1362357. The main session must add these before close-out.

## Not checked

- The full test suite, the LF run and a real codebase.
- Everything outside the change, including the other behaviour rules and the design of the page.
- F-4.5 by a run, and a call inside an interpolated part with quotes.
- Configuration values: I ran the existing tests with "configuration" in their name, which pass, and no new cases.
