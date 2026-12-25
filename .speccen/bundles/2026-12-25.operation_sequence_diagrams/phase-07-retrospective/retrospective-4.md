---
type: Retrospective
phase: "07 — Retrospective"
status: COMPLETE
assessment: APPROVED
description: Iteration 4 — approved; 1 medium, 3 low, 1 info
---

<a id="phase-top"></a>
# Operation sequence diagrams — Retrospective, iteration 4

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Date:** 2026-12-25

## Assessment

**APPROVED**

| Severity | Count |
|---|---|
| CRITICAL | 0 |
| HIGH | 0 |
| MEDIUM | 1 |
| LOW | 3 |
| INFO | 1 |

- F-3.1, F-3.2 and F-3.3 are repaired. F-3.4 is a documented limit.
- I ran 156 operations of my own, 15 operations for the earlier findings, and 8 operations with configuration values. I wrote the expected calls, conditions and stops before each run.
- Many of the differences were not faults. The diagram was right and my expectation was not exact: for example, a "not certain" remark after `??`, `#if` or `goto`. The findings below are the real faults that remain.
- No configuration value reached an output, and each scan ended.
- F-4.2 comes from the last repair (d4aa670). The missing calls of F-4.1 are older.
- I reviewed the code at d4aa670. HEAD moved to 6de8b07 during the review, and that commit changes only bundle files.

## Earlier findings

| Finding | Result | Evidence from my runs |
|---|---|---|
| F-3.1 inherited field | **repaired** | `Place` gives the stop, `Save`, `Send`. `Only` gives `Send`. `this.` and `base.` work, and so does a field two classes up. Also correct: a generic base class with `IRepoAccess<T>`, a base class with a primary constructor, a static field, and a `private` base field with the same name and another type. |
| F-3.2 call after a LINQ word, `new` or `?` | **repaired** | All five cases of the third review give their steps. `where Allowed(id)` now has "the condition is not certain", which is correct. `join … on`, `let`, `group … by` and a local function with `where T : class` also work. |
| F-3.3 abstract class as a dependency | **repaired** | One class below it: `Notify` opens the override, with `Send`. Two classes: nothing opens, and the text is "AEngine can override this method". An abstract method and a class without a role also have a step. |
| F-3.4 generic handler base | **accepted limit** | Still no step. "What it cannot see" names it, and the page says that the scan found no step. |

## Findings

<a id="f-4-1"></a>
#### F-4.1 · MEDIUM · A component or its method that goes into a variable, a table or a named argument is lost without a remark

- **Location:** `scan_flow.py:174-185` (`_handed`). It accepts a method reference only directly after `(` or `,`. `_components` (`:155`) knows only fields, dependencies and parameters, not a local variable that holds one.
- **Reference:** R-1; DD-9 (a call without a certain target stays in the diagram). "Not covered" and "What it cannot see" do not name these forms.
- **Origin:** older than d4aa670. The same cases fail on 4baa886, except the table, which I ran only on the new code.

| Case | Actual | Expected |
|---|---|---|
| `var map = new Dictionary<string, Func<long, Task>> { ["a"] = _mail.Send, ["b"] = _orders.Touch }; await map[s](1); await _orders.Find(1);` | `Find` | `Send`, `Touch`, `Find` |
| `Func<long, Task> send = _mail.Send; await _orders.Touch(id); await send(id);` | `Touch` | `Send`, `Touch` |
| `await Run(ids, work: _mail.Send);` and `await Run(ids, work: Mail1);` | only `Run`, two times | also `Send`, and `Mail1` with `Send` |
| `var q = _orders; if (id > 1) return; await q.Touch(id); await _mail.Send(id);` | the stop, `Send` | the stop, `Touch`, `Send` |

**Consequence.** When the operation has another step, nothing shows that a call is missing. A reader can conclude that the operation sends no mail. When it has no other step, the page says that the scan can miss a form.

**Why not HIGH.** With injected fields, these forms are not usual. The usual forms are correct: `ids.Select(_mail.Send)`, and a table with lambdas (`["a"] = () => _mail.Send(1)`).

**Proposed repair:**
- Let `_handed` also accept a reference after `=`, `?`, `:` or `=>`, and before `;`, `}` or `:`.
- For `var q = _orders;`, one line in "What it cannot see" is enough.
- Without a repair, add all four forms to that list and to the pull request.

<a id="f-4-2"></a>
#### F-4.2 · LOW · A bracket as a character inside `$"{…}"` gives a second, false step

- **Location:** `scan_flow.py:31-37` (`with_parts`). It copies the code of `{…}` with its character literals, so `match_paren` counts the bracket in `'('`. `closed` then has another end for the same call.
- **Reference:** R-1.
- **Origin:** d4aa670. The case is correct on 4baa886.

**Case:** `await Handle2($"n {s.TrimStart('(')}"); await _orders.Touch(id); await _mail.Send(id);`

**Actual:** `Handle2`, `Touch`, `Send`, and again `Handle2` with "the scan does not find this method in OrderManager". `await _stock.Note($"n {s.TrimEnd(')')}", null)` gives `Note` two times, first with the same type of remark.

**Expected:** `Handle2`, `Touch`, `Send`.

**Consequence.** The reader sees a call that the code does not have, with a remark that is not true. No other step is lost. The form is rare: one bracket without its partner, in an interpolated text, in an argument of a call. With both brackets (`Replace('(', ' ').Replace(')', ' ')`) the result is correct.

**Proposed repair:** in `with_parts`, replace the content of character literals in the copied part with spaces. Add the case to FORMS.

<a id="f-4-3"></a>
#### F-4.3 · LOW · Some calls inside an interpolated text are missing or have no condition

- **Location:** `scan_flow.py:34-36` (the two patterns), and `:69` (`Body` gets the source without the visible parts).
- **Reference:** R-1, scenario "ordinary forms of code" ("in an interpolated text"); R-2 for the last row.

| Case | Actual | Expected |
|---|---|---|
| `$"v {(Ok(id) ? "yes" : "no")}"` (C# 11, quotes inside) | no `Ok` | `Ok` |
| `$"""<a "q">{Key(id)}</a>"""` | no `Key` | `Key` |
| `$@"c:\{Key(id)}\"` (ends with a backslash) | no `Key` | `Key` |
| `$"x {(id > 1 ? (await _orders.Find(id)).Code : null)}"` | `Find` without a condition | `Find`, "the condition is not certain" |

**Consequence.** Small. A component call inside such a text is rare, and the later steps stay correct.

**Proposed repair:** name the limit in "What it cannot see". For the last row, add an "unsure" condition when the part contains `?`.

<a id="f-4-4"></a>
#### F-4.4 · LOW · An own method as an argument does not say that another method runs it

- **Location:** `render_sequence.py:192` and `behaviour_model.py:920-922` (`_own`). The model has `handed: true`, but the page shows no text for it.
- **Reference:** DD-9: "an arrow with the reason in words, and nothing opened below it … a method that is given as an argument".
- **Origin:** d4aa670. Before it, this step was missing.

**Case:** `await Run(ids, Mail1); await Run(ids, _mail.Send);`

**Actual:** "runs Mail1", with `Send` open below it, and no remark. The second line gives "Send (another method runs it; …)".

**Expected:** the same remark on both.

**Consequence.** The reader sees `Mail1` as a direct call after `Run`. In the code, `Run` calls it, one time for each id. The called component is correct.

**Proposed repair:** show "another method runs it" for an own step with `handed` too. Record in DD-9 or DD-16 that an own method does open.

<a id="f-4-5"></a>
#### F-4.5 · INFO · Two forms have a step with a remark, but their content is not opened

- **Extension method on a component:** `_orders.Must(id)`, with `static Task<Order> Must(this IOrderAccess orders, …)` in the source, gives "the scan does not find this method in OrderAccess".
- **Explicit interface method:** `async Task IBookEngine.Check(…)` gives the same remark.

The page is honest in both cases. One line in "What it cannot see" is enough.

**Forms that hold**
- **Classes:** primary constructors, partial classes, a template method in a generic base class, a decorator (named, not opened), two handlers of one event, and an interface that inherits a generic interface.
- **Errors:** a nested `try`, `catch … when`, `finally`, a retry loop, `throw;`, and `ThrowIfNull`.
- **Flow:** `switch` statements and expressions, `while` with a call in its test, `await foreach`, local functions, and early returns.
- **Data and async:** `with`, `??=`, `Lazy<T>`, `Task.WhenAll`, `Parallel.ForEachAsync`, and records in patterns.
- **No false step** from a comment (also with `$"{…}"` in it), a raw SQL text, `{{…}}`, a `#region`, or a text that ends with `$`.
- **`return;` at the end of a `try`** has no stop row. The next step says that the code can leave before it.

**Configuration values.** I used five values: a key, a connection string, a queue name, a value with a quote and braces, and a path.
- **Places:** inside and next to `{…}` in `$"…"`, `$@"…"` and `$"""…"""`, in a format part, a `case`, a `while`, a `foreach`, a `catch` filter, a `throw`, and an argument.
- **Result:** I searched every file of the three layers, also after I removed the escapes. No value was there. The diagrams show `configuration_value_left_out`.

**Scans that do not end.** None.
- 1,000 own calls in one method took 3.5 s, and 500 took 1.2 s.
- Seven unusual texts took less than 1.7 s each: for example, 1,500 comparisons with `<`, 3,000 interpolated parts, and 5,000 spaces.

`test_sequence_diagrams.py` passes: 17 tests in 5.6 s.

## Delegation audit

| Decision | Code does what it says | Remark |
|---|---|---|
| DD-9, no certain target | **mostly** | Correct for two classes with one interface, and for a component method as an argument. An own method as an argument opens and has no reason (F-4.4). The forms in F-4.1 have no arrow. |
| DD-10, a stop after its calls | yes | `return new Order(0, 0, Key2(id))` gives `Key2`, then the stop. |
| DD-11, one list of forms of a value | yes | See "Configuration values". |
| DD-12, limits | yes | "What it cannot see" names them. |
| DD-13, the class that runs | yes | Overrides open correctly through a generic base class and through a partial class. |
| DD-14, F-2.2 as an open part of F-1.3 | not a code decision | Its basis is stated. The log says that the Architect later lifted the limit on repairs. |
| FR-6, never guess | yes | Each case with more than one possible class or method was named and not opened. |

- The main session added DD-15 to DD-17 during this review. The code does what they say in my runs.
- I found no material decision in DD-9 to DD-14 that needed a stop.

## Not checked

- The full suite, as instructed, and `test_layout_sizes_per_level`.
- The real codebase that the implementation record names.
- R-6 to R-8 beyond their tests, except the configuration values.
- The look of the page in a browser. I read the rows from the SVG.
- The proposed repairs. I did not build or run them.
- If my C# cases compile. I wrote them by hand and did not use a compiler.
