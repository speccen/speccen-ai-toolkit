---
type: "Model"
id: "HarbourEvents.Data.Booking"
kind: "model"
role: "Entity"
codebase: "harbour_events"
description: "Entity Booking: 7 properties; table booking.booking"
---

# `Booking` — Entity

[Summary](../summary.md) · [view](../view.html#m=Booking)

- Type: `HarbourEvents.Data.Booking` (class) at `Data/Entities.cs:7`
- Role: Entity — declared: an EF Core entity (id `role:Booking`)
- Entity stored in [`booking.booking`](../../../data-stores/harbour_events/tables/booking.booking.md) — declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:16; match exact
- Mapped from model [`BookingDto`](BookingDto.md) — declared: AutoMapper CreateMap at Mapping/HarbourProfile.cs:11 (id `model:BookingDto->Booking`)
- Contains: [`BookingLine`](BookingLine.md)

## Properties

| Property | Type | Required | Access | Default | Attributes | Column |
|---|---|---|---|---|---|---|
| `Id` | `long` | — | get set | — | — | `id` (inferred: same name ignoring case and underscores) |
| `EventId` | `long` | — | get set | — | — | `event_id` (inferred: same name ignoring case and underscores) |
| `PersonId` | `long` | — | get set | — | — | `person_id` (inferred: same name ignoring case and underscores) |
| `StatusCode` | `string` | — | get set | `""` | — | `status_code` (inferred: same name ignoring case and underscores) |
| `Reference` | `string` | — | get set | `""` | — | `reference` (inferred: same name ignoring case and underscores) |
| `BookedAt` | `DateTimeOffset` | — | get set | — | `[Column("booked_at")]` | `booked_at` (declared: [Column] attribute) |
| `Lines` | `List<BookingLine>` | — | get set | `new()` | — | — |

## Exchanged

Not in a component signature: reached through another model's properties, or an entity.
