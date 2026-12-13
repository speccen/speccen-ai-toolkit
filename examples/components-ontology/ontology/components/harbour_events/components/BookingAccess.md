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

- Type: `HarbourEvents.Access.BookingAccess` (class) at `Access/BookingAccess.cs:16`
- Role: ResourceAccess — inferred: name ends in Access (id `role:BookingAccess`)
- Dependencies: `HarbourDbContext`

## Calls out

None.

## Calls in

| From | To | Provenance | Allowed | At | Id |
|---|---|---|---|---|---|
| `BookingManager.Book` | `BookingAccess.Create` | declared: registered at Program.cs:16 | yes | `Managers/BookingManager.cs:35` | `call:BookingManager.Book->BookingAccess.Create` |
| `BookingManager.Cancel` | `BookingAccess.Cancel` | declared: registered at Program.cs:16 | yes | `Managers/BookingManager.cs:42` | `call:BookingManager.Cancel->BookingAccess.Cancel` |
| `BookingManager.JoinWaitlist` | `BookingAccess.AddToWaitlist` | declared: registered at Program.cs:16 | yes | `Managers/BookingManager.cs:44` | `call:BookingManager.JoinWaitlist->BookingAccess.AddToWaitlist` |
| `CheckInManager.CheckIn` | `BookingAccess.Holder` | declared: registered at Program.cs:16 | yes | `Managers/CheckInManager.cs:23` | `call:CheckInManager.CheckIn->BookingAccess.Holder` |
| `CheckInManager.CheckIn` | `BookingAccess.RecordCheckIn` | declared: registered at Program.cs:16 | yes | `Managers/CheckInManager.cs:25` | `call:CheckInManager.CheckIn->BookingAccess.RecordCheckIn` |
| `InvoicingEngine.Compose` | `BookingAccess.Lines` | declared: registered at Program.cs:16 | yes | `Engines/InvoicingEngine.cs:26` | `call:InvoicingEngine.Compose->BookingAccess.Lines` |
| `SeatingEngine.Assign` | `BookingAccess.AssignSeats` | declared: registered at Program.cs:16 | yes | `Engines/SeatingEngine.cs:25` | `call:SeatingEngine.Assign->BookingAccess.AssignSeats` |

## Data

| Entity | Table | Methods | Provenance | At | Id |
|---|---|---|---|---|---|
| `Booking` | [`booking.booking`](../../../data-stores/harbour_events/tables/booking.booking.md) | Create, Cancel, Holder | declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:16; match exact | `Access/BookingAccess.cs:28` | `data:BookingAccess->Booking` |
| `BookingLine` | [`booking.booking_line`](../../../data-stores/harbour_events/tables/booking.booking_line.md) | Create, Lines | declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:21; match exact | `Access/BookingAccess.cs:29` | `data:BookingAccess->BookingLine` |
| `CheckIn` | [`booking.check_in`](../../../data-stores/harbour_events/tables/booking.check_in.md) | RecordCheckIn | declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:36; match exact | `Access/BookingAccess.cs:63` | `data:BookingAccess->CheckIn` |
| `SeatAssignment` | [`booking.seat_assignment`](../../../data-stores/harbour_events/tables/booking.seat_assignment.md) | AssignSeats | declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:31; match exact | `Access/BookingAccess.cs:51` | `data:BookingAccess->SeatAssignment` |
| `WaitlistEntry` | [`booking.waitlist_entry`](../../../data-stores/harbour_events/tables/booking.waitlist_entry.md) | AddToWaitlist | declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:26; match exact | `Access/BookingAccess.cs:43` | `data:BookingAccess->WaitlistEntry` |
