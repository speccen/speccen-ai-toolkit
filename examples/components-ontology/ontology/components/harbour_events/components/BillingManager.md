---
type: "Component"
id: "HarbourEvents.Managers.BillingManager"
kind: "component"
role: "Manager"
codebase: "harbour_events"
description: "Manager BillingManager: operations, calls and links"
---

# `BillingManager` — Manager

[Summary](../summary.md) · [view](../view.html#c=BillingManager)

- Type: `HarbourEvents.Managers.BillingManager` (class) at `Managers/BillingManager.cs:13`
- Role: Manager — inferred: name ends in Manager (id `role:BillingManager`)
- Dependencies: `IBillingAccess`, `IInvoicingEngine`, `IMailAccess`, `IPaymentGatewayAccess`

## Operations

### Invoice

`Managers/BillingManager.cs:28`

- Reaches: `BillingAccess.CreateInvoice`, `BookingAccess.Lines`, `ClockUtility.Today`, `InvoicingEngine.Compose`, `MailAccess.SendInvoice`
- Tables: `billing.invoice`, `billing.invoice_line`, `booking.booking_line`
- External APIs: `MailAccess`

### RecordPayment

`Managers/BillingManager.cs:34`

- Reaches: `BillingAccess.AddPayment`, `PaymentGatewayAccess.Capture`
- Tables: `billing.payment`
- External APIs: `PaymentGateway`

### Refund

`Managers/BillingManager.cs:40`

- Reaches: `BillingAccess.AddRefund`, `PaymentGatewayAccess.Refund`
- Tables: `billing.refund`
- External APIs: `PaymentGateway`

## Calls out

| From | To | Provenance | Allowed | At | Id |
|---|---|---|---|---|---|
| `BillingManager.Invoice` | `InvoicingEngine.Compose` | declared: registered at Program.cs:15 | yes | `Managers/BillingManager.cs:30` | `call:BillingManager.Invoice->InvoicingEngine.Compose` |
| `BillingManager.Invoice` | `MailAccess.SendInvoice` | declared: registered at Program.cs:25 | yes | `Managers/BillingManager.cs:31` | `call:BillingManager.Invoice->MailAccess.SendInvoice` |
| `BillingManager.RecordPayment` | `BillingAccess.AddPayment` | declared: registered at Program.cs:18 | yes | `Managers/BillingManager.cs:37` | `call:BillingManager.RecordPayment->BillingAccess.AddPayment` |
| `BillingManager.RecordPayment` | `PaymentGatewayAccess.Capture` | inferred: only implementer of IPaymentGatewayAccess (not registered) | yes | `Managers/BillingManager.cs:36` | `call:BillingManager.RecordPayment->PaymentGatewayAccess.Capture` |
| `BillingManager.Refund` | `BillingAccess.AddRefund` | declared: registered at Program.cs:18 | yes | `Managers/BillingManager.cs:43` | `call:BillingManager.Refund->BillingAccess.AddRefund` |
| `BillingManager.Refund` | `PaymentGatewayAccess.Refund` | inferred: only implementer of IPaymentGatewayAccess (not registered) | yes | `Managers/BillingManager.cs:42` | `call:BillingManager.Refund->PaymentGatewayAccess.Refund` |

## Calls in

| From | To | Provenance | Allowed | At | Id |
|---|---|---|---|---|---|
| `BookingManager.Book` | `BillingManager.Invoice` | declared: registered at Program.cs:12 | **no** | `Managers/BookingManager.cs:38` | `call:BookingManager.Book->BillingManager.Invoice` |
