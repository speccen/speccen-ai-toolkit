---
type: "Model"
id: "HarbourEvents.Contracts.Outcome"
kind: "model"
role: "Contract"
codebase: "harbour_events"
description: "Contract Outcome: 3 properties"
---

# `Outcome` — Contract

[Summary](../summary.md) · [view](../view.html#m=Outcome)

> A value, or the fault that says why there is none.

- Type: `HarbourEvents.Contracts.Outcome` (record<T>) at `Contracts/CateringContracts.cs:13`
- Role: Contract — inferred: in folder Contracts/ (id `role:Outcome`)
- Contains: [`CateringFault`](CateringFault.md)

## Properties

| Property | Type | Required | Access | Default | Attributes |
|---|---|---|---|---|---|
| `Value` | `T?` | required | get init | — | — |
| `Fault` | `CateringFault?` | required | get init | — | — |
| `IsFault` | `bool` | — | computed | — | — |

## Exchanged

| Method | Direction |
|---|---|
| `CateringAccess.Find` | returns |
| `CateringAccess.Save` | returns |
| `CateringManager.Order` | returns |
| `CateringManager.ChangeMenu` | returns |
