---
type: "Component"
id: "HarbourEvents.Access.BillingAccess"
kind: "component"
role: "ResourceAccess"
codebase: "harbour_events"
description: "ResourceAccess BillingAccess: operations, calls and links"
---

# `BillingAccess` — ResourceAccess

[Summary](../summary.md) · [view](../view.html#c=BillingAccess)

- Type: `HarbourEvents.Access.BillingAccess` (class) at `Access/BillingAccess.cs:13`
- Role: ResourceAccess — inferred: name ends in Access (id `role:BillingAccess`)
- Dependencies: `HarbourDbContext`

## Service contract

- `Task<InvoiceDto> CreateInvoice(long bookingId, IReadOnlyList<BookingLineDto> lines, DateOnly issuedOn)` — `IBillingAccess` · `Access/BillingAccess.cs:8` · declared · models [`BookingLineDto`](../models/BookingLineDto.md), [`InvoiceDto`](../models/InvoiceDto.md)
- `Task AddPayment(PaymentRequest request, PaymentReceipt receipt)` — `IBillingAccess` · `Access/BillingAccess.cs:9` · declared · models [`PaymentReceipt`](../models/PaymentReceipt.md), [`PaymentRequest`](../models/PaymentRequest.md)
- `Task AddRefund(RefundRequest request)` — `IBillingAccess` · `Access/BillingAccess.cs:10` · declared · models [`RefundRequest`](../models/RefundRequest.md)

## Calls out

None.

## Calls in

| From | To | Provenance | Allowed | At | Id |
|---|---|---|---|---|---|
| `BillingManager.RecordPayment` | `BillingAccess.AddPayment` | declared: registered at Program.cs:18 | yes | `Managers/BillingManager.cs:38` | `call:BillingManager.RecordPayment->BillingAccess.AddPayment` |
| `BillingManager.Refund` | `BillingAccess.AddRefund` | declared: registered at Program.cs:18 | yes | `Managers/BillingManager.cs:45` | `call:BillingManager.Refund->BillingAccess.AddRefund` |
| `InvoicingEngine.Compose` | `BillingAccess.CreateInvoice` | declared: registered at Program.cs:18 | yes | `Engines/InvoicingEngine.cs:28` | `call:InvoicingEngine.Compose->BillingAccess.CreateInvoice` |

## Data

| Entity | Table | Methods | Provenance | At | Id |
|---|---|---|---|---|---|
| `Invoice` | [`billing.invoice`](../../../data-stores/harbour_events/tables/billing.invoice.md) | CreateInvoice | declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:61; match exact | `Access/BillingAccess.cs:25` | `data:BillingAccess->Invoice` |
| `InvoiceLine` | [`billing.invoice_line`](../../../data-stores/harbour_events/tables/billing.invoice_line.md) | CreateInvoice | declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:66; match exact | `Access/BillingAccess.cs:26` | `data:BillingAccess->InvoiceLine` |
| `Payment` | [`billing.payment`](../../../data-stores/harbour_events/tables/billing.payment.md) | AddPayment | declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:71; match exact | `Access/BillingAccess.cs:33` | `data:BillingAccess->Payment` |
| `Refund` | [`billing.refund`](../../../data-stores/harbour_events/tables/billing.refund.md) | AddRefund | inferred: fluent mapping at Data/HarbourDbContext.cs:28; match case-only | `Access/BillingAccess.cs:39` | `data:BillingAccess->Refund` |
