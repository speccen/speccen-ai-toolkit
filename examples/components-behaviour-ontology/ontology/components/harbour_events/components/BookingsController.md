---
type: "Component"
id: "HarbourEvents.Clients.BookingsController"
kind: "component"
role: "ClientApi"
codebase: "harbour_events"
description: "ClientApi BookingsController: operations, calls and links"
---

# `BookingsController` — ClientApi

[Summary](../summary.md) · [view](../view.html#c=BookingsController)

- Type: `HarbourEvents.Clients.BookingsController` (class) at `Clients/BookingsController.cs:9`
- Role: ClientApi — inferred: name ends in Controller (id `role:BookingsController`)
- Dependencies: `IBookingManager`, `ICheckInManager`

## Service contract

Inferred: no codebase interface: public methods.

- `Task<BookingDto> Post(BookRequest request)` — no interface · `Clients/BookingsController.cs:21` · inferred · models [`BookRequest`](../models/BookRequest.md), [`BookingDto`](../models/BookingDto.md)
- `Task Delete(long id)` — no interface · `Clients/BookingsController.cs:24` · inferred
- `Task CheckIn(long id, long sessionId)` — no interface · `Clients/BookingsController.cs:27` · inferred

## Calls out

| From | To | Provenance | Allowed | At | Id |
|---|---|---|---|---|---|
| `BookingsController.CheckIn` | `CheckInManager.CheckIn` | declared: registered at Program.cs:13 | yes | `Clients/BookingsController.cs:27` | `call:BookingsController.CheckIn->CheckInManager.CheckIn` |
| `BookingsController.Delete` | `BookingManager.Cancel` | declared: registered at Program.cs:10 | yes | `Clients/BookingsController.cs:24` | `call:BookingsController.Delete->BookingManager.Cancel` |
| `BookingsController.Post` | `BookingManager.Book` | declared: registered at Program.cs:10 | yes | `Clients/BookingsController.cs:21` | `call:BookingsController.Post->BookingManager.Book` |

## Calls in

None.
