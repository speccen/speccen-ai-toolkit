---
type: "Model"
id: "HarbourEvents.Data.BookingLine"
kind: "model"
role: "Entity"
codebase: "harbour_events"
description: "Entity BookingLine: 5 properties; table booking.booking_line"
---

# `BookingLine` — Entity

[Summary](../summary.md) · [view](../view.html#m=BookingLine)

- Type: `HarbourEvents.Data.BookingLine` (class) at `Data/Entities.cs:18`
- Role: Entity — declared: an EF Core entity (id `role:BookingLine`)
- Entity stored in [`booking.booking_line`](../../../data-stores/harbour_events/tables/booking.booking_line.md) — declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:21; match exact
- Mapped from model [`BookingLineDto`](BookingLineDto.md) — inferred: name BookingLineDto without its suffix; 2 of 3 model properties shared (id `model:BookingLineDto->BookingLine`)
- Contains: [`Booking`](Booking.md)

## Properties

| Property | Type | Required | Access | Default | Attributes | Column |
|---|---|---|---|---|---|---|
| `Id` | `long` | — | get set | — | — | `id` (inferred: same name ignoring case and underscores) |
| `BookingId` | `long` | — | get set | — | — | `booking_id` (inferred: same name ignoring case and underscores) |
| `Booking` | `Booking?` | nullable | get set | — | — | — |
| `Quantity` | `int` | — | get set | — | — | `quantity` (inferred: same name ignoring case and underscores) |
| `UnitPrice` | `decimal` | — | get set | — | — | `unit_price` (inferred: same name ignoring case and underscores) |

## Exchanged

Not in a component signature: reached through another model's properties, or an entity.
