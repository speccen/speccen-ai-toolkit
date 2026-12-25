---
type: "Operation"
kind: "ontology-behaviour"
codebase: "harbour_events"
operation: "CateringManager.ChangeMenu"
description: "How CateringManager.ChangeMenu behaves: 5 integration rules, 0 rules and constraints in play"
---

# CateringManager.ChangeMenu

[Summary](../summary.md) · [Component](../../../components/harbour_events/components/CateringManager.md)

`CateringManager.ChangeMenu` reaches 2 component methods. When `CateringAccess.Find` returns a fault, `CateringManager.ChangeMenu` returns it to its caller. `CateringManager.ChangeMenu` returns early when `found.IsFault` is true. Then it does not call `CateringAccess.Save`. `CateringManager.ChangeMenu` passes `found.Value! with { Menu = menu }` to `CateringAccess.Save` as `order`. The caller calculates the value. When `CateringAccess.Save` returns a fault, `CateringManager.ChangeMenu` returns `CateringFault.MenuNotAvailable`. `CateringManager.ChangeMenu` runs only when `user.Role == "Planner"` is true. If not, the caller gets `NotAuthorized`.

## Steps

- calls [`CateringAccess.Find`](../../../components/harbour_events/components/CateringAccess.md) at `Managers/CateringManager.cs:97` · `failure:CateringManager.ChangeMenu->CateringAccess.Find@fault`
- returns when `found.IsFault` is true, at `Managers/CateringManager.cs:98` · `reject:CateringManager.ChangeMenu#634ceb5c`
- calls [`CateringAccess.Save`](../../../components/harbour_events/components/CateringAccess.md) at `Managers/CateringManager.cs:101` · `derive:CateringManager.ChangeMenu->CateringAccess.Save.order` · `failure:CateringManager.ChangeMenu->CateringAccess.Save@fault`

## Rules triggering the behaviour

| Rule | Kind | Explanation | Where | Provenance | Depends on | Statement |
|---|---|---|---|---|---|---|
| `failure:CateringManager.ChangeMenu->CateringAccess.Find@fault` | failure | When `CateringAccess.Find` returns a fault, `CateringManager.ChangeMenu` returns it to its caller. | `Managers/CateringManager.cs:98` (declared) | declared | — | — |
| `reject:CateringManager.ChangeMenu#634ceb5c` | reject | `CateringManager.ChangeMenu` returns early when `found.IsFault` is true. Then it does not call `CateringAccess.Save`. | `Managers/CateringManager.cs:98` (declared) | declared | — | — |
| `derive:CateringManager.ChangeMenu->CateringAccess.Save.order` | derive | `CateringManager.ChangeMenu` passes `found.Value! with { Menu = menu }` to `CateringAccess.Save` as `order`. The caller calculates the value. | `Managers/CateringManager.cs:101` (declared) | declared | — | — |
| `failure:CateringManager.ChangeMenu->CateringAccess.Save@fault` | failure | When `CateringAccess.Save` returns a fault, `CateringManager.ChangeMenu` returns `CateringFault.MenuNotAvailable`. | `Managers/CateringManager.cs:102` (declared) | declared | — | — |
| `permission:CateringManager.ChangeMenu#97610c68` | permission | `CateringManager.ChangeMenu` runs only when `user.Role == "Planner"` is true. If not, the caller gets `NotAuthorized`. | `Managers/CateringManager.cs:16` (declared) | declared | — | — |

## Rules in the DSL

```text
// failure:CateringManager.ChangeMenu->CateringAccess.Find@fault
on CateringManager.ChangeMenu
call CateringAccess.Find
  on fault:
    return fault

// reject:CateringManager.ChangeMenu#634ceb5c
on CateringManager.ChangeMenu
require !found.IsFault else return found.Fault

// failure:CateringManager.ChangeMenu->CateringAccess.Save@fault
on CateringManager.ChangeMenu
call CateringAccess.Save
  on fault:
    return CateringFault.MenuNotAvailable

// permission:CateringManager.ChangeMenu#97610c68
on CateringManager.ChangeMenu
require user.Role == "Planner" else NotAuthorized
```

Rules with no DSL text:

- `derive:CateringManager.ChangeMenu->CateringAccess.Save.order` — `with` has no certain form in the DSL.

## Conditions and constraints

| Source | Condition or constraint | Where | Provenance |
|---|---|---|---|
| `reject:CateringManager.ChangeMenu#634ceb5c` | `found.IsFault` | `Managers/CateringManager.cs:98` (declared) | declared |
| `permission:CateringManager.ChangeMenu#97610c68` | `user.Role == "Planner"` | `Managers/CateringManager.cs:16` (declared) | declared |

## Invariants in play

No domain rule is in play.
