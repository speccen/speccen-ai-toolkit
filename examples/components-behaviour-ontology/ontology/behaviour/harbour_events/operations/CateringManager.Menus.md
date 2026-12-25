---
type: "Operation"
kind: "ontology-behaviour"
codebase: "harbour_events"
operation: "CateringManager.Menus"
description: "How CateringManager.Menus behaves: 1 integration rules, 0 rules and constraints in play"
---

# CateringManager.Menus

[Summary](../summary.md) · [Component](../../../components/harbour_events/components/CateringManager.md)

`CateringManager.Menus` reaches 1 component method. Each caller can use `CateringManager.Menus`, also without a sign-in.

## Steps

- calls [`CateringAccess.Menus`](../../../components/harbour_events/components/CateringAccess.md) at `Managers/CateringManager.cs:74`

## Rules triggering the behaviour

| Rule | Kind | Explanation | Where | Provenance | Depends on | Statement |
|---|---|---|---|---|---|---|
| `permission:CateringManager.Menus` | permission | Each caller can use `CateringManager.Menus`, also without a sign-in. | `Managers/CateringManager.cs:10` (declared) | declared | — | — |

## Rules in the DSL

```text
// permission:CateringManager.Menus
allow Anyone -> CateringManager.Menus
```

## Conditions and constraints

None recorded.

## Invariants in play

No domain rule is in play.
