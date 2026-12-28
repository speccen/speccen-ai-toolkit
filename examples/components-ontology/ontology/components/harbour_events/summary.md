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

21 components, 16 operations, 41 calls, 15 data links, 3 API links, 29 models. Provenance: `declared` read from the code; `inferred` by a rule or convention (reason given); `certified` confirmed in `certified.json`.

## Components by role

### ClientApi

| Component | Role by | Operations | Contract | File |
|---|---|---:|---:|---|
| [`BookingsController`](components/BookingsController.md) | inferred: name ends in Controller | 0 | 3 | `Clients/BookingsController.cs:9` |
| [`EventsController`](components/EventsController.md) | inferred: name ends in Controller | 0 | 2 | `Clients/EventsController.cs:9` |

### Manager

| Component | Role by | Operations | Contract | File |
|---|---|---:|---:|---|
| [`BillingManager`](components/BillingManager.md) | inferred: name ends in Manager | 3 | 3 | `Managers/BillingManager.cs:14` |
| [`BookingManager`](components/BookingManager.md) | inferred: name ends in Manager | 3 | 3 | `Managers/BookingManager.cs:15` |
| [`CateringManager`](components/CateringManager.md) | inferred: name ends in Manager | 5 | 5 | `Managers/CateringManager.cs:57` |
| [`CheckInManager`](components/CheckInManager.md) | inferred: name ends in Manager | 1 | 1 | `Managers/CheckInManager.cs:10` |
| [`EventManager`](components/EventManager.md) | inferred: name ends in Manager | 2 | 2 | `Managers/EventManager.cs:13` |
| [`MenuCheck`](components/MenuCheck.md) | inferred: in folder Managers/ | 1 | 1 | `Managers/CateringManager.cs:46` |
| [`SeasonOrderedHandler`](components/SeasonOrderedHandler.md) | inferred: in folder Managers/ | 1 | 1 | `Managers/CateringManager.cs:30` |

### Engine

| Component | Role by | Operations | Contract | File |
|---|---|---:|---:|---|
| [`InvoicingEngine`](components/InvoicingEngine.md) | inferred: name ends in Engine | 0 | 1 | `Engines/InvoicingEngine.cs:12` |
| [`PricingEngine`](components/PricingEngine.md) | inferred: name ends in Engine | 0 | 1 | `Engines/PricingEngine.cs:8` |
| [`SeatingEngine`](components/SeatingEngine.md) | inferred: name ends in Engine | 0 | 1 | `Engines/SeatingEngine.cs:11` |

### ResourceAccess

| Component | Role by | Operations | Contract | File |
|---|---|---:|---:|---|
| [`BillingAccess`](components/BillingAccess.md) | inferred: name ends in Access | 0 | 3 | `Access/BillingAccess.cs:13` |
| [`BookingAccess`](components/BookingAccess.md) | inferred: name ends in Access | 0 | 7 | `Access/BookingAccess.cs:17` |
| [`CateringAccess`](components/CateringAccess.md) | inferred: name ends in Access | 0 | 3 | `Access/CateringAccess.cs:14` |
| [`EventAccess`](components/EventAccess.md) | inferred: name ends in Access | 0 | 4 | `Access/EventAccess.cs:14` |
| [`HarbourDbContext`](components/HarbourDbContext.md) | declared: derives from DbContext | 0 | 0 | `Data/HarbourDbContext.cs:5` |
| [`MailAccess`](components/MailAccess.md) | inferred: name ends in Access | 0 | 2 | `Access/MailAccess.cs:12` |
| [`PaymentGatewayAccess`](components/PaymentGatewayAccess.md) | inferred: name ends in Access | 0 | 2 | `Access/PaymentGatewayAccess.cs:12` |
| [`PersonAccess`](components/PersonAccess.md) | inferred: name ends in Access | 0 | 1 | `Access/PersonAccess.cs:10` |

### Utility

| Component | Role by | Operations | Contract | File |
|---|---|---:|---:|---|
| [`ClockUtility`](components/ClockUtility.md) | inferred: name ends in Utility | 0 | 2 | `Utilities/ClockUtility.cs:9` |

## Operations

| Operation | Takes | Returns | Reaches | Tables | External APIs |
|---|---|---|---|---|---|
| [`BillingManager.Invoice`](components/BillingManager.md#invoice) | — | — | 5 methods | `billing.invoice`, `billing.invoice_line`, `booking.booking_line` | MailAccess |
| [`BillingManager.RecordPayment`](components/BillingManager.md#recordpayment) | [`PaymentRequest`](models/PaymentRequest.md) | [`PaymentReceipt`](models/PaymentReceipt.md) | 2 methods | `billing.payment` | PaymentGateway |
| [`BillingManager.Refund`](components/BillingManager.md#refund) | [`RefundRequest`](models/RefundRequest.md) | — | 2 methods | `billing.refund` | PaymentGateway |
| [`BookingManager.Book`](components/BookingManager.md#book) | [`BookRequest`](models/BookRequest.md) | [`BookingDto`](models/BookingDto.md) | 13 methods | `billing.invoice`, `billing.invoice_line`, `booking.booking`, `booking.booking_line`, `booking.seat_assignment`, `core.Speakers`, `events.seat`, `events.ticket_type` | MailAccess |
| [`BookingManager.Cancel`](components/BookingManager.md#cancel) | — | — | 1 method | `booking.booking` | — |
| [`BookingManager.JoinWaitlist`](components/BookingManager.md#joinwaitlist) | — | — | 1 method | `booking.waitlist_entry` | — |
| [`CateringManager.Menus`](components/CateringManager.md#menus) | — | — | 1 method | — | CateringAccess |
| [`CateringManager.Order`](components/CateringManager.md#order) | [`CateringOrder`](models/CateringOrder.md) | [`Outcome`](models/Outcome.md), [`CateringOrder`](models/CateringOrder.md) | 2 methods | — | CateringAccess, MailAccess |
| [`CateringManager.ChangeMenu`](components/CateringManager.md#changemenu) | — | [`Outcome`](models/Outcome.md), [`CateringOrder`](models/CateringOrder.md) | 2 methods | — | CateringAccess |
| [`CateringManager.Repeat`](components/CateringManager.md#repeat) | — | — | 2 methods | — | CateringAccess |
| [`CateringManager.RepeatForSeason`](components/CateringManager.md#repeatforseason) | — | — | 3 methods | `core.Speakers`, `events.seat` | CateringAccess |
| [`CheckInManager.CheckIn`](components/CheckInManager.md#checkin) | — | — | 3 methods | `booking.booking`, `booking.check_in`, `core.person` | — |
| [`EventManager.ListUpcoming`](components/EventManager.md#listupcoming) | — | [`SessionSummaryDto`](models/SessionSummaryDto.md) | 2 methods | `events.session` | — |
| [`EventManager.Publish`](components/EventManager.md#publish) | — | — | 1 method | `events.event` | — |
| [`MenuCheck.EnsureOffered`](components/MenuCheck.md#ensureoffered) | — | — | 0 methods | — | — |
| [`SeasonOrderedHandler.Handle`](components/SeasonOrderedHandler.md#handle) | [`SeasonOrdered`](models/SeasonOrdered.md) | — | 1 method | — | MailAccess |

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
| [`CateringAccess`](components/CateringAccess.md) | `CateringAccess` | api.caterer.example | declared: typed client registered at Program.cs:27 |
| [`MailAccess`](components/MailAccess.md) | `MailAccess` | — | declared: typed client registered at Program.cs:25; base address not a literal in code |
| [`PaymentGatewayAccess`](components/PaymentGatewayAccess.md) | `PaymentGateway` | api.payments.example | declared: CreateClient("PaymentGateway") at Access/PaymentGatewayAccess.cs:18 |

## Models

Types exchanged between components, those reachable from them through properties, and the EF Core entities.

### Entity

| Model | Kind | Properties or members | Exchanged by | Entity / table | File |
|---|---|---:|---|---|---|
| [`Booking`](models/Booking.md) | class | 7 | — | [`booking.booking`](../../data-stores/harbour_events/tables/booking.booking.md) | `Data/Entities.cs:7` |
| [`BookingLine`](models/BookingLine.md) | class | 5 | — | [`booking.booking_line`](../../data-stores/harbour_events/tables/booking.booking_line.md) | `Data/Entities.cs:18` |
| [`CheckIn`](models/CheckIn.md) | class | 3 | — | [`booking.check_in`](../../data-stores/harbour_events/tables/booking.check_in.md) | `Data/Entities.cs:23` |
| [`Event`](models/Event.md) | class | 2 | — | [`events.event`](../../data-stores/harbour_events/tables/events.event.md) | `Data/Entities.cs:25` |
| [`Invoice`](models/Invoice.md) | class | 6 | — | [`billing.invoice`](../../data-stores/harbour_events/tables/billing.invoice.md) | `Data/Entities.cs:33` |
| [`InvoiceLine`](models/InvoiceLine.md) | class | 5 | — | [`billing.invoice_line`](../../data-stores/harbour_events/tables/billing.invoice_line.md) | `Data/Entities.cs:34` |
| [`Payment`](models/Payment.md) | class | 4 | — | [`billing.payment`](../../data-stores/harbour_events/tables/billing.payment.md) | `Data/Entities.cs:35` |
| [`Person`](models/Person.md) | class | 1 | — | [`core.person`](../../data-stores/harbour_events/tables/core.person.md) | `Data/Entities.cs:37` |
| [`Refund`](models/Refund.md) | class | 4 | — | [`billing.refund`](../../data-stores/harbour_events/tables/billing.refund.md) | `Data/Entities.cs:36` |
| [`Seat`](models/Seat.md) | class | 2 | — | [`events.seat`](../../data-stores/harbour_events/tables/events.seat.md) | `Data/Entities.cs:28` |
| [`SeatAssignment`](models/SeatAssignment.md) | class | 2 | — | [`booking.seat_assignment`](../../data-stores/harbour_events/tables/booking.seat_assignment.md) | `Data/Entities.cs:20` |
| [`Session`](models/Session.md) | class | 3 | — | [`events.session`](../../data-stores/harbour_events/tables/events.session.md) | `Data/Entities.cs:26` |
| [`Speaker`](models/Speaker.md) | class | 2 | — | `core.Speakers` | `Data/Entities.cs:31` |
| [`TicketType`](models/TicketType.md) | class | 3 | — | [`events.ticket_type`](../../data-stores/harbour_events/tables/events.ticket_type.md) | `Data/Entities.cs:27` |
| [`WaitlistEntry`](models/WaitlistEntry.md) | class | 3 | — | [`booking.waitlist_entry`](../../data-stores/harbour_events/tables/booking.waitlist_entry.md) | `Data/Entities.cs:19` |

### Enumeration

| Model | Kind | Properties or members | Exchanged by | Entity / table | File |
|---|---|---:|---|---|---|
| [`BookingStatus`](models/BookingStatus.md) | enum | 3 | — | — | `Contracts/BookingContracts.cs:39` |

### Request

| Model | Kind | Properties or members | Exchanged by | Entity / table | File |
|---|---|---:|---|---|---|
| [`BookRequest`](models/BookRequest.md) | record | 3 | `BookingAccess.Create`, `BookingManager.Book`, `BookingsController.Post` | — | `Contracts/BookingContracts.cs:7` |
| [`PaymentRequest`](models/PaymentRequest.md) | record | 3 | `BillingAccess.AddPayment`, `BillingManager.RecordPayment`, `PaymentGatewayAccess.Capture` | [`Payment`](models/Payment.md) (inferred) | `Contracts/BillingContracts.cs:31` |
| [`RefundRequest`](models/RefundRequest.md) | record | 3 | `BillingAccess.AddRefund`, `BillingManager.Refund`, `PaymentGatewayAccess.Refund` | [`Refund`](models/Refund.md) (inferred) | `Contracts/BillingContracts.cs:33` |

### Contract

| Model | Kind | Properties or members | Exchanged by | Entity / table | File |
|---|---|---:|---|---|---|
| [`BookingDto`](models/BookingDto.md) | class | 6 | `BookingAccess.Create`, `BookingManager.Book`, `BookingsController.Post` | [`Booking`](models/Booking.md) (declared) | `Contracts/BookingContracts.cs:10` |
| [`BookingLineDto`](models/BookingLineDto.md) | class | 3 | `BillingAccess.CreateInvoice`, `BookingAccess.Lines` | [`BookingLine`](models/BookingLine.md) (inferred) | `Contracts/BookingContracts.cs:29` |
| [`CateringFault`](models/CateringFault.md) | record | 1 | — | — | `Contracts/CateringContracts.cs:7` |
| [`CateringOrder`](models/CateringOrder.md) | record | 3 | `CateringAccess.Find`, `CateringAccess.Save`, `CateringManager.ChangeMenu`, `CateringManager.Order` | — | `Contracts/CateringContracts.cs:4` |
| [`InvoiceDto`](models/InvoiceDto.md) | class | 5 | `BillingAccess.CreateInvoice`, `InvoicingEngine.Compose`, `MailAccess.SendInvoice` | [`Invoice`](models/Invoice.md) (declared) | `Contracts/BillingContracts.cs:5` |
| [`InvoiceLineDto`](models/InvoiceLineDto.md) | class | 3 | — | [`InvoiceLine`](models/InvoiceLine.md) (inferred) | `Contracts/BillingContracts.cs:20` |
| [`Outcome`](models/Outcome.md) | record | 3 | `CateringAccess.Find`, `CateringAccess.Save`, `CateringManager.ChangeMenu`, `CateringManager.Order` | — | `Contracts/CateringContracts.cs:13` |
| [`PaymentReceipt`](models/PaymentReceipt.md) | class | 2 | `BillingAccess.AddPayment`, `BillingManager.RecordPayment`, `PaymentGatewayAccess.Capture` | — | `Contracts/BillingContracts.cs:35` |
| [`SessionSummaryDto`](models/SessionSummaryDto.md) | record | 4 | `EventAccess.SessionsAfter`, `EventManager.ListUpcoming`, `EventsController.Upcoming` | — | `Contracts/EventContracts.cs:4` |

### unclassified

| Model | Kind | Properties or members | Exchanged by | Entity / table | File |
|---|---|---:|---|---|---|
| [`SeasonOrdered`](models/SeasonOrdered.md) | record | 1 | `SeasonOrderedHandler.Handle` | — | `Managers/CateringManager.cs:27` |

## Needs attention

- Call the taxonomy does not allow: `BookingManager.Book` → `BillingManager.Invoice` (`Managers/BookingManager.cs:50`).
- Entity without a table: [`Speaker`](models/Speaker.md) → `core.Speakers` is not in `schema.json`.

## Configuration keys

Key names only; values are never recorded.

`ConnectionStrings:Harbour`, `Logging:LogLevel:Default`, `Mail:ApiKey`, `Mail:BaseUrl`
