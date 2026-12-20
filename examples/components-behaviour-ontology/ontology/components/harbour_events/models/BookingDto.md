---
type: "Model"
id: "HarbourEvents.Contracts.BookingDto"
kind: "model"
role: "Contract"
codebase: "harbour_events"
description: "Contract BookingDto: 6 properties"
---

# `BookingDto` — Contract

[Summary](../summary.md) · [view](../view.html#m=BookingDto)

> A booking as the API returns it.

- Type: `HarbourEvents.Contracts.BookingDto` (class) at `Contracts/BookingContracts.cs:10`
- Role: Contract — inferred: name ends in Dto (id `role:BookingDto`)
- Maps to entity [`Booking`](Booking.md) — declared: AutoMapper CreateMap at Mapping/HarbourProfile.cs:11 (id `model:BookingDto->Booking`)
- Contains: [`BookingLineDto`](BookingLineDto.md), [`BookingStatus`](BookingStatus.md)

## Properties

| Property | Type | Required | Access | Default | Attributes |
|---|---|---|---|---|---|
| `Id` | `long` | — | get init | — | — |
| `Reference` | `string` | required | get init | — | `[Required]` `[MaxLength(20)]` `[JsonPropertyName("ref")]` |
| `Status` | `BookingStatus` | — | get init | `BookingStatus.Pending` | — |
| `BookedAt` | `DateTimeOffset` | — | get init | — | — |
| `Lines` | `List<BookingLineDto>` | — | get init | `new()` | — |
| `Total` | `decimal` | — | computed | — | — |

### Property notes

- `Reference` — The reference printed on the tickets.

## Exchanged

| Method | Direction |
|---|---|
| `BookingAccess.Create` | returns |
| `BookingManager.Book` | returns |
| `BookingsController.Post` | returns |
