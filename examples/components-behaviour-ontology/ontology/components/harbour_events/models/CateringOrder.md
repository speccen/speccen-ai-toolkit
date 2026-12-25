---
type: "Model"
id: "HarbourEvents.Contracts.CateringOrder"
kind: "model"
role: "Contract"
codebase: "harbour_events"
description: "Contract CateringOrder: 3 properties"
---

# `CateringOrder` — Contract

[Summary](../summary.md) · [view](../view.html#m=CateringOrder)

> A meal order for one event.

- Type: `HarbourEvents.Contracts.CateringOrder` (record) at `Contracts/CateringContracts.cs:4`
- Role: Contract — inferred: in folder Contracts/ (id `role:CateringOrder`)

## Properties

| Property | Type | Required | Access | Default | Attributes |
|---|---|---|---|---|---|
| `EventId` | `long` | required | get init | — | — |
| `Menu` | `string` | required | get init | — | — |
| `Persons` | `int` | required | get init | — | — |

## Exchanged

| Method | Direction |
|---|---|
| `CateringAccess.Find` | returns |
| `CateringAccess.Save` | takes |
| `CateringAccess.Save` | returns |
| `CateringManager.Order` | takes |
| `CateringManager.Order` | returns |
| `CateringManager.ChangeMenu` | returns |
