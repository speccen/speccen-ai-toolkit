# Behaviour scan finds failure and permission rules

The behaviour scan of the system ontology finds two rule kinds that the rule model already has, but that no
scanner finds: `failure` and `permission`. This is step 2 of a larger plan. Build only this step.

## Why

A review by hand of a real codebase found two serious defects that the behaviour layer cannot show today:

1. An operation calls a component that can return a fault. The operation does not look at the result, so it
   reports success when the save failed.
2. One operation of a contract has no authorization attribute. The other operations of the contract have it.

Both can be found from the source text. The rule format, the STE sentences and the DSL text of the two kinds exist
since step 1.

## What to deliver

1. **Failure rules for a call that can return a fault.** A call between components whose declared return type is a
   result type that can hold a fault. The rule says what the caller does with the fault:
   - `ignore`: the caller does not look at the result;
   - `return`: the caller tests for a fault and returns it;
   - `translate`: the caller tests for a fault and returns or throws another one.
2. **Failure rules for an exception.** A `catch` block around a component call that ignores the exception, throws
   it again or throws another one. A `catch` block that calls a component stays a `sequence` rule.
3. **Permission rules for an operation.** What an authorization attribute on the operation, its contract or its
   component says about the caller, including `AllowAnonymous`.
4. **Missing authorization.** An operation without authorization in a contract where other operations have it is
   listed under "Needs attention", with its `file:line` and the count of the operations that do have it. It is a
   fact, not a verdict.
5. **Ignored faults** are also listed under "Needs attention", with their `file:line`.
6. **Pages.** The operation pages, the summary and `view.html` show the new rules like the other kinds: STE and DSL
   columns, a colour for each kind, counts and a legend.
7. **Example pages.** Extend the invented sample codebase with one example of each case, and regenerate the
   example ontology pages with their `make_sample.py`. Report any difference in a page of a layer that this change
   does not touch.
8. **Documentation.** The behaviour skill, `rule-model.md` (it says that no scanner finds these kinds), and
   `README.md` and `ARCHITECTURE.md` where they name the kinds.

## The code pattern to recognise

Names are invented.

```csharp
public sealed record Outcome<T>(OutcomeType Type, T? Result = default, Fault? Fault = default);

Task<Outcome<Order>> Save(Order order);                          // a contract method that can return a fault

var saved = await this.orderAccess.Save(order);                  // return
if (saved.IsFault) return saved.Fault;

await this.orderAccess.Save(order);                              // ignore
```

```csharp
public interface IOrderManager
{
    [Authorize]
    Task<Outcome<Order>> Find(FindOrderQuery query);

    Task<Outcome<Order>> Cancel(CancelOrderIntent intent);       // no authorization: needs attention
}
```

## Decisions already taken by the Architect

- `failure` and `permission` are kinds of the integration family.
- Conditions are CEL. A rule without a certain DSL text has a `dsl_gap` that says why. Never guess.
- The ontology records facts with provenance, not verdicts.
- A manager may call an access component directly, without an engine. Never report that as a layering violation.

## Limits

- Python standard library only. No new dependency.
- The scan reads C# as text. When it cannot be certain, it says so and makes no rule. For an ignored fault, a wrong
  "ignored" is worse than a missing one: a result that is stored, returned, passed on or tested is not ignored.
- Changes to the formats are additive. Existing rule ids do not change.
- Configuration values are never recorded or shown.
- Existing colours keep their meaning. A new colour fits what people expect, and stays different from its neighbours.
- Name no client and no real codebase: this repository is public.
- Tests: each test names the bug it catches. No open claims such as "never misses a fault".

## Not in this step

`transaction` rules; retry settings and retry libraries; layer permissions ("who can call whom"); `limit` and
`correction` rules; authorization in endpoint set-up code, gateways or configuration; the components scanner that
refuses a codebase with configuration values; the flow diagram; the code graph; rules on the component map.
