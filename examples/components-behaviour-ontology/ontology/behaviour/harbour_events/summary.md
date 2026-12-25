---
type: "Summary"
kind: "ontology-behaviour"
codebase: "harbour_events"
description: "Integration rules of harbour_events: 17 rules on 9 operations"
---

# Behaviour — harbour_events

The integration rules of this codebase: the business rules that control how one component calls the next. Every rule lists where the code enforces it, with its provenance. A statement is an agent's sentence (`inferred`) until the person certifies the rule. Format: `speccen.ontology.rules/1` (`skills/arch/rule-model.md`). The fenced blocks give the same rules in the rule DSL (`skills/arch/rule-dsl.md`).

Read from `components.json` (SHA-256 `a189be4b2ef67f5fdb3e5227348750217ffb8efe3be5b1394216342f38651cf3`) and `domain.json` (SHA-256 `46f119b69d4ff6445816d4906fd41a6d9e1d7219cde0fb46029f281e79bf5777`).

| Rules | Gates | Routes | Rejects | Sequences | Derived arguments | Operations | Needs attention |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 17 | 1 | 0 | 5 | 1 | 10 | 9 | 0 |

## Operations

| Operation | Rules | Tables | In play | Page |
|---|---:|---|---:|---|
| `BillingManager.Invoice` | 3 | `billing.invoice`, `billing.invoice_line`, `booking.booking_line` | 12 | [BillingManager.Invoice](operations/BillingManager.Invoice.md) |
| `BillingManager.RecordPayment` | 3 | `billing.payment` | 4 | [BillingManager.RecordPayment](operations/BillingManager.RecordPayment.md) |
| `BillingManager.Refund` | 1 | `billing.refund` | 3 | [BillingManager.Refund](operations/BillingManager.Refund.md) |
| `BookingManager.Book` | 11 | `billing.invoice`, `billing.invoice_line`, `booking.booking`, `booking.booking_line`, `booking.seat_assignment`, `core.Speakers`, `events.seat`, `events.ticket_type` | 32 | [BookingManager.Book](operations/BookingManager.Book.md) |
| `BookingManager.Cancel` | 0 | `booking.booking` | 8 | [BookingManager.Cancel](operations/BookingManager.Cancel.md) |
| `BookingManager.JoinWaitlist` | 0 | `booking.waitlist_entry` | 4 | [BookingManager.JoinWaitlist](operations/BookingManager.JoinWaitlist.md) |
| `CheckInManager.CheckIn` | 1 | `booking.booking`, `booking.check_in`, `core.person` | 13 | [CheckInManager.CheckIn](operations/CheckInManager.CheckIn.md) |
| `EventManager.ListUpcoming` | 1 | `events.session` | 3 | [EventManager.ListUpcoming](operations/EventManager.ListUpcoming.md) |
| `EventManager.Publish` | 0 | `events.event` | 8 | [EventManager.Publish](operations/EventManager.Publish.md) |

## Gates

| Rule | Explanation | Where | Provenance |
|---|---|---|---|
| <a id="r=gate:BookingManager.Book-&gt;BillingManager.Invoice#2425a422"></a>`gate:BookingManager.Book->BillingManager.Invoice#2425a422` | `BookingManager.Book` calls `BillingManager.Invoice` only when `price > 0` is true. | `Managers/BookingManager.cs:47` (declared) | declared |

```text
// gate:BookingManager.Book->BillingManager.Invoice#2425a422
on BookingManager.Book
when price > 0
call BillingManager.Invoice
```

## Rejects

| Rule | Explanation | Where | Provenance |
|---|---|---|---|
| <a id="r=reject:BookRequest.Quantity@Range"></a>`reject:BookRequest.Quantity@Range` | `BookRequest.Quantity` has the attribute `[Range(1, 10)]`. Model binding can reject a request that breaks it. | `Contracts/BookingContracts.cs:7` (declared) | declared |
| <a id="r=reject:BookingManager.Book#7f171a30"></a>`reject:BookingManager.Book#7f171a30` | `BookingManager.Book` throws `ArgumentException` when `request.Quantity > 10` is true. Then the 6 later component calls do not happen. | `Managers/BookingManager.cs:34` (declared) | declared |
| <a id="r=reject:PaymentRequest.Amount@Range"></a>`reject:PaymentRequest.Amount@Range` | `PaymentRequest.Amount` has the attribute `[Range(0.01, 100000)]`. Model binding can reject a request that breaks it. | `Contracts/BillingContracts.cs:31` (declared) | declared |
| <a id="r=reject:PaymentRequest.MethodCode@MaxLength"></a>`reject:PaymentRequest.MethodCode@MaxLength` | `PaymentRequest.MethodCode` has the attribute `[MaxLength(20)]`. Model binding can reject a request that breaks it. | `Contracts/BillingContracts.cs:31` (declared) | declared |
| <a id="r=reject:RefundRequest.Reason@Required"></a>`reject:RefundRequest.Reason@Required` | `RefundRequest.Reason` has the attribute `[Required]`. Model binding can reject a request that breaks it. | `Contracts/BillingContracts.cs:33` (declared) | declared |

```text
// reject:BookRequest.Quantity@Range
every BookRequest:
  require Quantity >= 1 && Quantity <= 10 else stop

// reject:BookingManager.Book#7f171a30
on BookingManager.Book
require !(request.Quantity > 10) else throw ArgumentException

// reject:PaymentRequest.Amount@Range
every PaymentRequest:
  require Amount >= 0.01 && Amount <= 100000 else stop

// reject:PaymentRequest.MethodCode@MaxLength
every PaymentRequest:
  require MethodCode == null || MethodCode.size() <= 20 else stop

// reject:RefundRequest.Reason@Required
every RefundRequest:
  require Reason != null && Reason.matches("\\S") else stop
```

## Sequences

| Rule | Explanation | Where | Provenance |
|---|---|---|---|
| <a id="r=sequence:BookingManager.Book@catch#93feee0a"></a>`sequence:BookingManager.Book@catch#93feee0a` | When `NoSeatsLeftException` occurs in `SeatingEngine.Assign`, `BookingManager.Book` calls `BookingAccess.Cancel`. Then it throws the error again. | `Managers/BookingManager.cs:42` (declared) | declared |

```text
// sequence:BookingManager.Book@catch#93feee0a
on BookingManager.Book
call SeatingEngine.Assign
  on exception NoSeatsLeftException:
    call BookingAccess.Cancel
    throw
```

## Derived arguments

| Rule | Explanation | Where | Provenance |
|---|---|---|---|
| <a id="r=derive:BillingManager.Invoice-&gt;MailAccess.SendInvoice.invoice"></a>`derive:BillingManager.Invoice->MailAccess.SendInvoice.invoice` | `BillingManager.Invoice` passes `invoice` to `MailAccess.SendInvoice` as `invoice`. The value comes from `InvoicingEngine.Compose`. | `Managers/BillingManager.cs:32` (declared) | declared |
| <a id="r=derive:BillingManager.RecordPayment-&gt;BillingAccess.AddPayment.receipt"></a>`derive:BillingManager.RecordPayment->BillingAccess.AddPayment.receipt` | `BillingManager.RecordPayment` passes `receipt` to `BillingAccess.AddPayment` as `receipt`. The value comes from `PaymentGatewayAccess.Capture`. | `Managers/BillingManager.cs:38` (declared) | declared |
| <a id="r=derive:BookingManager.Book-&gt;BookingAccess.Create.price"></a>`derive:BookingManager.Book->BookingAccess.Create.price` | `BookingManager.Book` passes `price` to `BookingAccess.Create` as `price`. The value comes from `PricingEngine.Price`. | `Managers/BookingManager.cs:37` (declared) | declared |
| <a id="r=derive:BookingManager.Book-&gt;BookingAccess.Create.ticketType"></a>`derive:BookingManager.Book->BookingAccess.Create.ticketType` | `BookingManager.Book` passes `ticketType` to `BookingAccess.Create` as `ticketType`. The value comes from `EventAccess.CheapestTicketType`. | `Managers/BookingManager.cs:37` (declared) | declared |
| <a id="r=derive:BookingManager.Book-&gt;PricingEngine.Price.ticketType"></a>`derive:BookingManager.Book->PricingEngine.Price.ticketType` | `BookingManager.Book` passes `ticketType` to `PricingEngine.Price` as `ticketType`. The value comes from `EventAccess.CheapestTicketType`. | `Managers/BookingManager.cs:36` (declared) | declared |
| <a id="r=derive:CheckInManager.CheckIn-&gt;PersonAccess.Find.personId"></a>`derive:CheckInManager.CheckIn->PersonAccess.Find.personId` | `CheckInManager.CheckIn` passes `holder` to `PersonAccess.Find` as `personId`. The value comes from `BookingAccess.Holder`. | `Managers/CheckInManager.cs:24` (declared) | declared |
| <a id="r=derive:EventManager.ListUpcoming-&gt;EventAccess.SessionsAfter.moment"></a>`derive:EventManager.ListUpcoming->EventAccess.SessionsAfter.moment` | `EventManager.ListUpcoming` passes `_clock.Now()` to `EventAccess.SessionsAfter` as `moment`. The caller calculates the value. | `Managers/EventManager.cs:24` (declared) | declared |
| <a id="r=derive:InvoicingEngine.Compose-&gt;BillingAccess.CreateInvoice.issuedOn"></a>`derive:InvoicingEngine.Compose->BillingAccess.CreateInvoice.issuedOn` | `InvoicingEngine.Compose` passes `_clock.Today()` to `BillingAccess.CreateInvoice` as `issuedOn`. The caller calculates the value. | `Engines/InvoicingEngine.cs:28` (declared) | declared |
| <a id="r=derive:InvoicingEngine.Compose-&gt;BillingAccess.CreateInvoice.lines"></a>`derive:InvoicingEngine.Compose->BillingAccess.CreateInvoice.lines` | `InvoicingEngine.Compose` passes `lines` to `BillingAccess.CreateInvoice` as `lines`. The value comes from `BookingAccess.Lines`. | `Engines/InvoicingEngine.cs:28` (declared) | declared |
| <a id="r=derive:SeatingEngine.Assign-&gt;BookingAccess.AssignSeats.seats"></a>`derive:SeatingEngine.Assign->BookingAccess.AssignSeats.seats` | `SeatingEngine.Assign` passes `seats` to `BookingAccess.AssignSeats` as `seats`. The value comes from `EventAccess.FreeSeats`. | `Engines/SeatingEngine.cs:25` (declared) | declared |

```text
// derive:BillingManager.Invoice->MailAccess.SendInvoice.invoice
on BillingManager.Invoice
call invoice = InvoicingEngine.Compose
call MailAccess.SendInvoice(invoice: invoice)

// derive:BillingManager.RecordPayment->BillingAccess.AddPayment.receipt
on BillingManager.RecordPayment
call receipt = PaymentGatewayAccess.Capture
call BillingAccess.AddPayment(receipt: receipt)

// derive:BookingManager.Book->BookingAccess.Create.price
on BookingManager.Book
call price = PricingEngine.Price
call BookingAccess.Create(price: price)

// derive:BookingManager.Book->BookingAccess.Create.ticketType
on BookingManager.Book
call ticketType = EventAccess.CheapestTicketType
call BookingAccess.Create(ticketType: ticketType)

// derive:BookingManager.Book->PricingEngine.Price.ticketType
on BookingManager.Book
call ticketType = EventAccess.CheapestTicketType
call PricingEngine.Price(ticketType: ticketType)

// derive:CheckInManager.CheckIn->PersonAccess.Find.personId
on CheckInManager.CheckIn
call holder = BookingAccess.Holder
call PersonAccess.Find(personId: holder)

// derive:InvoicingEngine.Compose->BillingAccess.CreateInvoice.lines
on InvoicingEngine.Compose
call lines = BookingAccess.Lines
call BillingAccess.CreateInvoice(lines: lines)

// derive:SeatingEngine.Assign->BookingAccess.AssignSeats.seats
on SeatingEngine.Assign
call seats = EventAccess.FreeSeats
call BookingAccess.AssignSeats(seats: seats)
```

Rules with no DSL text:

- `derive:EventManager.ListUpcoming->EventAccess.SessionsAfter.moment` — `_clock.Now(…)` has no certain form in the DSL.
- `derive:InvoicingEngine.Compose->BillingAccess.CreateInvoice.issuedOn` — `_clock.Today(…)` has no certain form in the DSL.

## Needs attention

Nothing.
