---
type: "Operation"
kind: "ontology-behaviour"
codebase: "harbour_events"
operation: "CateringManager.Repeat"
description: "How CateringManager.Repeat behaves: 4 integration rules, 0 rules and constraints in play"
---

# CateringManager.Repeat

[Summary](../summary.md) · [Component](../../../components/harbour_events/components/CateringManager.md)

`CateringManager.Repeat` reaches 2 component methods. When `CateringAccess.Find` returns a fault, `CateringManager.Repeat` throws `InvalidOperationException`. `CateringManager.Repeat` throws `InvalidOperationException` when `found.IsFault` is true. Then it does not call `CateringAccess.Save`. `CateringManager.Repeat` passes `found.Value! with { EventId = nextEventId }` to `CateringAccess.Save` as `order`. The caller calculates the value. When `CateringAccess.Save` returns a fault, `CateringManager.Repeat` ignores it and continues.

## Steps

- calls [`CateringAccess.Find`](../../../components/harbour_events/components/CateringAccess.md) at `Managers/CateringManager.cs:110` · `failure:CateringManager.Repeat->CateringAccess.Find@fault`
- throws when `found.IsFault` is true, at `Managers/CateringManager.cs:111` · `reject:CateringManager.Repeat#634ceb5c`
- calls [`CateringAccess.Save`](../../../components/harbour_events/components/CateringAccess.md) at `Managers/CateringManager.cs:115` · `derive:CateringManager.Repeat->CateringAccess.Save.order` · `failure:CateringManager.Repeat->CateringAccess.Save@fault`

## Rules triggering the behaviour

| Rule | Kind | Explanation | Where | Provenance | Depends on | Statement |
|---|---|---|---|---|---|---|
| `failure:CateringManager.Repeat->CateringAccess.Find@fault` | failure | When `CateringAccess.Find` returns a fault, `CateringManager.Repeat` throws `InvalidOperationException`. | `Managers/CateringManager.cs:111` (declared) | declared | — | — |
| `reject:CateringManager.Repeat#634ceb5c` | reject | `CateringManager.Repeat` throws `InvalidOperationException` when `found.IsFault` is true. Then it does not call `CateringAccess.Save`. | `Managers/CateringManager.cs:111` (declared) | declared | — | — |
| `derive:CateringManager.Repeat->CateringAccess.Save.order` | derive | `CateringManager.Repeat` passes `found.Value! with { EventId = nextEventId }` to `CateringAccess.Save` as `order`. The caller calculates the value. | `Managers/CateringManager.cs:115` (declared) | declared | — | — |
| `failure:CateringManager.Repeat->CateringAccess.Save@fault` | failure | When `CateringAccess.Save` returns a fault, `CateringManager.Repeat` ignores it and continues. | `Managers/CateringManager.cs:115` (declared) | declared | — | — |

## Rules in the DSL

```text
// failure:CateringManager.Repeat->CateringAccess.Find@fault
on CateringManager.Repeat
call CateringAccess.Find
  on fault:
    throw InvalidOperationException

// reject:CateringManager.Repeat#634ceb5c
on CateringManager.Repeat
require !found.IsFault else throw InvalidOperationException

// failure:CateringManager.Repeat->CateringAccess.Save@fault
on CateringManager.Repeat
call CateringAccess.Save
  on fault:
    ignore
```

Rules with no DSL text:

- `derive:CateringManager.Repeat->CateringAccess.Save.order` — `with` has no certain form in the DSL.

## Conditions and constraints

| Source | Condition or constraint | Where | Provenance |
|---|---|---|---|
| `reject:CateringManager.Repeat#634ceb5c` | `found.IsFault` | `Managers/CateringManager.cs:111` (declared) | declared |

## Invariants in play

No domain rule is in play.
