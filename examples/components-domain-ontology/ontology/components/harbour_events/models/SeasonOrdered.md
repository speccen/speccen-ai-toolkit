---
type: "Model"
id: "HarbourEvents.Managers.SeasonOrdered"
kind: "model"
role: "unclassified"
codebase: "harbour_events"
description: "unclassified SeasonOrdered: 1 properties"
---

# `SeasonOrdered` — unclassified

[Summary](../summary.md) · [view](../view.html#m=SeasonOrdered)

> The meals of a season are ordered.

- Type: `HarbourEvents.Managers.SeasonOrdered` (record) at `Managers/CateringManager.cs:27`
- Role: unclassified — —: no model role rule matches (id `role:SeasonOrdered`)
- Base types: `INotification`

## Properties

| Property | Type | Required | Access | Default | Attributes |
|---|---|---|---|---|---|
| `EventId` | `long` | required | get init | — | — |

## Exchanged

| Method | Direction |
|---|---|
| `SeasonOrderedHandler.Handle` | takes |
