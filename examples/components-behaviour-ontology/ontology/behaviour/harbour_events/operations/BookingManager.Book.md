---
type: "Operation"
kind: "ontology-behaviour"
codebase: "harbour_events"
operation: "BookingManager.Book"
description: "How BookingManager.Book behaves: 11 integration rules, 32 rules and constraints in play"
---

# BookingManager.Book

[Summary](../summary.md) · [Component](../../../components/harbour_events/components/BookingManager.md)

`BookingManager.Book` reaches 13 component methods. It sets `Booking.StatusCode` to `cancelled`. `BookingManager.Book` throws `ArgumentException` when `request.Quantity > 10` is true. Then the 6 later component calls do not happen. `BookingManager.Book` passes `ticketType` to `PricingEngine.Price` as `ticketType`. The value comes from `EventAccess.CheapestTicketType`. `BookingManager.Book` passes `price` to `BookingAccess.Create` as `price`. The value comes from `PricingEngine.Price`. `BookingManager.Book` passes `ticketType` to `BookingAccess.Create` as `ticketType`. The value comes from `EventAccess.CheapestTicketType`. `SeatingEngine.Assign` passes `seats` to `BookingAccess.AssignSeats` as `seats`. The value comes from `EventAccess.FreeSeats`. When `NoSeatsLeftException` occurs in `SeatingEngine.Assign`, `BookingManager.Book` calls `BookingAccess.Cancel`. Then it throws the error again. `BookingManager.Book` calls `BillingManager.Invoice` only when `price > 0` is true. `InvoicingEngine.Compose` passes `_clock.Today()` to `BillingAccess.CreateInvoice` as `issuedOn`. The caller calculates the value. `InvoicingEngine.Compose` passes `lines` to `BillingAccess.CreateInvoice` as `lines`. The value comes from `BookingAccess.Lines`. `BillingManager.Invoice` passes `invoice` to `MailAccess.SendInvoice` as `invoice`. The value comes from `InvoicingEngine.Compose`. `BookRequest.Quantity` has the attribute `[Range(1, 10)]`. Model binding can reject a request that breaks it. It reaches the tables `billing.invoice`, `billing.invoice_line`, `booking.booking`, `booking.booking_line`, `booking.seat_assignment`, `core.Speakers`, `events.seat` and `events.ticket_type`. 12 domain rules and 20 data-store constraints are in play.

## Steps

- throws when `request.Quantity > 10` is true, at `Managers/BookingManager.cs:34` · `reject:BookingManager.Book#7f171a30`
- calls [`EventAccess.CheapestTicketType`](../../../components/harbour_events/components/EventAccess.md) at `Managers/BookingManager.cs:35`
- calls [`PricingEngine.Price`](../../../components/harbour_events/components/PricingEngine.md) at `Managers/BookingManager.cs:36` · `derive:BookingManager.Book->PricingEngine.Price.ticketType`
- calls [`BookingAccess.Create`](../../../components/harbour_events/components/BookingAccess.md) at `Managers/BookingManager.cs:37` · `derive:BookingManager.Book->BookingAccess.Create.price` · `derive:BookingManager.Book->BookingAccess.Create.ticketType`
- calls [`SeatingEngine.Assign`](../../../components/harbour_events/components/SeatingEngine.md) at `Managers/BookingManager.cs:40`
  - calls [`EventAccess.FreeSeats`](../../../components/harbour_events/components/EventAccess.md) at `Engines/SeatingEngine.cs:24`
  - calls [`BookingAccess.AssignSeats`](../../../components/harbour_events/components/BookingAccess.md) at `Engines/SeatingEngine.cs:25` · `derive:SeatingEngine.Assign->BookingAccess.AssignSeats.seats`
- calls [`BookingAccess.Cancel`](../../../components/harbour_events/components/BookingAccess.md) at `Managers/BookingManager.cs:44` · `sequence:BookingManager.Book@catch#93feee0a`
  - sets `Booking.StatusCode` to `cancelled` — [`transition:Booking.StatusCode->cancelled@BookingAccess.Cancel`](../../../domain/harbour_events/entities/Booking.md#r=transition%3ABooking.StatusCode-%3Ecancelled%40BookingAccess.Cancel) (declared)
- calls [`BillingManager.Invoice`](../../../components/harbour_events/components/BillingManager.md) at `Managers/BookingManager.cs:50` · `gate:BookingManager.Book->BillingManager.Invoice#2425a422`
  - calls [`InvoicingEngine.Compose`](../../../components/harbour_events/components/InvoicingEngine.md) at `Managers/BillingManager.cs:31`
    - calls [`BookingAccess.Lines`](../../../components/harbour_events/components/BookingAccess.md) at `Engines/InvoicingEngine.cs:27`
    - calls [`BillingAccess.CreateInvoice`](../../../components/harbour_events/components/BillingAccess.md) at `Engines/InvoicingEngine.cs:28` · `derive:InvoicingEngine.Compose->BillingAccess.CreateInvoice.issuedOn` · `derive:InvoicingEngine.Compose->BillingAccess.CreateInvoice.lines`
    - calls [`ClockUtility.Today`](../../../components/harbour_events/components/ClockUtility.md) at `Engines/InvoicingEngine.cs:28`
  - calls [`MailAccess.SendInvoice`](../../../components/harbour_events/components/MailAccess.md) at `Managers/BillingManager.cs:32` · `derive:BillingManager.Invoice->MailAccess.SendInvoice.invoice`

## Rules triggering the behaviour

| Rule | Kind | Explanation | Where | Provenance | Depends on | Statement |
|---|---|---|---|---|---|---|
| `reject:BookingManager.Book#7f171a30` | reject | `BookingManager.Book` throws `ArgumentException` when `request.Quantity > 10` is true. Then the 6 later component calls do not happen. | `Managers/BookingManager.cs:34` (declared) | declared | — | One booking can have at most 10 seats. |
| `derive:BookingManager.Book->PricingEngine.Price.ticketType` | derive | `BookingManager.Book` passes `ticketType` to `PricingEngine.Price` as `ticketType`. The value comes from `EventAccess.CheapestTicketType`. | `Managers/BookingManager.cs:36` (declared) | declared | — | — |
| `derive:BookingManager.Book->BookingAccess.Create.price` | derive | `BookingManager.Book` passes `price` to `BookingAccess.Create` as `price`. The value comes from `PricingEngine.Price`. | `Managers/BookingManager.cs:37` (declared) | declared | — | The booking stores the price that the pricing engine calculates. |
| `derive:BookingManager.Book->BookingAccess.Create.ticketType` | derive | `BookingManager.Book` passes `ticketType` to `BookingAccess.Create` as `ticketType`. The value comes from `EventAccess.CheapestTicketType`. | `Managers/BookingManager.cs:37` (declared) | declared | — | — |
| `derive:SeatingEngine.Assign->BookingAccess.AssignSeats.seats` | derive | `SeatingEngine.Assign` passes `seats` to `BookingAccess.AssignSeats` as `seats`. The value comes from `EventAccess.FreeSeats`. | `Engines/SeatingEngine.cs:25` (declared) | declared | — | — |
| `sequence:BookingManager.Book@catch#93feee0a` | sequence | When `NoSeatsLeftException` occurs in `SeatingEngine.Assign`, `BookingManager.Book` calls `BookingAccess.Cancel`. Then it throws the error again. | `Managers/BookingManager.cs:42` (declared) | declared | — | When no seats are left, the booking is cancelled. |
| `gate:BookingManager.Book->BillingManager.Invoice#2425a422` | gate | `BookingManager.Book` calls `BillingManager.Invoice` only when `price > 0` is true. | `Managers/BookingManager.cs:47` (declared) | declared | — | A free booking gets no invoice. |
| `derive:InvoicingEngine.Compose->BillingAccess.CreateInvoice.issuedOn` | derive | `InvoicingEngine.Compose` passes `_clock.Today()` to `BillingAccess.CreateInvoice` as `issuedOn`. The caller calculates the value. | `Engines/InvoicingEngine.cs:28` (declared) | declared | — | — |
| `derive:InvoicingEngine.Compose->BillingAccess.CreateInvoice.lines` | derive | `InvoicingEngine.Compose` passes `lines` to `BillingAccess.CreateInvoice` as `lines`. The value comes from `BookingAccess.Lines`. | `Engines/InvoicingEngine.cs:28` (declared) | declared | — | — |
| `derive:BillingManager.Invoice->MailAccess.SendInvoice.invoice` | derive | `BillingManager.Invoice` passes `invoice` to `MailAccess.SendInvoice` as `invoice`. The value comes from `InvoicingEngine.Compose`. | `Managers/BillingManager.cs:32` (declared) | declared | — | — |
| `reject:BookRequest.Quantity@Range` | reject | `BookRequest.Quantity` has the attribute `[Range(1, 10)]`. Model binding can reject a request that breaks it. | `Contracts/BookingContracts.cs:7` (declared) | declared | — | A booking request asks for 1 to 10 seats. |

## Rules in the DSL

```text
// reject:BookingManager.Book#7f171a30
on BookingManager.Book
require !(request.Quantity > 10) else throw ArgumentException

// derive:BookingManager.Book->PricingEngine.Price.ticketType
on BookingManager.Book
call ticketType = EventAccess.CheapestTicketType
call PricingEngine.Price(ticketType: ticketType)

// derive:BookingManager.Book->BookingAccess.Create.price
on BookingManager.Book
call price = PricingEngine.Price
call BookingAccess.Create(price: price)

// derive:BookingManager.Book->BookingAccess.Create.ticketType
on BookingManager.Book
call ticketType = EventAccess.CheapestTicketType
call BookingAccess.Create(ticketType: ticketType)

// derive:SeatingEngine.Assign->BookingAccess.AssignSeats.seats
on SeatingEngine.Assign
call seats = EventAccess.FreeSeats
call BookingAccess.AssignSeats(seats: seats)

// sequence:BookingManager.Book@catch#93feee0a
on BookingManager.Book
call SeatingEngine.Assign
  on exception NoSeatsLeftException:
    call BookingAccess.Cancel
    throw

// gate:BookingManager.Book->BillingManager.Invoice#2425a422
on BookingManager.Book
when price > 0
call BillingManager.Invoice

// derive:InvoicingEngine.Compose->BillingAccess.CreateInvoice.lines
on InvoicingEngine.Compose
call lines = BookingAccess.Lines
call BillingAccess.CreateInvoice(lines: lines)

// derive:BillingManager.Invoice->MailAccess.SendInvoice.invoice
on BillingManager.Invoice
call invoice = InvoicingEngine.Compose
call MailAccess.SendInvoice(invoice: invoice)

// reject:BookRequest.Quantity@Range
every BookRequest:
  require Quantity >= 1 && Quantity <= 10 else stop
```

Rules with no DSL text:

- `derive:InvoicingEngine.Compose->BillingAccess.CreateInvoice.issuedOn` — `_clock.Today(…)` has no certain form in the DSL.

## Conditions and constraints

| Source | Condition or constraint | Where | Provenance |
|---|---|---|---|
| `reject:BookingManager.Book#7f171a30` | `request.Quantity > 10` | `Managers/BookingManager.cs:34` (declared) | declared |
| `gate:BookingManager.Book->BillingManager.Invoice#2425a422` | `price > 0` | `Managers/BookingManager.cs:47` (declared) | declared |
| `reject:BookRequest.Quantity@Range` | `[Range(1, 10)]` | `Contracts/BookingContracts.cs:7` (declared) | declared |
| [`billing.invoice`](../../../data-stores/harbour_events/tables/billing.invoice.md) check `invoice_party_check` | `((organisation_id IS NOT NULL) OR (booking_id IS NOT NULL))` | database | inferred — the chain reaches its table |
| [`billing.invoice`](../../../data-stores/harbour_events/tables/billing.invoice.md) unique `invoice_number_key` | `number` | database | inferred — the chain reaches its table |
| [`billing.invoice`](../../../data-stores/harbour_events/tables/billing.invoice.md) foreign key `invoice_booking_id_fkey` | `(booking_id) → booking.booking (id)` | database | inferred — the chain reaches its table |
| [`billing.invoice`](../../../data-stores/harbour_events/tables/billing.invoice.md) foreign key `invoice_organisation_id_fkey` | `(organisation_id) → core.organisation (id)` | database | inferred — the chain reaches its table |
| [`billing.invoice_line`](../../../data-stores/harbour_events/tables/billing.invoice_line.md) foreign key `invoice_line_invoice_id_fkey` | `(invoice_id) → billing.invoice (id)` | database | inferred — the chain reaches its table |
| [`booking.booking`](../../../data-stores/harbour_events/tables/booking.booking.md) unique `booking_reference_key` | `reference` | database | inferred — the chain reaches its table |
| [`booking.booking`](../../../data-stores/harbour_events/tables/booking.booking.md) foreign key `booking_event_id_fkey` | `(event_id) → events.event (id)` | database | inferred — the chain reaches its table |
| [`booking.booking`](../../../data-stores/harbour_events/tables/booking.booking.md) foreign key `booking_person_id_fkey` | `(person_id) → core.person (id)` | database | inferred — the chain reaches its table |
| [`booking.booking`](../../../data-stores/harbour_events/tables/booking.booking.md) foreign key `booking_status_code_fkey` | `(status_code) → booking.booking_status (code)` | database | inferred — the chain reaches its table |
| [`booking.booking_line`](../../../data-stores/harbour_events/tables/booking.booking_line.md) check `booking_line_quantity_check` | `(quantity > 0)` | database | inferred — the chain reaches its table |
| [`booking.booking_line`](../../../data-stores/harbour_events/tables/booking.booking_line.md) foreign key `booking_line_booking_id_fkey` | `(booking_id) → booking.booking (id)` | database | inferred — the chain reaches its table |
| [`booking.booking_line`](../../../data-stores/harbour_events/tables/booking.booking_line.md) foreign key `booking_line_ticket_type_id_fkey` | `(ticket_type_id) → events.ticket_type (id)` | database | inferred — the chain reaches its table |
| [`booking.seat_assignment`](../../../data-stores/harbour_events/tables/booking.seat_assignment.md) unique `seat_assignment_seat_id_session_id_key` | `seat_id, session_id` | database | inferred — the chain reaches its table |
| [`booking.seat_assignment`](../../../data-stores/harbour_events/tables/booking.seat_assignment.md) foreign key `seat_assignment_booking_line_id_fkey` | `(booking_line_id) → booking.booking_line (id)` | database | inferred — the chain reaches its table |
| [`booking.seat_assignment`](../../../data-stores/harbour_events/tables/booking.seat_assignment.md) foreign key `seat_assignment_seat_id_fkey` | `(seat_id) → events.seat (id)` | database | inferred — the chain reaches its table |
| [`booking.seat_assignment`](../../../data-stores/harbour_events/tables/booking.seat_assignment.md) foreign key `seat_assignment_session_id_fkey` | `(session_id) → events.session (id)` | database | inferred — the chain reaches its table |
| [`events.seat`](../../../data-stores/harbour_events/tables/events.seat.md) unique `seat_location_id_row_label_number_key` | `location_id, row_label, number` | database | inferred — the chain reaches its table |
| [`events.seat`](../../../data-stores/harbour_events/tables/events.seat.md) foreign key `seat_location_id_fkey` | `(location_id) → core.location (id)` | database | inferred — the chain reaches its table |
| [`events.ticket_type`](../../../data-stores/harbour_events/tables/events.ticket_type.md) check `ticket_type_price_check` | `(price >= (0)::numeric)` | database | inferred — the chain reaches its table |
| [`events.ticket_type`](../../../data-stores/harbour_events/tables/events.ticket_type.md) foreign key `ticket_type_event_id_fkey` | `(event_id) → events.event (id)` | database | inferred — the chain reaches its table |

## Invariants in play

| Domain rule | Kind | Link provenance | Why it is in play |
|---|---|---|---|
| [`invariant:Invoice@invoice_party_check`](../../../domain/harbour_events/entities/Invoice.md#r=invariant%3AInvoice%40invoice_party_check) | invariant | inferred | the chain reaches its table |
| [`lifecycle:Booking.StatusCode`](../../../domain/harbour_events/entities/Booking.md#r=lifecycle%3ABooking.StatusCode) | lifecycle | inferred | the chain reaches its table |
| [`side-effect:Booking.BookedAt@default`](../../../domain/harbour_events/entities/Booking.md#r=side-effect%3ABooking.BookedAt%40default) | side-effect | inferred | the chain reaches its table |
| [`side-effect:Booking.created_at@default`](../../../domain/harbour_events/entities/Booking.md#r=side-effect%3ABooking.created_at%40default) | side-effect | inferred | the chain reaches its table |
| [`side-effect:BookingLine.created_at@default`](../../../domain/harbour_events/entities/BookingLine.md#r=side-effect%3ABookingLine.created_at%40default) | side-effect | inferred | the chain reaches its table |
| [`side-effect:Invoice.created_at@default`](../../../domain/harbour_events/entities/Invoice.md#r=side-effect%3AInvoice.created_at%40default) | side-effect | inferred | the chain reaches its table |
| [`side-effect:InvoiceLine.created_at@default`](../../../domain/harbour_events/entities/InvoiceLine.md#r=side-effect%3AInvoiceLine.created_at%40default) | side-effect | inferred | the chain reaches its table |
| [`side-effect:Seat.Accessible@default`](../../../domain/harbour_events/entities/Seat.md#r=side-effect%3ASeat.Accessible%40default) | side-effect | inferred | the chain reaches its table |
| [`side-effect:Seat.created_at@default`](../../../domain/harbour_events/entities/Seat.md#r=side-effect%3ASeat.created_at%40default) | side-effect | inferred | the chain reaches its table |
| [`side-effect:SeatAssignment.created_at@default`](../../../domain/harbour_events/entities/SeatAssignment.md#r=side-effect%3ASeatAssignment.created_at%40default) | side-effect | inferred | the chain reaches its table |
| [`side-effect:TicketType.created_at@default`](../../../domain/harbour_events/entities/TicketType.md#r=side-effect%3ATicketType.created_at%40default) | side-effect | inferred | the chain reaches its table |
| [`transition:Booking.StatusCode->cancelled@BookingAccess.Cancel`](../../../domain/harbour_events/entities/Booking.md#r=transition%3ABooking.StatusCode-%3Ecancelled%40BookingAccess.Cancel) | transition | declared | the rule names the operation |

The domain rules are on the entity pages in [`domain/harbour_events/entities/`](../../../domain/harbour_events/entities/).
