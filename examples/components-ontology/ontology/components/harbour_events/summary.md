---
type: "Summary"
kind: "codebase"
codebase: "harbour_events"
taxonomy: "idesign"
description: "Components layer of harbour_events: components by role, operations, and the tables and APIs they reach"
---

# Codebase `harbour_events`

[Ontology index](../../index.md) · [components.json](./components.json) · [view](./view.html)

Taxonomy **idesign**. Data store: [`harbour_events`](../../data-stores/harbour_events/summary.md).

17 components, 9 operations, 29 calls, 15 data links, 2 API links. Provenance: `declared` read from the code; `inferred` by a rule or convention (reason given); `certified` confirmed in `certified.json`.

## Components by role

### Client

| Component | Role by | Operations | File |
|---|---|---:|---|
| [`BookingsController`](components/BookingsController.md) | inferred: name ends in Controller | 0 | `Clients/BookingsController.cs:8` |
| [`EventsController`](components/EventsController.md) | inferred: name ends in Controller | 0 | `Clients/EventsController.cs:8` |

### Manager

| Component | Role by | Operations | File |
|---|---|---:|---|
| [`BillingManager`](components/BillingManager.md) | inferred: name ends in Manager | 3 | `Managers/BillingManager.cs:13` |
| [`BookingManager`](components/BookingManager.md) | inferred: name ends in Manager | 3 | `Managers/BookingManager.cs:14` |
| [`CheckInManager`](components/CheckInManager.md) | inferred: name ends in Manager | 1 | `Managers/CheckInManager.cs:10` |
| [`EventManager`](components/EventManager.md) | inferred: name ends in Manager | 2 | `Managers/EventManager.cs:12` |

### Engine

| Component | Role by | Operations | File |
|---|---|---:|---|
| [`InvoicingEngine`](components/InvoicingEngine.md) | inferred: name ends in Engine | 0 | `Engines/InvoicingEngine.cs:11` |
| [`PricingEngine`](components/PricingEngine.md) | inferred: name ends in Engine | 0 | `Engines/PricingEngine.cs:8` |
| [`SeatingEngine`](components/SeatingEngine.md) | inferred: name ends in Engine | 0 | `Engines/SeatingEngine.cs:11` |

### ResourceAccess

| Component | Role by | Operations | File |
|---|---|---:|---|
| [`BillingAccess`](components/BillingAccess.md) | inferred: name ends in Access | 0 | `Access/BillingAccess.cs:12` |
| [`BookingAccess`](components/BookingAccess.md) | inferred: name ends in Access | 0 | `Access/BookingAccess.cs:16` |
| [`EventAccess`](components/EventAccess.md) | inferred: name ends in Access | 0 | `Access/EventAccess.cs:13` |
| [`HarbourDbContext`](components/HarbourDbContext.md) | declared: derives from DbContext | 0 | `Data/HarbourDbContext.cs:5` |
| [`MailAccess`](components/MailAccess.md) | inferred: name ends in Access | 0 | `Access/MailAccess.cs:9` |
| [`PaymentGatewayAccess`](components/PaymentGatewayAccess.md) | inferred: name ends in Access | 0 | `Access/PaymentGatewayAccess.cs:10` |
| [`PersonAccess`](components/PersonAccess.md) | inferred: name ends in Access | 0 | `Access/PersonAccess.cs:10` |

### Utility

| Component | Role by | Operations | File |
|---|---|---:|---|
| [`ClockUtility`](components/ClockUtility.md) | inferred: name ends in Utility | 0 | `Utilities/ClockUtility.cs:9` |

## Operations

| Operation | Reaches | Tables | External APIs |
|---|---|---|---|
| [`BillingManager.Invoice`](components/BillingManager.md#invoice) | 5 methods | `billing.invoice`, `billing.invoice_line`, `booking.booking_line` | MailAccess |
| [`BillingManager.RecordPayment`](components/BillingManager.md#recordpayment) | 2 methods | `billing.payment` | PaymentGateway |
| [`BillingManager.Refund`](components/BillingManager.md#refund) | 2 methods | `billing.refund` | PaymentGateway |
| [`BookingManager.Book`](components/BookingManager.md#book) | 12 methods | `billing.invoice`, `billing.invoice_line`, `booking.booking`, `booking.booking_line`, `booking.seat_assignment`, `core.Speakers`, `events.seat`, `events.ticket_type` | MailAccess |
| [`BookingManager.Cancel`](components/BookingManager.md#cancel) | 1 method | `booking.booking` | — |
| [`BookingManager.JoinWaitlist`](components/BookingManager.md#joinwaitlist) | 1 method | `booking.waitlist_entry` | — |
| [`CheckInManager.CheckIn`](components/CheckInManager.md#checkin) | 3 methods | `booking.booking`, `booking.check_in`, `core.person` | — |
| [`EventManager.ListUpcoming`](components/EventManager.md#listupcoming) | 2 methods | `events.session` | — |
| [`EventManager.Publish`](components/EventManager.md#publish) | 1 method | `events.event` | — |

## Data links

| Component | Entity | Table | Mapping | Match | Provenance |
|---|---|---|---|---|---|
| [`BillingAccess`](components/BillingAccess.md) | `Invoice` | [`billing.invoice`](../../data-stores/harbour_events/tables/billing.invoice.md) | declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:61 | exact | declared |
| [`BillingAccess`](components/BillingAccess.md) | `InvoiceLine` | [`billing.invoice_line`](../../data-stores/harbour_events/tables/billing.invoice_line.md) | declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:66 | exact | declared |
| [`BillingAccess`](components/BillingAccess.md) | `Payment` | [`billing.payment`](../../data-stores/harbour_events/tables/billing.payment.md) | declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:71 | exact | declared |
| [`BillingAccess`](components/BillingAccess.md) | `Refund` | [`billing.refund`](../../data-stores/harbour_events/tables/billing.refund.md) | declared: fluent mapping at Data/HarbourDbContext.cs:28 | case-only | inferred |
| [`BookingAccess`](components/BookingAccess.md) | `Booking` | [`booking.booking`](../../data-stores/harbour_events/tables/booking.booking.md) | declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:16 | exact | declared |
| [`BookingAccess`](components/BookingAccess.md) | `BookingLine` | [`booking.booking_line`](../../data-stores/harbour_events/tables/booking.booking_line.md) | declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:21 | exact | declared |
| [`BookingAccess`](components/BookingAccess.md) | `CheckIn` | [`booking.check_in`](../../data-stores/harbour_events/tables/booking.check_in.md) | declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:36 | exact | declared |
| [`BookingAccess`](components/BookingAccess.md) | `SeatAssignment` | [`booking.seat_assignment`](../../data-stores/harbour_events/tables/booking.seat_assignment.md) | declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:31 | exact | declared |
| [`BookingAccess`](components/BookingAccess.md) | `WaitlistEntry` | [`booking.waitlist_entry`](../../data-stores/harbour_events/tables/booking.waitlist_entry.md) | declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:26 | exact | declared |
| [`EventAccess`](components/EventAccess.md) | `Event` | [`events.event`](../../data-stores/harbour_events/tables/events.event.md) | declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:41 | exact | declared |
| [`EventAccess`](components/EventAccess.md) | `Seat` | [`events.seat`](../../data-stores/harbour_events/tables/events.seat.md) | declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:56 | exact | declared |
| [`EventAccess`](components/EventAccess.md) | `Session` | [`events.session`](../../data-stores/harbour_events/tables/events.session.md) | declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:46 | exact | declared |
| [`EventAccess`](components/EventAccess.md) | `Speaker` | `core.Speakers` | inferred: EF Core convention: the DbSet name Speakers | unmatched | inferred |
| [`EventAccess`](components/EventAccess.md) | `TicketType` | [`events.ticket_type`](../../data-stores/harbour_events/tables/events.ticket_type.md) | declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:51 | exact | declared |
| [`PersonAccess`](components/PersonAccess.md) | `Person` | [`core.person`](../../data-stores/harbour_events/tables/core.person.md) | declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:76 | exact | declared |

## External API links

| Component | API | Host | Provenance |
|---|---|---|---|
| [`MailAccess`](components/MailAccess.md) | `MailAccess` | — | declared: typed client registered at Program.cs:25; base address not a literal in code |
| [`PaymentGatewayAccess`](components/PaymentGatewayAccess.md) | `PaymentGateway` | api.payments.example | declared: CreateClient("PaymentGateway") at Access/PaymentGatewayAccess.cs:16 |

## Needs attention

- Call the taxonomy does not allow: `BookingManager.Book` → `BillingManager.Invoice` (`Managers/BookingManager.cs:38`).

## Configuration keys

Key names only; values are never recorded.

`ConnectionStrings:Harbour`, `Logging:LogLevel:Default`, `Mail:ApiKey`, `Mail:BaseUrl`
