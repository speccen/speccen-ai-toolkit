---
type: "Component"
id: "HarbourEvents.Managers.BookingManager"
kind: "component"
role: "Manager"
codebase: "harbour_events"
description: "Manager BookingManager: operations, calls and links"
---

# `BookingManager` — Manager

[Summary](../summary.md) · [view](../view.html#c=BookingManager)

- Type: `HarbourEvents.Managers.BookingManager` (class) at `Managers/BookingManager.cs:15`
- Role: Manager — inferred: name ends in Manager (id `role:BookingManager`)
- Dependencies: `IBillingManager`, `IBookingAccess`, `IEventAccess`, `IPricingEngine`, `ISeatingEngine`

## Service contract

- `Task<BookingDto> Book(BookRequest request)` — `IBookingManager` · `Managers/BookingManager.cs:9` · declared · models [`BookRequest`](../models/BookRequest.md), [`BookingDto`](../models/BookingDto.md)
- `Task Cancel(long bookingId)` — `IBookingManager` · `Managers/BookingManager.cs:10` · declared
- `Task JoinWaitlist(long eventId, long personId)` — `IBookingManager` · `Managers/BookingManager.cs:11` · declared

## Operations

### Book

`Managers/BookingManager.cs:32`

- Signature: `Task<BookingDto> Book(BookRequest request)`
- Contract: `IBookingManager.Book`
- Takes: [`BookRequest`](../models/BookRequest.md)
- Returns: [`BookingDto`](../models/BookingDto.md)
- Reaches: `BillingAccess.CreateInvoice`, `BillingManager.Invoice`, `BookingAccess.AssignSeats`, `BookingAccess.Cancel`, `BookingAccess.Create`, `BookingAccess.Lines`, `ClockUtility.Today`, `EventAccess.CheapestTicketType`, `EventAccess.FreeSeats`, `InvoicingEngine.Compose`, `MailAccess.SendInvoice`, `PricingEngine.Price`, `SeatingEngine.Assign`
- Tables: `billing.invoice`, `billing.invoice_line`, `booking.booking`, `booking.booking_line`, `booking.seat_assignment`, `core.Speakers`, `events.seat`, `events.ticket_type`
- External APIs: `MailAccess`

### Cancel

`Managers/BookingManager.cs:55`

- Signature: `Task Cancel(long bookingId)`
- Contract: `IBookingManager.Cancel`
- Takes: —
- Returns: —
- Reaches: `BookingAccess.Cancel`
- Tables: `booking.booking`
- External APIs: none

### JoinWaitlist

`Managers/BookingManager.cs:57`

- Signature: `Task JoinWaitlist(long eventId, long personId)`
- Contract: `IBookingManager.JoinWaitlist`
- Takes: —
- Returns: —
- Reaches: `BookingAccess.AddToWaitlist`
- Tables: `booking.waitlist_entry`
- External APIs: none

## Calls out

| From | To | Provenance | Allowed | At | Id |
|---|---|---|---|---|---|
| `BookingManager.Book` | `BillingManager.Invoice` | declared: registered at Program.cs:12 | **no** | `Managers/BookingManager.cs:50` | `call:BookingManager.Book->BillingManager.Invoice` |
| `BookingManager.Book` | `BookingAccess.Cancel` | declared: registered at Program.cs:16 | yes | `Managers/BookingManager.cs:44` | `call:BookingManager.Book->BookingAccess.Cancel` |
| `BookingManager.Book` | `BookingAccess.Create` | declared: registered at Program.cs:16 | yes | `Managers/BookingManager.cs:37` | `call:BookingManager.Book->BookingAccess.Create` |
| `BookingManager.Book` | `EventAccess.CheapestTicketType` | declared: registered at Program.cs:17 | yes | `Managers/BookingManager.cs:35` | `call:BookingManager.Book->EventAccess.CheapestTicketType` |
| `BookingManager.Book` | `PricingEngine.Price` | declared: registered at Program.cs:14 | yes | `Managers/BookingManager.cs:36` | `call:BookingManager.Book->PricingEngine.Price` |
| `BookingManager.Book` | `SeatingEngine.Assign` | inferred: only implementer of ISeatingEngine (not registered) | yes | `Managers/BookingManager.cs:40` | `call:BookingManager.Book->SeatingEngine.Assign` |
| `BookingManager.Cancel` | `BookingAccess.Cancel` | declared: registered at Program.cs:16 | yes | `Managers/BookingManager.cs:55` | `call:BookingManager.Cancel->BookingAccess.Cancel` |
| `BookingManager.JoinWaitlist` | `BookingAccess.AddToWaitlist` | declared: registered at Program.cs:16 | yes | `Managers/BookingManager.cs:57` | `call:BookingManager.JoinWaitlist->BookingAccess.AddToWaitlist` |

## Calls in

| From | To | Provenance | Allowed | At | Id |
|---|---|---|---|---|---|
| `BookingsController.Delete` | `BookingManager.Cancel` | declared: registered at Program.cs:10 | yes | `Clients/BookingsController.cs:24` | `call:BookingsController.Delete->BookingManager.Cancel` |
| `BookingsController.Post` | `BookingManager.Book` | declared: registered at Program.cs:10 | yes | `Clients/BookingsController.cs:21` | `call:BookingsController.Post->BookingManager.Book` |
