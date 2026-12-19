---
type: "Model"
id: "HarbourEvents.Data.Seat"
kind: "model"
role: "Entity"
codebase: "harbour_events"
description: "Entity Seat: 2 properties; table events.seat"
---

# `Seat` — Entity

[Summary](../summary.md) · [view](../view.html#m=Seat)

- Type: `HarbourEvents.Data.Seat` (class) at `Data/Entities.cs:28`
- Role: Entity — declared: an EF Core entity (id `role:Seat`)
- Entity stored in [`events.seat`](../../../data-stores/harbour_events/tables/events.seat.md) — declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:56; match exact

## Properties

| Property | Type | Required | Access | Default | Attributes | Column |
|---|---|---|---|---|---|---|
| `Id` | `long` | — | get set | — | — | `id` (inferred: same name ignoring case and underscores) |
| `Accessible` | `bool` | — | get set | — | — | `accessible` (inferred: same name ignoring case and underscores) |

## Exchanged

Not in a component signature: reached through another model's properties, or an entity.
