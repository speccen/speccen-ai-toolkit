---
type: "Component"
id: "HarbourEvents.Managers.CheckInManager"
kind: "component"
role: "Manager"
codebase: "harbour_events"
description: "Manager CheckInManager: operations, calls and links"
---

# `CheckInManager` — Manager

[Summary](../summary.md) · [view](../view.html#c=CheckInManager)

- Type: `HarbourEvents.Managers.CheckInManager` (class) at `Managers/CheckInManager.cs:10`
- Role: Manager — inferred: name ends in Manager (id `role:CheckInManager`)
- Dependencies: `IBookingAccess`, `IPersonAccess`

## Service contract

- `Task CheckIn(long bookingId, long sessionId)` — `ICheckInManager` · `Managers/CheckInManager.cs:7` · declared

## Operations

### CheckIn

`Managers/CheckInManager.cs:21`

- Signature: `Task CheckIn(long bookingId, long sessionId)`
- Contract: `ICheckInManager.CheckIn`
- Takes: —
- Returns: —
- Reaches: `BookingAccess.Holder`, `BookingAccess.RecordCheckIn`, `PersonAccess.Find`
- Tables: `booking.booking`, `booking.check_in`, `core.person`
- External APIs: none

## Calls out

| From | To | Provenance | Allowed | At | Id |
|---|---|---|---|---|---|
| `CheckInManager.CheckIn` | `BookingAccess.Holder` | declared: registered at Program.cs:16 | yes | `Managers/CheckInManager.cs:23` | `call:CheckInManager.CheckIn->BookingAccess.Holder` |
| `CheckInManager.CheckIn` | `BookingAccess.RecordCheckIn` | declared: registered at Program.cs:16 | yes | `Managers/CheckInManager.cs:25` | `call:CheckInManager.CheckIn->BookingAccess.RecordCheckIn` |
| `CheckInManager.CheckIn` | `PersonAccess.Find` | declared: registered at Program.cs:19 | yes | `Managers/CheckInManager.cs:24` | `call:CheckInManager.CheckIn->PersonAccess.Find` |

## Calls in

| From | To | Provenance | Allowed | At | Id |
|---|---|---|---|---|---|
| `BookingsController.CheckIn` | `CheckInManager.CheckIn` | declared: registered at Program.cs:13 | yes | `Clients/BookingsController.cs:27` | `call:BookingsController.CheckIn->CheckInManager.CheckIn` |
