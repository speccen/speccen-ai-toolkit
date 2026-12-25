---
type: "Summary"
kind: "ontology-behaviour"
codebase: "harbour_events"
description: "Integration rules of harbour_events: 35 rules on 16 operations"
---

# Behaviour — harbour_events

The integration rules of this codebase: the business rules that control how one component calls the next. Every rule lists where the code enforces it, with its provenance. A statement is an agent's sentence (`inferred`) until the person certifies the rule. Format: `speccen.ontology.rules/1` (`skills/arch/rule-model.md`). The fenced blocks give the same rules in the rule DSL (`skills/arch/rule-dsl.md`).

Read from `components.json` (SHA-256 `373ed1989dc40cc478fa09c3316448b7e553043b4d4b8b89d343067e499d979e`) and `domain.json` (SHA-256 `38142694e4a39eb4e7a0985be746100cb8ba839bfbfc68dd25d8280c6e456abd`).

| Rules | Gates | Routes | Rejects | Sequences | Derived arguments | Failures | Permissions | Operations | Needs attention |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 35 | 1 | 0 | 9 | 2 | 12 | 7 | 4 | 16 | 5 |

## Operations

| Operation | Rules | Tables | In play | Page |
|---|---:|---|---:|---|
| `BillingManager.Invoice` | 3 | `billing.invoice`, `billing.invoice_line`, `booking.booking_line` | 12 | [BillingManager.Invoice](operations/BillingManager.Invoice.md) |
| `BillingManager.RecordPayment` | 3 | `billing.payment` | 4 | [BillingManager.RecordPayment](operations/BillingManager.RecordPayment.md) |
| `BillingManager.Refund` | 1 | `billing.refund` | 3 | [BillingManager.Refund](operations/BillingManager.Refund.md) |
| `BookingManager.Book` | 11 | `billing.invoice`, `billing.invoice_line`, `booking.booking`, `booking.booking_line`, `booking.seat_assignment`, `core.Speakers`, `events.seat`, `events.ticket_type` | 32 | [BookingManager.Book](operations/BookingManager.Book.md) |
| `BookingManager.Cancel` | 0 | `booking.booking` | 8 | [BookingManager.Cancel](operations/BookingManager.Cancel.md) |
| `BookingManager.JoinWaitlist` | 0 | `booking.waitlist_entry` | 4 | [BookingManager.JoinWaitlist](operations/BookingManager.JoinWaitlist.md) |
| `CateringManager.Menus` | 1 | — | 0 | [CateringManager.Menus](operations/CateringManager.Menus.md) |
| `CateringManager.Order` | 4 | — | 0 | [CateringManager.Order](operations/CateringManager.Order.md) |
| `CateringManager.ChangeMenu` | 5 | — | 0 | [CateringManager.ChangeMenu](operations/CateringManager.ChangeMenu.md) |
| `CateringManager.Repeat` | 4 | — | 0 | [CateringManager.Repeat](operations/CateringManager.Repeat.md) |
| `CateringManager.RepeatForSeason` | 8 | — | 0 | [CateringManager.RepeatForSeason](operations/CateringManager.RepeatForSeason.md) |
| `CheckInManager.CheckIn` | 1 | `booking.booking`, `booking.check_in`, `core.person` | 13 | [CheckInManager.CheckIn](operations/CheckInManager.CheckIn.md) |
| `EventManager.ListUpcoming` | 1 | `events.session` | 3 | [EventManager.ListUpcoming](operations/EventManager.ListUpcoming.md) |
| `EventManager.Publish` | 0 | `events.event` | 8 | [EventManager.Publish](operations/EventManager.Publish.md) |
| `MenuCheck.EnsureOffered` | 0 | — | 0 | [MenuCheck.EnsureOffered](operations/MenuCheck.EnsureOffered.md) |
| `SeasonOrderedHandler.Handle` | 0 | — | 0 | [SeasonOrderedHandler.Handle](operations/SeasonOrderedHandler.Handle.md) |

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
| <a id="r=reject:CateringManager.ChangeMenu#634ceb5c"></a>`reject:CateringManager.ChangeMenu#634ceb5c` | `CateringManager.ChangeMenu` returns early when `found.IsFault` is true. Then it does not call `CateringAccess.Save`. | `Managers/CateringManager.cs:98` (declared) | declared |
| <a id="r=reject:CateringManager.Order#8ed6cac6"></a>`reject:CateringManager.Order#8ed6cac6` | `CateringManager.Order` returns early when `saved.IsFault` is true. Then it does not call `MailAccess.SendCateringNotice`. | `Managers/CateringManager.cs:79` (declared) | declared |
| <a id="r=reject:CateringManager.Repeat#634ceb5c"></a>`reject:CateringManager.Repeat#634ceb5c` | `CateringManager.Repeat` throws `InvalidOperationException` when `found.IsFault` is true. Then it does not call `CateringAccess.Save`. | `Managers/CateringManager.cs:111` (declared) | declared |
| <a id="r=reject:CateringManager.RepeatForSeason#0117bc2c"></a>`reject:CateringManager.RepeatForSeason#0117bc2c` | `CateringManager.RepeatForSeason` returns early when `seats.Count == 0` is true. Then it does not call `CateringAccess.Find`. | `Managers/CateringManager.cs:123` (declared) | declared |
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

// reject:CateringManager.ChangeMenu#634ceb5c
on CateringManager.ChangeMenu
require !found.IsFault else return found.Fault

// reject:CateringManager.Order#8ed6cac6
on CateringManager.Order
require !saved.IsFault else return saved.Fault

// reject:CateringManager.Repeat#634ceb5c
on CateringManager.Repeat
require !found.IsFault else throw InvalidOperationException

// reject:CateringManager.RepeatForSeason#0117bc2c
on CateringManager.RepeatForSeason
require seats.Count != 0 else return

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
| <a id="r=sequence:SeasonOrdered=&gt;SeasonOrderedHandler.Handle"></a>`sequence:SeasonOrdered=>SeasonOrderedHandler.Handle` | `CateringManager.RepeatForSeason` publishes `SeasonOrdered`. `SeasonOrderedHandler.Handle` handles it. The handler reaches `MailAccess.SendCateringNotice`. | `Managers/CateringManager.cs:136` (declared); `Managers/CateringManager.cs:30` (declared) | declared |

```text
// sequence:BookingManager.Book@catch#93feee0a
on BookingManager.Book
call SeatingEngine.Assign
  on exception NoSeatsLeftException:
    call BookingAccess.Cancel
    throw

// sequence:SeasonOrdered=>SeasonOrderedHandler.Handle
// CateringManager.RepeatForSeason publishes SeasonOrdered
on SeasonOrdered
call SeasonOrderedHandler.Handle
```

## Derived arguments

| Rule | Explanation | Where | Provenance |
|---|---|---|---|
| <a id="r=derive:BillingManager.Invoice-&gt;MailAccess.SendInvoice.invoice"></a>`derive:BillingManager.Invoice->MailAccess.SendInvoice.invoice` | `BillingManager.Invoice` passes `invoice` to `MailAccess.SendInvoice` as `invoice`. The value comes from `InvoicingEngine.Compose`. | `Managers/BillingManager.cs:32` (declared) | declared |
| <a id="r=derive:BillingManager.RecordPayment-&gt;BillingAccess.AddPayment.receipt"></a>`derive:BillingManager.RecordPayment->BillingAccess.AddPayment.receipt` | `BillingManager.RecordPayment` passes `receipt` to `BillingAccess.AddPayment` as `receipt`. The value comes from `PaymentGatewayAccess.Capture`. | `Managers/BillingManager.cs:38` (declared) | declared |
| <a id="r=derive:BookingManager.Book-&gt;BookingAccess.Create.price"></a>`derive:BookingManager.Book->BookingAccess.Create.price` | `BookingManager.Book` passes `price` to `BookingAccess.Create` as `price`. The value comes from `PricingEngine.Price`. | `Managers/BookingManager.cs:37` (declared) | declared |
| <a id="r=derive:BookingManager.Book-&gt;BookingAccess.Create.ticketType"></a>`derive:BookingManager.Book->BookingAccess.Create.ticketType` | `BookingManager.Book` passes `ticketType` to `BookingAccess.Create` as `ticketType`. The value comes from `EventAccess.CheapestTicketType`. | `Managers/BookingManager.cs:37` (declared) | declared |
| <a id="r=derive:BookingManager.Book-&gt;PricingEngine.Price.ticketType"></a>`derive:BookingManager.Book->PricingEngine.Price.ticketType` | `BookingManager.Book` passes `ticketType` to `PricingEngine.Price` as `ticketType`. The value comes from `EventAccess.CheapestTicketType`. | `Managers/BookingManager.cs:36` (declared) | declared |
| <a id="r=derive:CateringManager.ChangeMenu-&gt;CateringAccess.Save.order"></a>`derive:CateringManager.ChangeMenu->CateringAccess.Save.order` | `CateringManager.ChangeMenu` passes `found.Value! with { Menu = menu }` to `CateringAccess.Save` as `order`. The caller calculates the value. | `Managers/CateringManager.cs:101` (declared) | declared |
| <a id="r=derive:CateringManager.Repeat-&gt;CateringAccess.Save.order"></a>`derive:CateringManager.Repeat->CateringAccess.Save.order` | `CateringManager.Repeat` passes `found.Value! with { EventId = nextEventId }` to `CateringAccess.Save` as `order`. The caller calculates the value. | `Managers/CateringManager.cs:115` (declared) | declared |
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

- `derive:CateringManager.ChangeMenu->CateringAccess.Save.order` — `with` has no certain form in the DSL.
- `derive:CateringManager.Repeat->CateringAccess.Save.order` — `with` has no certain form in the DSL.
- `derive:EventManager.ListUpcoming->EventAccess.SessionsAfter.moment` — `_clock.Now(…)` has no certain form in the DSL.
- `derive:InvoicingEngine.Compose->BillingAccess.CreateInvoice.issuedOn` — `_clock.Today(…)` has no certain form in the DSL.

## Failures

| Rule | Explanation | Where | Provenance |
|---|---|---|---|
| <a id="r=failure:CateringManager.ChangeMenu-&gt;CateringAccess.Find@fault"></a>`failure:CateringManager.ChangeMenu->CateringAccess.Find@fault` | When `CateringAccess.Find` returns a fault, `CateringManager.ChangeMenu` returns it to its caller. | `Managers/CateringManager.cs:98` (declared) | declared |
| <a id="r=failure:CateringManager.ChangeMenu-&gt;CateringAccess.Save@fault"></a>`failure:CateringManager.ChangeMenu->CateringAccess.Save@fault` | When `CateringAccess.Save` returns a fault, `CateringManager.ChangeMenu` returns `CateringFault.MenuNotAvailable`. | `Managers/CateringManager.cs:102` (declared) | declared |
| <a id="r=failure:CateringManager.Order-&gt;CateringAccess.Save@fault"></a>`failure:CateringManager.Order->CateringAccess.Save@fault` | When `CateringAccess.Save` returns a fault, `CateringManager.Order` returns it to its caller. | `Managers/CateringManager.cs:79` (declared) | declared |
| <a id="r=failure:CateringManager.Order-&gt;MailAccess.SendCateringNotice@exception#91fe0980"></a>`failure:CateringManager.Order->MailAccess.SendCateringNotice@exception#91fe0980` | When `MailAccess.SendCateringNotice` throws `HttpRequestException`, `CateringManager.Order` ignores it and continues. | `Managers/CateringManager.cs:86` (declared) | declared |
| <a id="r=failure:CateringManager.Repeat-&gt;CateringAccess.Find@fault"></a>`failure:CateringManager.Repeat->CateringAccess.Find@fault` | When `CateringAccess.Find` returns a fault, `CateringManager.Repeat` throws `InvalidOperationException`. | `Managers/CateringManager.cs:111` (declared) | declared |
| <a id="r=failure:CateringManager.Repeat-&gt;CateringAccess.Save@fault"></a>`failure:CateringManager.Repeat->CateringAccess.Save@fault` | When `CateringAccess.Save` returns a fault, `CateringManager.Repeat` ignores it and continues. | `Managers/CateringManager.cs:115` (declared) | declared |
| <a id="r=failure:CateringManager.RepeatForSeason-&gt;CateringAccess.Find@fault"></a>`failure:CateringManager.RepeatForSeason->CateringAccess.Find@fault` | When `CateringAccess.Find` returns a fault, `CateringManager.RepeatForSeason` throws `InvalidOperationException`. | `Managers/CateringManager.cs:127` (declared) | declared |

```text
// failure:CateringManager.ChangeMenu->CateringAccess.Find@fault
on CateringManager.ChangeMenu
call CateringAccess.Find
  on fault:
    return fault

// failure:CateringManager.ChangeMenu->CateringAccess.Save@fault
on CateringManager.ChangeMenu
call CateringAccess.Save
  on fault:
    return CateringFault.MenuNotAvailable

// failure:CateringManager.Order->CateringAccess.Save@fault
on CateringManager.Order
call CateringAccess.Save
  on fault:
    return fault

// failure:CateringManager.Order->MailAccess.SendCateringNotice@exception#91fe0980
on CateringManager.Order
call MailAccess.SendCateringNotice
  on exception HttpRequestException:
    ignore

// failure:CateringManager.Repeat->CateringAccess.Find@fault
on CateringManager.Repeat
call CateringAccess.Find
  on fault:
    throw InvalidOperationException

// failure:CateringManager.Repeat->CateringAccess.Save@fault
on CateringManager.Repeat
call CateringAccess.Save
  on fault:
    ignore

// failure:CateringManager.RepeatForSeason->CateringAccess.Find@fault
on CateringManager.RepeatForSeason
call CateringAccess.Find
  on fault:
    throw InvalidOperationException
```

## Permissions

| Rule | Explanation | Where | Provenance |
|---|---|---|---|
| <a id="r=permission:CateringManager.ChangeMenu#97610c68"></a>`permission:CateringManager.ChangeMenu#97610c68` | `CateringManager.ChangeMenu` runs only when `user.Role == "Planner"` is true. If not, the caller gets `NotAuthorized`. | `Managers/CateringManager.cs:16` (declared) | declared |
| <a id="r=permission:CateringManager.Menus"></a>`permission:CateringManager.Menus` | Each caller can use `CateringManager.Menus`, also without a sign-in. | `Managers/CateringManager.cs:10` (declared) | declared |
| <a id="r=permission:CateringManager.Order#64dc0941"></a>`permission:CateringManager.Order#64dc0941` | `CateringManager.Order` runs only when `user.IsAuthenticated` is true. If not, the caller gets `NotAuthorized`. | `Managers/CateringManager.cs:13` (declared) | declared |
| <a id="r=permission:CateringManager.RepeatForSeason#97610c68"></a>`permission:CateringManager.RepeatForSeason#97610c68` | `CateringManager.RepeatForSeason` runs only when `user.Role == "Planner"` is true. If not, the caller gets `NotAuthorized`. | `Managers/CateringManager.cs:22` (declared) | declared |

```text
// permission:CateringManager.ChangeMenu#97610c68
on CateringManager.ChangeMenu
require user.Role == "Planner" else NotAuthorized

// permission:CateringManager.Menus
allow Anyone -> CateringManager.Menus

// permission:CateringManager.Order#64dc0941
on CateringManager.Order
require user.IsAuthenticated else NotAuthorized

// permission:CateringManager.RepeatForSeason#97610c68
on CateringManager.RepeatForSeason
require user.Role == "Planner" else NotAuthorized
```

## Needs attention

- `CateringManager.Order` at Managers/CateringManager.cs:86: `catch (HttpRequestException)` around `MailAccess.SendCateringNotice` calls no component and does not rethrow.
- `CateringManager.Repeat` at Managers/CateringManager.cs:115: does not look at the result of `CateringAccess.Save`, which can hold a fault.
- `CateringManager.Repeat` at Managers/CateringManager.cs:20 has no authorization attribute; 4 of 5 operations of `ICateringManager` have one.
- `CateringManager`: the components layer has no record of 1 component call of this class (through `Lazy<T>.Value`, on a component of a base class, or on a component that a method gets as an argument). The sequence diagrams show them; no rule covers them.
- `MenuCheck`: the components layer has no record of 1 component call of this class (through `Lazy<T>.Value`, on a component of a base class, or on a component that a method gets as an argument). The sequence diagrams show them; no rule covers them.
