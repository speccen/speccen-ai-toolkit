---
type: "Operation"
kind: "ontology-behaviour"
codebase: "harbour_events"
operation: "CateringManager.Order"
description: "How CateringManager.Order behaves: 4 integration rules, 0 rules and constraints in play"
---

# CateringManager.Order

[Summary](../summary.md) · [Component](../../../components/harbour_events/components/CateringManager.md)

`CateringManager.Order` reaches 2 component methods. When `CateringAccess.Save` returns a fault, `CateringManager.Order` returns it to its caller. `CateringManager.Order` returns early when `saved.IsFault` is true. Then it does not call `MailAccess.SendCateringNotice`. When `MailAccess.SendCateringNotice` throws `HttpRequestException`, `CateringManager.Order` ignores it and continues. `CateringManager.Order` runs only when `user.IsAuthenticated` is true. If not, the caller gets `NotAuthorized`.

## Steps

- calls [`CateringAccess.Save`](../../../components/harbour_events/components/CateringAccess.md) at `Managers/CateringManager.cs:78` · `failure:CateringManager.Order->CateringAccess.Save@fault`
- returns when `saved.IsFault` is true, at `Managers/CateringManager.cs:79` · `reject:CateringManager.Order#8ed6cac6`
- calls [`MailAccess.SendCateringNotice`](../../../components/harbour_events/components/MailAccess.md) at `Managers/CateringManager.cs:84` · `failure:CateringManager.Order->MailAccess.SendCateringNotice@exception#91fe0980`

## Rules triggering the behaviour

| Rule | Kind | Explanation | Where | Provenance | Depends on | Statement |
|---|---|---|---|---|---|---|
| `failure:CateringManager.Order->CateringAccess.Save@fault` | failure | When `CateringAccess.Save` returns a fault, `CateringManager.Order` returns it to its caller. | `Managers/CateringManager.cs:79` (declared) | declared | — | — |
| `reject:CateringManager.Order#8ed6cac6` | reject | `CateringManager.Order` returns early when `saved.IsFault` is true. Then it does not call `MailAccess.SendCateringNotice`. | `Managers/CateringManager.cs:79` (declared) | declared | — | — |
| `failure:CateringManager.Order->MailAccess.SendCateringNotice@exception#91fe0980` | failure | When `MailAccess.SendCateringNotice` throws `HttpRequestException`, `CateringManager.Order` ignores it and continues. | `Managers/CateringManager.cs:86` (declared) | declared | — | — |
| `permission:CateringManager.Order#64dc0941` | permission | `CateringManager.Order` runs only when `user.IsAuthenticated` is true. If not, the caller gets `NotAuthorized`. | `Managers/CateringManager.cs:13` (declared) | declared | — | — |

## Rules in the DSL

```text
// failure:CateringManager.Order->CateringAccess.Save@fault
on CateringManager.Order
call CateringAccess.Save
  on fault:
    return fault

// reject:CateringManager.Order#8ed6cac6
on CateringManager.Order
require !saved.IsFault else return saved.Fault

// failure:CateringManager.Order->MailAccess.SendCateringNotice@exception#91fe0980
on CateringManager.Order
call MailAccess.SendCateringNotice
  on exception HttpRequestException:
    ignore

// permission:CateringManager.Order#64dc0941
on CateringManager.Order
require user.IsAuthenticated else NotAuthorized
```

## Conditions and constraints

| Source | Condition or constraint | Where | Provenance |
|---|---|---|---|
| `reject:CateringManager.Order#8ed6cac6` | `saved.IsFault` | `Managers/CateringManager.cs:79` (declared) | declared |
| `permission:CateringManager.Order#64dc0941` | `user.IsAuthenticated` | `Managers/CateringManager.cs:13` (declared) | declared |

## Invariants in play

No domain rule is in play.
