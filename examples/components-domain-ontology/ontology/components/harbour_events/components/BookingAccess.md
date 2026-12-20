---
type: "Component"
id: "HarbourEvents.Access.BookingAccess"
kind: "component"
role: "ResourceAccess"
codebase: "harbour_events"
description: "ResourceAccess BookingAccess: operations, calls and links"
---

# `BookingAccess` — ResourceAccess

[Summary](../summary.md) · [view](../view.html#c=BookingAccess)

- Type: `HarbourEvents.Access.BookingAccess` (class) at `Access/BookingAccess.cs:17`
- Role: ResourceAccess — inferred: name ends in Access (id `role:BookingAccess`)
- Dependencies: `HarbourDbContext`

## Service contract

- `Task<BookingDto> Create(BookRequest request, object ticketType, decimal price)` — `IBookingAccess` · `Access/BookingAccess.cs:8` · declared · models [`BookRequest`](../models/BookRequest.md), [`BookingDto`](../models/BookingDto.md)
- `Task Cancel(long bookingId)` — `IBookingAccess` · `Access/BookingAccess.cs:9` · declared
- `Task AddToWaitlist(long eventId, long personId)` — `IBookingAccess` · `Access/BookingAccess.cs:10` · declared
- `Task AssignSeats(long bookingId, IReadOnlyList<long> seats)` — `IBookingAccess` · `Access/BookingAccess.cs:11` · declared
- `Task<IReadOnlyList<BookingLineDto>> Lines(long bookingId)` — `IBookingAccess` · `Access/BookingAccess.cs:12` · declared · models [`BookingLineDto`](../models/BookingLineDto.md)
- `Task<long> Holder(long bookingId)` — `IBookingAccess` · `Access/BookingAccess.cs:13` · declared
- `Task RecordCheckIn(long bookingId, long sessionId)` — `IBookingAccess` · `Access/BookingAccess.cs:14` · declared

## Calls out

None.

## Calls in

| From | To | Provenance | Allowed | At | Id |
|---|---|---|---|---|---|
| `BookingManager.Book` | `BookingAccess.Cancel` | declared: registered at Program.cs:16 | yes | `Managers/BookingManager.cs:44` | `call:BookingManager.Book->BookingAccess.Cancel` |
| `BookingManager.Book` | `BookingAccess.Create` | declared: registered at Program.cs:16 | yes | `Managers/BookingManager.cs:37` | `call:BookingManager.Book->BookingAccess.Create` |
| `BookingManager.Cancel` | `BookingAccess.Cancel` | declared: registered at Program.cs:16 | yes | `Managers/BookingManager.cs:55` | `call:BookingManager.Cancel->BookingAccess.Cancel` |
| `BookingManager.JoinWaitlist` | `BookingAccess.AddToWaitlist` | declared: registered at Program.cs:16 | yes | `Managers/BookingManager.cs:57` | `call:BookingManager.JoinWaitlist->BookingAccess.AddToWaitlist` |
| `CheckInManager.CheckIn` | `BookingAccess.Holder` | declared: registered at Program.cs:16 | yes | `Managers/CheckInManager.cs:23` | `call:CheckInManager.CheckIn->BookingAccess.Holder` |
| `CheckInManager.CheckIn` | `BookingAccess.RecordCheckIn` | declared: registered at Program.cs:16 | yes | `Managers/CheckInManager.cs:25` | `call:CheckInManager.CheckIn->BookingAccess.RecordCheckIn` |
| `InvoicingEngine.Compose` | `BookingAccess.Lines` | declared: registered at Program.cs:16 | yes | `Engines/InvoicingEngine.cs:27` | `call:InvoicingEngine.Compose->BookingAccess.Lines` |
| `SeatingEngine.Assign` | `BookingAccess.AssignSeats` | declared: registered at Program.cs:16 | yes | `Engines/SeatingEngine.cs:25` | `call:SeatingEngine.Assign->BookingAccess.AssignSeats` |

## Data

| Entity | Table | Methods | Provenance | At | Id |
|---|---|---|---|---|---|
| `Booking` | [`booking.booking`](../../../data-stores/harbour_events/tables/booking.booking.md) | Create, Cancel, Holder | declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:16; match exact | `Access/BookingAccess.cs:29` | `data:BookingAccess->Booking` |
| `BookingLine` | [`booking.booking_line`](../../../data-stores/harbour_events/tables/booking.booking_line.md) | Create, Lines | declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:21; match exact | `Access/BookingAccess.cs:30` | `data:BookingAccess->BookingLine` |
| `CheckIn` | [`booking.check_in`](../../../data-stores/harbour_events/tables/booking.check_in.md) | RecordCheckIn | declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:36; match exact | `Access/BookingAccess.cs:65` | `data:BookingAccess->CheckIn` |
| `SeatAssignment` | [`booking.seat_assignment`](../../../data-stores/harbour_events/tables/booking.seat_assignment.md) | AssignSeats | declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:31; match exact | `Access/BookingAccess.cs:52` | `data:BookingAccess->SeatAssignment` |
| `WaitlistEntry` | [`booking.waitlist_entry`](../../../data-stores/harbour_events/tables/booking.waitlist_entry.md) | AddToWaitlist | declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:26; match exact | `Access/BookingAccess.cs:44` | `data:BookingAccess->WaitlistEntry` |
