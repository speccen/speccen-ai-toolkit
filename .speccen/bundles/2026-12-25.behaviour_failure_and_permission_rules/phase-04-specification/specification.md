---
type: Phase
phase: "04 — Specification"
status: COMPLETE
description: The complete specification — failure and permission rules in the behaviour layer, 9 requirements
---

<a id="phase-top"></a>
# Behaviour failure and permission rules — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---


Assembled from the phase files of this bundle (Phases 01–04). The phase files are the source. The full page is [specification.html](./specification.html).

## What is being built

The behaviour layer describes how components call each other. This change adds two kinds of rule to it. A `failure` rule says what a caller does when a call fails. A `permission` rule says who can call an operation. The layer also lists two facts for a person: a fault that nobody looks at, and an operation without authorization between operations that have it.

## What already exists

| Part | Today |
|---|---|
| Rule model and DSL | both kinds have an id, an STE sentence and a DSL text; no scanner makes them |
| Behaviour scan | finds five other kinds; misses calls written with `this.` |
| `catch` blocks without a component call | one line under "Needs attention", no rule |

## Decisions and constraints

| Decision | Status | What it says |
|---|---|---|
| `fault_result_types` | PENDING | A return type holds a fault when its declaration has a known member, or when the code tests one on it |
| `failure_rules_from_certain_forms` | PENDING | A failure rule comes only from a closed list of code forms; a second way to handle the same call gets a hash of the handling |
| `authorization_attributes_as_permission` | PENDING | Authorize states user.IsAuthenticated or a role test with the outcome NotAuthorized; AllowAnonymous is allow Anyone; a policy has a gap |

Eleven standing decisions also apply. None is crossed ([fence records](../decisions.md#fr-1)).

## How it will be built

1. Tests that fail first.
2. Scanner facts, with the correction for `this.`.
3. Rules and texts.
4. Pages, sample and documents.

```
        ┌───────────────────────────────┐
        │ component call, joined to its │
        │ call record                   │
        └───────────────┬───────────────┘
                        ▼
          ┌──────────────────────────┐ no
          │ return type holds a fault?├─────► no fault rule
          └─────────────┬────────────┘
                    yes ▼
   ┌──────────────┬─────┴────────┬───────────────────┐
   │ statement    │ returned, or │ tested, then      │ other use
   │ of its own   │ tested and   │ another value or  │
   ▼              ▼ returned     ▼ exception         ▼
 ignore +       return         translate          no rule, one line
 one line                                         "cannot tell"

        ┌───────────────────────────────┐
        │ catch block around the call   │
        └───────────────┬───────────────┘
                        ▼
         calls a component? ── yes ──► sequence (as today)
                        │ no
                        ▼
         only log calls and a throw? ── no ──► no rule
                        │ yes
                        ▼
         ignore · return · translate

        ┌───────────────────────────────┐
        │ operation and its contract    │
        └───────────────┬───────────────┘
                        ▼
         AllowAnonymous? ── yes ──► allow Anyone
                        │ no
                        ▼
         Authorize? ── yes ──► permission rule for each attribute
                        │ no
                        ▼
         another member has one? ── yes ──► one line "needs attention"
```

## Requirements & acceptance scenarios

### Requirement R-1: An ignored fault is a rule and is listed
The system SHALL make a `failure` rule with `does: ignore`, and a line under "Needs attention" with the `file:line`, for a component call that is a statement of its own and whose return type holds a fault.

#### Scenario: the save is not looked at
- WHEN `await _orders.Save(order);` and `Save` returns `Task<Outcome<Order>>`
- THEN the rule `failure:<From>-><To>@fault` has `does: ignore`, its DSL text ends with `on fault:` and `ignore`, and the list names the call and its line

#### Scenario: a call that returns no fault type
- WHEN `await _mail.Send(id);` and `Send` returns `Task`
- THEN there is no failure rule and no line

#### Scenario: overloads with different results
- WHEN `Save(Order)` returns `Task<Outcome<Order>>`, `Save(Order, bool)` returns `Task`, and the code calls `await _orders.Save(order, true);`
- THEN there is no failure rule and no line; when the number of arguments fits both kinds of overload, there is no rule and one line says that the scan cannot tell

### Requirement R-2: A returned or translated fault is a rule
The system SHALL make a `failure` rule with `return` or `translate` for a fault that the caller returns, or that it replaces with another value or exception.

#### Scenario: return
- WHEN `if (saved.IsFault) return saved.Fault;`, or `return await _orders.Save(order);`
- THEN the rule has `does: return`

#### Scenario: translate
- WHEN `if (saved.IsFault) return OrderFault.Closed;` or `throw new OrderClosedException();`
- THEN the rule has `does: translate` with that value or exception

### Requirement R-3: A handled exception is a rule
The system SHALL make a `failure` rule for each protected component call of a `catch` block that has only log calls and an optional `throw`.

#### Scenario: ignore, again, other
- WHEN an empty block; a block with a log call and `throw;`; a block with `throw new X(…)`
- THEN `does` is `ignore`, `return` and `translate`

#### Scenario: the block calls a component
- WHEN `catch (PaymentFailedException) { await _orders.Cancel(id); throw; }`
- THEN it stays a `sequence` rule and gives no failure rule

#### Scenario: the block does something else
- WHEN `catch (Exception) { failed = true; }`
- THEN there is no failure rule

### Requirement R-4: An authorization attribute is a permission rule
The system SHALL make a `permission` rule for an operation from `[Authorize]` and `[AllowAnonymous]` on its method, its contract member, its class or its interface.

#### Scenario: authorized
- WHEN `[Authorize]` on the contract member
- THEN the DSL text is `require user.IsAuthenticated else NotAuthorized`

#### Scenario: roles and policy
- WHEN `Roles = "Clerk,Admin"`; `Policy = "Finance"`
- THEN the text tests the two roles; the policy rule has a `dsl_gap`

#### Scenario: anonymous
- WHEN `[AllowAnonymous]`
- THEN the text is `allow Anyone -> <operation>`

### Requirement R-5: A missing authorization is listed
The system SHALL list an operation without an authorization attribute when another operation of its contract has one, with its `file:line` and the count.

#### Scenario: one of three
- WHEN two members have `[Authorize]`, one has nothing
- THEN one line names that operation, its line, the contract and "2 of 3"

#### Scenario: nobody has one, or it is anonymous
- WHEN no member has the attribute; or the member has `[AllowAnonymous]`
- THEN there is no line

#### Scenario: two implementations of one contract
- WHEN two components have the same contract, and only one of them has the attribute on an operation
- THEN the operation of the other component is listed, with the count of that component

### Requirement R-6: An uncertain use is named, not judged
The system SHALL make no failure rule when a result that can hold a fault is used in a form outside the closed list, and list the call as not certain.

#### Scenario: stored or passed on
- WHEN `_last = await _orders.Save(order);`, a compound condition, or a variable that is only passed on
- THEN there is no failure rule, no "does not look at the result" line, and one line that says the scan cannot tell

### Requirement R-7: Calls written with `this.` count
The system SHALL find a component call written as `this.<field>.<Member>(…)` as it finds one without `this.`.

#### Scenario: the same method, two styles
- WHEN `_orders.Save(order)` and `this._orders.Save(order)`
- THEN both give the same rules

### Requirement R-8: The pages show the two kinds
The system SHALL show the two kinds in `view.html`, the summary, the operation pages and the index: STE and DSL columns, a colour, a count and a legend.

#### Scenario: the view
- WHEN a model with both kinds
- THEN the view has a section, a legend entry and a count for each; `behaviour.json` has the counts

### Requirement R-9: The sample shows each case and nothing else changes
The system SHALL show one example of each case in the sample, and keep every rule id that existed before.

#### Scenario: the sample
- WHEN the sample is built again
- THEN it holds the seven cases of the brief; each earlier rule id is still there with the same DSL text

## Not covered

See the [test plan](./phase.md#not-covered).
