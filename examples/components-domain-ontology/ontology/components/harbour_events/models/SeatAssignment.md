---
type: "Model"
id: "HarbourEvents.Data.SeatAssignment"
kind: "model"
role: "Entity"
codebase: "harbour_events"
description: "Entity SeatAssignment: 2 properties; table booking.seat_assignment"
---

# `SeatAssignment` — Entity

[Summary](../summary.md) · [view](../view.html#m=SeatAssignment)

- Type: `HarbourEvents.Data.SeatAssignment` (class) at `Data/Entities.cs:20`
- Role: Entity — declared: an EF Core entity (id `role:SeatAssignment`)
- Entity stored in [`booking.seat_assignment`](../../../data-stores/harbour_events/tables/booking.seat_assignment.md) — declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:31; match exact

## Properties

| Property | Type | Required | Access | Default | Attributes | Column |
|---|---|---|---|---|---|---|
| `BookingLineId` | `long` | — | get set | — | — | `booking_line_id` (inferred: same name ignoring case and underscores) |
| `SeatId` | `long` | — | get set | — | — | `seat_id` (inferred: same name ignoring case and underscores) |

## Exchanged

Not in a component signature: reached through another model's properties, or an entity.
