---
type: "Model"
id: "HarbourEvents.Data.Event"
kind: "model"
role: "Entity"
codebase: "harbour_events"
description: "Entity Event: 2 properties; table events.event"
---

# `Event` — Entity

[Summary](../summary.md) · [view](../view.html#m=Event)

- Type: `HarbourEvents.Data.Event` (class) at `Data/Entities.cs:25`
- Role: Entity — declared: an EF Core entity (id `role:Event`)
- Entity stored in [`events.event`](../../../data-stores/harbour_events/tables/events.event.md) — declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:41; match exact

## Properties

| Property | Type | Required | Access | Default | Attributes | Column |
|---|---|---|---|---|---|---|
| `Id` | `long` | — | get set | — | — | `id` (inferred: same name ignoring case and underscores) |
| `StatusCode` | `string` | — | get set | `""` | — | `status_code` (inferred: same name ignoring case and underscores) |

## Exchanged

Not in a component signature: reached through another model's properties, or an entity.
