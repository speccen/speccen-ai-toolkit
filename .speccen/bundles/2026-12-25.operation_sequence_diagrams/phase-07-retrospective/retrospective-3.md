---
type: Retrospective
phase: "07 — Retrospective"
status: COMPLETE
assessment: CHANGES REQUESTED
description: Iteration 3 — 2 high, 1 medium, 1 info; an inherited field, and a call after a LINQ word
---

<a id="phase-top"></a>
# Operation sequence diagrams — Retrospective, iteration 3

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Date:** 2026-12-25

## Assessment

**CHANGES REQUESTED**

| Severity | Count |
|---|---|
| CRITICAL | 0 |
| HIGH | 2 |
| MEDIUM | 1 |
| LOW | 0 |
| INFO | 1 |

- All six earlier findings are repaired.
- **F-3.2 is new.** Commit 572987c caused it, and the diagram was correct before that commit. The repair is small.
- **F-3.1 is not new.** The two earlier reviews did not report it. The components layer has the same gap.
- The code at 572987c is what I reviewed. HEAD moved to 4fd0a00 during the review, but that commit changes only bundle files.
- To compare, I ran the same cases on a copy of the version before the repair (fa9e243).

## Earlier findings

| Finding | Result | Evidence from my runs |
|---|---|---|
| F-2.1 override | **repaired** | `OrderManager : ManagerBase<Order> : RootBase<T>`: `Run` opens `OrderManager.Before`, then `ManagerBase.Before`, then `RootBase.Before` (through `base.`). It also opens `OrderManager.Core` (abstract) and `ManagerBase.After` (an override in the middle class). `_tax.Reset(id)` opens `TaxEngine.OnReset` and `Send`. A `sealed override` in a middle class and an override in a second partial file also work. |
| F-2.2 inherited call in an expression | **repaired** | `() => Log(id)`, `ids.Select(x => Log(x))`, `cached ?? Log(3)` and `id > 0 ? Log(1) : Log(2)` give `RootBase.Log` with `Send` below it. T-15 has the method with an `=>` body, and it passes. The new test for a local function causes F-3.2. |
| F-2.3 `nameof` | **repaired** | `LogError(nameof(_mail.Send)); await _orders.Touch(1);` gives only `Touch`. |
| F-2.4 overload in the base class | **repaired** | `Save(order, true)` opens `RootBase.Save`. `Save(order)` opens `OrderManager.Save`. |
| F-2.5 inherited static method | **repaired** | `OrderDocument.Import(order, _orders)` opens `DocumentBase.Import`, with `Save` below it. |
| F-2.6 `this.` to an overload | **repaired** | `Load(id)`, then `Load(id, true)`, then `Touch`. |

## Findings

<a id="f-3-1"></a>
#### F-3.1 · HIGH · A call on a field that the class inherits is not in the diagram

- **Location:** `scan_flow.py:60` (`known`). It has only the parameters and the `receivers` of the class itself. Those come from `skills/arch/arch-ontology-components/scripts/` (`receivers = dict(t["fields"])`), without the fields of the base classes.
- **Reference:** R-1, "each call as an arrow". The "Not covered" list names a component in a list, a property or a factory result, but not an inherited field. "What it cannot see" does not name it either.
- **Origin:** older than 572987c.

**Case:**

```csharp
public abstract class ManagerBase {
    protected readonly IMailAccess Mail; protected readonly IOrderAccess _orders;
    protected ManagerBase(IMailAccess mail, IOrderAccess orders) { Mail = mail; _orders = orders; } }
public class OrderManager : ManagerBase, IOrderManager {
    public OrderManager(IMailAccess mail, IOrderAccess orders) : base(mail, orders) { }
    public async Task Place(Order order) {
        if (order.Id == 0) return;
        await _orders.Save(order);
        await Mail.Send(1); }
    public async Task Only(long id) { await Mail.Send(id); } }
```

**Actual:**
- `Place` has one row: the stop `order.Id == 0`. The page also says "Reaches 0 component methods" and "No component call."
- `Only` has no diagram. The page says that the scan found no step, and that the code can have a form that the scan does not read.
- "Needs attention" does not name the calls.
- `this._orders.Touch(id)` and `base._orders.Touch(id)` are also lost.
- The same loss occurs inside a base class that uses a field of its own base class. In my two-level case, the `Mail.Send` calls of `ManagerBase.Before` and `ManagerBase.After` are missing.

**Expected:** `Save` and `Send` as arrows, or a sentence that says which calls the scan does not read.

**Consequence.** A reader concludes that `Place` checks an id and does nothing else. A base class that keeps the injected objects in `protected` fields is ordinary .NET code. The repair now opens more base-class flows, so readers will see more of these gaps.

**Proposed repair:**
- In the behaviour scan, add the `receivers` of the base classes in the source to those of the class. The class itself wins when both have the name. Leave out the `private` fields of a base class.
- Give these to `Flow` only. The step then says "not in the components layer", as for `Lazy<T>` (R-5). No rule id and no call record changes.
- If the run has no budget for this, add the limit to "Not covered" and "What it cannot see", and put it in the pull request.

<a id="f-3-2"></a>
#### F-3.2 · HIGH · A call after a LINQ word, after `new` or after `?` without a space removes every call of that method

- **Location:** `scan_flow.py:186-192` (`_declares`), `:25` (`BEFORE_CALL`), `:87` and `:93` (`self.local`).
- **Reference:** R-1, scenario "own method and event".
- **Origin:** commit 572987c.

Each word before a name that is not in `BEFORE_CALL` counts as a return type. The scan then takes the name as a local function and drops every call of it in that method, except calls with `this.` or `base.`. This also affects the class's own methods, which were correct before.

**Cases, with `private async Task Handle(long id) { await _mail.Send(id); }`:**

| Body of the operation | Before (fa9e243) | Now |
|---|---|---|
| `var tasks = from id in ids select Handle(id); await Task.WhenAll(tasks);` | `Handle`, `Send` | no step |
| `from x in ids select Note(x)`, and later `await Note(1);` | `Note`, `Send`, `Note` | no step |
| `… from id in ids where Allowed(id) …`, where `Allowed` can throw | `Allowed` and its stop | both missing |
| `var t = id > 0? Handle(1) : null; await Handle(2);` | `Handle`, `Send`, `Handle` | no step |
| `ProcessingFault(id); throw new ProcessingFault("x");` (a method and a type with one name) | `ProcessingFault`, `Send` | no step |

**Expected:** the steps of the column "Before".

**Consequence.** An operation that sends a mail has the text "The scan found no step". When it has other steps, the loss has no sign at all. `from … select Method(…)` with `Task.WhenAll` is a common form in .NET code. The last two rows are less common.

**Proposed repair:**
- Do not count these words as a type: `select`, `where`, `orderby`, `by`, `on`, `equals`, `new`, `ascending`, `descending`.
- `new Name(` is also no call, so `_own_calls` must skip it. `_sites` does this already.
- Better: accept a declaration only when the bracket after the parameters is followed by `{`, `=>` or `where`. A call never has `{` or `=>` there. This also repairs `id > 0? Handle(1)`.
- Add the five rows to T-15.

<a id="f-3-3"></a>
#### F-3.3 · MEDIUM · For an abstract class as a dependency, the diagram opens the base version and says nothing about doubt

- **Location:** `behaviour_model.py`, `_Flows._call` and `_find`. `run` is the abstract class, so no override is found.
- **Reference:** DD-9 (name the call and open nothing when the class is not certain); FR-6.
- **Origin:** older than 572987c.

**Case:** `abstract class NotifyEngine` has `public virtual async Task Notify(long id) { await Orders.Touch(id); }`. `SmsEngine : NotifyEngine` overrides it with `await _mail.Send(id);`. The operation calls `_n.Notify(id)` on a field of type `NotifyEngine`.

**Actual:** `Notify` to `NotifyEngine`, and below it `Touch` to `OrderAccess`, without a remark.

**Expected:** open nothing, and say that a derived class can override the method. With exactly one derived class, its override is also a good answer.

**Consequence.** The reader sees a component call that never runs, because no object of an abstract class exists. Injection of an abstract class is less common than injection of an interface, so this is MEDIUM. A related gap: an abstract method gives "the scan does not find this method in NotifyEngine" when the class has a role. When the class has no role (`NotifierBase`), the call has no step at all, although `components.json` has the call.

**Proposed repair:** in `_call`, when the found method has an override in a class below the target, return `opens: []` and an `unsure` text.

<a id="f-3-4"></a>
#### F-3.4 · INFO · An event whose handler gets the interface from a generic base class has no step

`PlacedHandler : HandlerBase<Placed>`, with `HandlerBase<T> : INotificationHandler<T>`. After `_bus.Publish(new Placed(id))` the page says that the scan found no step, and that the code can have a form that it does not read. The page is honest here. One line in "What it cannot see" is enough.

**Cases of the repair that hold**
- **Hiding:** with `new`, a call in the class opens its own version, and a call in the base class opens the base version. A `private` method with the same name in both classes also goes to the right one.
- **Arguments:** optional, named and `params` arguments, a tuple, a lambda and `new Dictionary<string, int>()` all select the right overload. Two overloads with the same number of arguments are named and not opened.
- **Circles:** `Loop` with `base.Loop`, and `Ping` with an overridden `Pong`, both end and refer to the steps above.
- **Local function:** a real local function hides the method, and `this.Log(id)` still opens the inherited one.
- **Operation only in the base class:** a caller of the component gets its steps and its stop. It has no page of its own, which is a known limit.

**R-1 to R-5, ordinary cases.** They hold, apart from the findings above. One mixed operation gave the right rows and order for:
- a stop with its value, an `else`, a loop, a `switch` with two labels, and `?.`;
- `Lazy<T>.Value` in a called component, and `Select(_mail.Send)`;
- a `catch` with a filter that throws again, `ThrowIfNull`, and an ignored fault.

`test_sequence_diagrams.py` passes: 15 tests in 4.6 s. T-15 lets F-3.2 through, because it has no LINQ query, no `new` and no `?` without a space. No test has an inherited field.

## Delegation audit

| Decision | Code does what it says | Remark |
|---|---|---|
| DD-9, no certain target | **partly** | It holds for an interface with more than one class, a method as an argument, and code in a lambda or a local function. An abstract class as a dependency is opened without a remark (F-3.3). |
| DD-10, a stop after its calls | yes | `scan_flow.py` uses the end of the statement as the place of the stop. T-9 passes. |
| DD-11, one list of forms of a value | yes, by its test | T-13 passes. The repair commit does not touch this code. |
| DD-12, limits | yes | The skill names a lambda that runs more than once (F-1.8), and two values that give one text (F-1.10). |
| FR-6, never guess | **weak in F-3.3** | Overloads that the scan cannot separate are named and not opened. |

- DD-13 was added during this review. The code does what it says for a class that the scan knows. An abstract class as a dependency is outside its words.
- The implementation record says that no step was lost on the checked codebase. That can be true there, but F-3.2 shows that it is not true in general.
- I found no material decision in DD-9 to DD-13 that needed a stop.

## Not checked

- The full suite, as instructed, and `test_layout_sizes_per_level`.
- The real codebase that the implementation record names.
- R-6 with twenty methods, R-7 and R-8, beyond their tests in `test_sequence_diagrams.py`.
- The look of the page in a browser. I read the rows from the SVG.
- The proposed repairs. I did not build or run them.
- DD-14 and the rules for the end of the repair loop. That decision belongs to the main session.
