---
type: "Model"
id: "HarbourEvents.Contracts.SessionSummaryDto"
kind: "model"
role: "Contract"
codebase: "harbour_events"
description: "Contract SessionSummaryDto: 4 properties"
---

# `SessionSummaryDto` — Contract

[Summary](../summary.md) · [view](../view.html#m=SessionSummaryDto)

> One upcoming session, as listed on the public schedule.

- Type: `HarbourEvents.Contracts.SessionSummaryDto` (record) at `Contracts/EventContracts.cs:4`
- Role: Contract — inferred: name ends in Dto (id `role:SessionSummaryDto`)

## Properties

| Property | Type | Required | Access | Default | Attributes |
|---|---|---|---|---|---|
| `Id` | `long` | required | get init | — | — |
| `Title` | `string` | required | get init | — | — |
| `StartsAt` | `DateTimeOffset` | required | get init | — | — |
| `Location` | `string?` | required | get init | — | — |

## Exchanged

| Method | Direction |
|---|---|
| `EventAccess.SessionsAfter` | returns |
| `EventManager.ListUpcoming` | returns |
| `EventsController.Upcoming` | returns |
