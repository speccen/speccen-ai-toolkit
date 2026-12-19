---
type: "Model"
id: "HarbourEvents.Data.TicketType"
kind: "model"
role: "Entity"
codebase: "harbour_events"
description: "Entity TicketType: 3 properties; table events.ticket_type"
---

# `TicketType` — Entity

[Summary](../summary.md) · [view](../view.html#m=TicketType)

- Type: `HarbourEvents.Data.TicketType` (class) at `Data/Entities.cs:27`
- Role: Entity — declared: an EF Core entity (id `role:TicketType`)
- Entity stored in [`events.ticket_type`](../../../data-stores/harbour_events/tables/events.ticket_type.md) — declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:51; match exact

## Properties

| Property | Type | Required | Access | Default | Attributes | Column |
|---|---|---|---|---|---|---|
| `Id` | `long` | — | get set | — | — | `id` (inferred: same name ignoring case and underscores) |
| `EventId` | `long` | — | get set | — | — | `event_id` (inferred: same name ignoring case and underscores) |
| `Price` | `decimal` | — | get set | — | — | `price` (inferred: same name ignoring case and underscores) |

## Exchanged

Not in a component signature: reached through another model's properties, or an entity.
