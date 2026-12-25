---
type: Retrospective
phase: "07 — Retrospective"
status: COMPLETE
assessment: CHANGES REQUESTED
description: Iteration 2 — 2 high, 2 medium, 2 low; overrides and inherited calls in an expression
---

<a id="phase-top"></a>
# Operation sequence diagrams — Retrospective, iteration 2

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Date:** 2026-12-25

**Branch/Commit:** `speccen/factory/2026-12-25.operation_sequence_diagrams` at `fa9e243`, base `a8fd4fb`

## Assessment

**CHANGES REQUESTED**: 0 critical, 2 high, 2 medium, 2 low.

- The repairs of F-1.1 and F-1.2 hold in every form I ran. No configuration value reached an output.
- The two HIGH findings come from the new reading of base classes (commit `0b364c1` and the same part of `f9d921f`).
    - When a class overrides a method of its base class, the diagram opens the base version, which does not run.
    - A call of an inherited method after `=>`, `?` or `??` is still lost.
- Both are local corrections in `behaviour_model.py` and `scan_flow.py`.

I ran about 45 invented C# cases through the commands. For F-2.1 and F-2.3 I also ran the code from before the repair (`43debfe`). None of the cases was seen in a real codebase.

## Earlier findings

| Finding | Result | Evidence from my runs |
|---|---|---|
| F-1.1 value with a quote | repaired | `ab"cd-12345-zz` and `x{9}y"q&<z>-77` as verbatim, escaped, `$@"…"`, `$"…"` and raw `"""` text. All three commands gave exit 0, and the value was in no file |
| F-1.2 stop before its own call | repaired | `return await`, a block, `throw new X(await …)`, `else` and `catch`: the call comes first, then the stop |
| F-1.3 calls that disappear | **partly** | Repaired: two classes for one interface, `Select(_mail.Send)`, `?.`, `this.Check(id)` and `await Log(id)` in a base class. Open: an inherited call after `=>`, `?` or `??` (F-2.2), and `this.` to an overload with the same name (F-2.6) |
| F-1.4 filter of a `catch` | repaired | "HttpRequestException is caught and ignored, only when ex.StatusCode == HttpStatusCode.NotFound" |
| F-1.5 rules of another `catch` | repaired | The stop in the second clause links only to `@catch#1f2ae542`. I did not run the nested `try` again |
| F-1.6 unrelated class opened | repaired | `registry.Register(_orders)` says "the scan does not find this method in the source". `Ledger.Register` is not opened. See F-2.5 for a side effect |
| F-1.7 local function, stored lambda | repaired as decided | Both say "the place in the order and the condition are not certain". The missing call `Undo()` is a documented limit |
| F-1.8 repeated calls | `while` and `do` repaired; lambda over items accepted as a limit | The call in the head has `repeats: while (…)` in both forms |
| F-1.9 extension method | repaired | `TouchAll (the scan does not find this method in OrderAccess)` |
| F-1.10 two values, one rule | accepted, documented limit | It is in "What it cannot see". I did not run it again with two values |
| F-1.11 `yield break` | repaired | The stop says "returns" |

## Findings

No CRITICAL finding.

<a id="f-2-1"></a>
#### F-2.1 · HIGH · The diagram opens the base version of a method that the class overrides

- **Location:** `behaviour_model.py`, `_Flows._own` (`owner = s.get("type", t)`) and `_Flows._call` (`owner = next(… _family …)`). A flow has the id of the class that contains the text, so the class that really runs is lost.
- **Scope:** in. The repair introduced it. At `43debfe` the first case had no step, and the second had only the arrow `Reset`.
- **Reference:** R-1; FR-6 `conversion_never_guesses`; DD-9.

**Case 1, a manager with a base class:**

```csharp
public abstract class BaseManager {
    protected async Task Run(long id) { await After(id); }
    protected virtual async Task After(long id) { await _m.Send(99); }
}
public class OrderManager : BaseManager, IOrderManager {
    public async Task A(long id) { await Run(id); }
    protected override async Task After(long id) { await _orders.Touch(id); }
}
```

**Actual:**

```
runs BaseManager.Run
runs After
MailAccess.Send   (not in the components layer)
```

**Expected:** `OrderAccess.Touch`, or `After` with a note that a derived class overrides it. `MailAccess.Send` never runs here.

**Case 2, a called component:**
- `TaxEngine : EngineBase` inherits `Reset`, which calls the virtual `OnReset`. `TaxEngine` overrides `OnReset` with `_mail.Send(id)`.
- **Actual:** `TaxEngine.Reset`, `runs OnReset`, `OrderAccess.Find`.
- **Expected:** `MailAccess.Send`.

**Case 3, an abstract method:** the diagram says "runs Core (the scan does not find this method in BaseManager)". The doubt is visible, but the override in `OrderManager` is in the source and is not shown.

**Consequence.** The diagram shows a component call that the code does not make, and leaves out the one that it does make. It says nothing about doubt. A base class with a virtual step is ordinary .NET code, so a reader of a normal codebase is misled.

**Proposed repair.**
- Smallest: in a flow of a base class, when a called method is overridden in a class of the source, open nothing. Set `unsure` to "a derived class can override this method".
- Better: keep the running class with the flow and resolve own calls from that class first.
- Add cases 1 and 2 to T-10, and name the remaining limit in the skill.

<a id="f-2-2"></a>
#### F-2.2 · HIGH · A call of an inherited method after `=>`, `?` or `??` is not in the diagram

- **Location:** `scan_flow.py:177-178`, `_own_calls`. The test looks at the word before the name. After `>` or `?` that word is empty, and an empty word is not in `BEFORE_CALL`. The code then takes the call for a declaration such as `Task<int> Log(`.
- **Scope:** in. It is the open part of F-1.3.
- **Reference:** R-1, scenario "other forms of a call": a method of a base class is a step.

**Cases, with `Log` in the base class, which sends a mail:**

| Code | Diagram |
|---|---|
| `public Task A(long id) => Log(id);` | none; the page says "The scan found no step for this operation" |
| `public Task A(long id) => this.Log(id);` | correct |
| `public Task A(long id) => Own(id);`, method of the same class | correct |
| `await _retry.ExecuteAsync(() => Log(id)); await _orders.Touch(1);` | only `Touch` |
| `await Task.WhenAll(ids.Select(x => Log(x)));` | no step |
| `var x = cached ?? Log(3);` | no step |
| `id > 0 ? await Log(1) : await Log(2)` | both steps; correct because of the word `await` |

**Expected:** a step `BaseManager.Log`, with its steps below it, in each case.

**Consequence.** An operation that hands its work to a base class with an expression body has an empty diagram. In the other forms the call is lost without a sign. The method with `=>` is common C#. The scenario of R-1 is not met, which makes this HIGH.

**Proposed repair.** Accept the call when the text before the name ends with `=>`, `??` or `?` after a blank. Refuse `>` only when it closes a type argument, and `?` only when it follows a type name directly (`Task<int>? Log(`). Add the first and fourth cases to T-10.

<a id="f-2-3"></a>
#### F-2.3 · MEDIUM · `nameof(_mail.Send)` is drawn as a call

- **Location:** `scan_flow.py:162-169`, `_handed`. It accepts each `(` or `,` before the member. `_given` has `nameof` in its list of words, but `_handed` does not.
- **Scope:** in. The repair introduced it. At `43debfe` the same code gave no step.
- **Reference:** R-1; FR-6.

**Case:**

```csharp
_logger.LogError("x {M}", nameof(_mail.Send));
if (id == 0) throw new ArgumentException("bad", nameof(_orders.Find));
await _orders.Touch(1);
```

**Actual:**

```
MailAccess.Send   (another method runs it; not in the components layer)
only when id==0 | OrderAccess.Find   (another method runs it; not in the components layer)
id==0 | The operation stops | throws ArgumentException
OrderAccess.Touch
```

**Expected:** the stop and `Touch` only.

**Consequence.** The page shows two calls that do not exist. `nameof` through a field is valid C#, mostly in log lines, but it is not frequent. "Needs attention" also counts these places as calls without a record.

**Proposed repair.** Skip a place whose opening bracket belongs to `nameof`. Add one assertion to T-10.

<a id="f-2-4"></a>
#### F-2.4 · MEDIUM · A call of a base overload opens the method of the class with the same name

- **Location:** `scan_flow.py:180` (`name not in self.own`), and `behaviour_model.py`, `_Flows.open` (`len(same) == 1 or self._fits(…)`). A single method opens even when the number of arguments does not fit.
- **Scope:** in.
- **Reference:** FR-6; R-1.

**Case:**
- The base class has `Save(Order o, bool now)`, which sends a mail.
- `OrderManager` has `Save(Order o)`, which calls `_orders.Save(o)`.
- The operation calls `await Save(order, true);`.

**Actual:** `runs Save`, then `OrderAccess.Save` with the red box "The fault is ignored. The method goes on."

**Expected:** `runs BaseManager.Save`, then `MailAccess.Send`.

**Consequence.** The diagram shows a wrong call and a problem that this operation does not have. It needs the same name in both classes with another number of arguments, so it is plausible but not frequent.

**Proposed repair.** When no own overload fits the number of arguments and the base class has the name, use the base class. When nothing fits, say so and open nothing.

<a id="f-2-5"></a>
#### F-2.5 · LOW · "Does not find this method in the source" for a method that a class inherits

- **Location:** `behaviour_model.py`, `_Flows._given` (`on in _family(self.facts, c)`). It accepts classes that derive from the stated type, but not its base classes.
- **Scope:** in; from the repair of F-1.6.

**Case:** `OrderDocument.Import(order, _orders);`, where the static `Import` is in the base class `Document`.

**Actual:** `runs Import with OrderAccess (the scan does not find this method in the source)`.

**Expected:** `runs Document.Import`, with `OrderAccess.Save` below it.

**Consequence.** Steps are missing, and the reason that the page gives is not true. The reader does see that something is missing.

**Proposed repair.** Also accept a class that is a base of the stated type.

<a id="f-2-6"></a>
#### F-2.6 · LOW · `this.` to an overload with the same name gives no step

- **Location:** `scan_flow.py:178` (`name == self.meth["name"] and m["on"] != "base"`).
- **Scope:** in; a remaining part of F-1.3.

**Case:** `Load(long id)` has `return this.Load(id, true);`, and the operation calls `Load(id)`.

**Actual:** `runs Load`, and nothing below it. The call `OrderAccess.Touch` in the second overload is lost.

**Expected:** the second overload with its call. The form without `this.` works for an operation.

**Consequence.** Steps are missing without a note. The form is rare, because most code leaves out `this.` here.

**Proposed repair.** Skip only when the call can be the method itself, by its number of arguments.

## Delegation audit

| Decision | Result against the code |
|---|---|
| DD-1, done criteria | "Without a value" now holds in my runs. I did not check the comparison or the full suites |
| DD-2, comparison outside the repository | Not checked |
| DD-3, `flows` | Holds. `flows` is a new key, and T-8 confirms the earlier rule ids of the examples |
| DD-4, calls without a record | Holds for a given component. F-2.5 is a gap in the search for the type |
| DD-5, values replaced | Holds. The fixed word is in the place of the value, and the exit 4 check stays |
| DD-6, SVG from Python | Holds. No `<script` in the behaviour view |
| DD-7, one opening for each method | Holds. Two own methods that call each other, each called again, end with "its steps are above" |
| DD-8, LF | Holds. No CR in any written file on Windows |
| DD-9, no certain target | **[Delegation] Partly.** It holds for two classes and for a given method. It does not hold for a virtual method, which opens without a word (F-2.1) |
| DD-10, place of a stop | Holds in all forms that I ran |
| DD-11, one list of forms | Holds. `left_out` and `found` both use `variants` |
| DD-12, limits | The repaired items are repaired, and the two limits are in the skill |

| Fence | Result |
|---|---|
| FR-1, view links to the owning layer | The bypass is recorded. The record says that the question did not name the older decision, so the Architect must confirm it |
| FR-2, values never recorded | Complies now |
| FR-3, view in Python | Complies |
| FR-4, additive format | Does not cross for `flows`. The added `repeated` in `steps` is as in iteration 1 |
| FR-5, `scan_csharp.py` unchanged | Complies; it has no diff |
| FR-6, never guess | **[Delegation] Recorded as `complies`, but F-2.1 and F-2.4 cross it.** Both choose one method when another one runs |
| FR-7, rules on call edges | Holds. Calls without a record have no rule in my runs |

DD-9 to DD-12 are "not material", and I agree. They change no format key that existed, no rule id and no dependency.

**Tests.** The 13 tests in `test_sequence_diagrams.py` pass here (4.0 s), and all have a row in the register. T-10 has no override of a base method, no inherited call after `=>`, and no `nameof`. It therefore lets F-2.1, F-2.2 and F-2.3 through.

**Other results without a finding:**
- **Step shown twice:** I found no single call that is drawn twice.
- **Condition from `?.`:** right in five forms, also with an `if` around it and in a ternary, where it says "not certain".
- **Too broad value check:** I tried 23 usual settings, among them a cron text, URLs, a log template, a path and a connection string. Only `sans-serif` and `call chain` gave exit 4, because the page itself has these words. The version before this change refuses both as well.
- **Speed:** a method with 300 comment lines and 40 calls took 1.6 s for two commands. One with 600 code lines and 200 calls took 1.1 s.
- **Documentation:** the skill says that a step in a lambda states that its place is not certain. For `Select`, `ForEach` and one `ExecuteAsync(() => …)` it does not say so. The order was right in those cases, so this is for information only.

## Not checked

- The full test suite, as the work order says, and the run with LF.
- The real codebase, its scan time, and the comparison with the page made by hand.
- The diagrams in a browser. I read the rows from the SVG as text.
- The generated example files line by line; I rely on T-8 for them.
- The gate-check tables of Phases 01 to 05, and the implementation record of Phase 05.
- The domain layer beyond exit codes and the search for values.
- Partial classes, several event handlers and `switch` sections. Iteration 1 covered them, and I did not run them again.
