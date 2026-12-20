---
type: "Model"
id: "HarbourEvents.Data.CheckIn"
kind: "model"
role: "Entity"
codebase: "harbour_events"
description: "Entity CheckIn: 3 properties; table booking.check_in"
---

# `CheckIn` — Entity

[Summary](../summary.md) · [view](../view.html#m=CheckIn)

- Type: `HarbourEvents.Data.CheckIn` (class) at `Data/Entities.cs:23`
- Role: Entity — declared: an EF Core entity (id `role:CheckIn`)
- Entity stored in [`booking.check_in`](../../../data-stores/harbour_events/tables/booking.check_in.md) — declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:36; match exact

## Properties

| Property | Type | Required | Access | Default | Attributes | Column |
|---|---|---|---|---|---|---|
| `Id` | `long` | — | get set | — | — | `id` (inferred: same name ignoring case and underscores) |
| `BookingId` | `long` | — | get set | — | — | `booking_id` (inferred: same name ignoring case and underscores) |
| `SessionId` | `long` | — | get set | — | — | `session_id` (inferred: same name ignoring case and underscores) |

## Exchanged

Not in a component signature: reached through another model's properties, or an entity.
