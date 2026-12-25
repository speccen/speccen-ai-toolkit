---
type: "Operation"
kind: "ontology-behaviour"
codebase: "harbour_events"
operation: "BillingManager.Invoice"
description: "How BillingManager.Invoice behaves: 3 integration rules, 12 rules and constraints in play"
---

# BillingManager.Invoice

[Summary](../summary.md) · [Component](../../../components/harbour_events/components/BillingManager.md)

`BillingManager.Invoice` reaches 5 component methods. `InvoicingEngine.Compose` passes `_clock.Today()` to `BillingAccess.CreateInvoice` as `issuedOn`. The caller calculates the value. `InvoicingEngine.Compose` passes `lines` to `BillingAccess.CreateInvoice` as `lines`. The value comes from `BookingAccess.Lines`. `BillingManager.Invoice` passes `invoice` to `MailAccess.SendInvoice` as `invoice`. The value comes from `InvoicingEngine.Compose`. It reaches the tables `billing.invoice`, `billing.invoice_line` and `booking.booking_line`. 4 domain rules and 8 data-store constraints are in play.

## Steps

- calls [`InvoicingEngine.Compose`](../../../components/harbour_events/components/InvoicingEngine.md) at `Managers/BillingManager.cs:31`
  - calls [`BookingAccess.Lines`](../../../components/harbour_events/components/BookingAccess.md) at `Engines/InvoicingEngine.cs:27`
  - calls [`BillingAccess.CreateInvoice`](../../../components/harbour_events/components/BillingAccess.md) at `Engines/InvoicingEngine.cs:28` · `derive:InvoicingEngine.Compose->BillingAccess.CreateInvoice.issuedOn` · `derive:InvoicingEngine.Compose->BillingAccess.CreateInvoice.lines`
  - calls [`ClockUtility.Today`](../../../components/harbour_events/components/ClockUtility.md) at `Engines/InvoicingEngine.cs:28`
- calls [`MailAccess.SendInvoice`](../../../components/harbour_events/components/MailAccess.md) at `Managers/BillingManager.cs:32` · `derive:BillingManager.Invoice->MailAccess.SendInvoice.invoice`

## Rules triggering the behaviour

| Rule | Kind | Explanation | Where | Provenance | Depends on | Statement |
|---|---|---|---|---|---|---|
| `derive:InvoicingEngine.Compose->BillingAccess.CreateInvoice.issuedOn` | derive | `InvoicingEngine.Compose` passes `_clock.Today()` to `BillingAccess.CreateInvoice` as `issuedOn`. The caller calculates the value. | `Engines/InvoicingEngine.cs:28` (declared) | declared | — | — |
| `derive:InvoicingEngine.Compose->BillingAccess.CreateInvoice.lines` | derive | `InvoicingEngine.Compose` passes `lines` to `BillingAccess.CreateInvoice` as `lines`. The value comes from `BookingAccess.Lines`. | `Engines/InvoicingEngine.cs:28` (declared) | declared | — | — |
| `derive:BillingManager.Invoice->MailAccess.SendInvoice.invoice` | derive | `BillingManager.Invoice` passes `invoice` to `MailAccess.SendInvoice` as `invoice`. The value comes from `InvoicingEngine.Compose`. | `Managers/BillingManager.cs:32` (declared) | declared | — | — |

## Rules in the DSL

```text
// derive:InvoicingEngine.Compose->BillingAccess.CreateInvoice.lines
on InvoicingEngine.Compose
call lines = BookingAccess.Lines
call BillingAccess.CreateInvoice(lines: lines)

// derive:BillingManager.Invoice->MailAccess.SendInvoice.invoice
on BillingManager.Invoice
call invoice = InvoicingEngine.Compose
call MailAccess.SendInvoice(invoice: invoice)
```

Rules with no DSL text:

- `derive:InvoicingEngine.Compose->BillingAccess.CreateInvoice.issuedOn` — `_clock.Today(…)` has no certain form in the DSL.

## Conditions and constraints

| Source | Condition or constraint | Where | Provenance |
|---|---|---|---|
| [`billing.invoice`](../../../data-stores/harbour_events/tables/billing.invoice.md) check `invoice_party_check` | `((organisation_id IS NOT NULL) OR (booking_id IS NOT NULL))` | database | inferred — the chain reaches its table |
| [`billing.invoice`](../../../data-stores/harbour_events/tables/billing.invoice.md) unique `invoice_number_key` | `number` | database | inferred — the chain reaches its table |
| [`billing.invoice`](../../../data-stores/harbour_events/tables/billing.invoice.md) foreign key `invoice_booking_id_fkey` | `(booking_id) → booking.booking (id)` | database | inferred — the chain reaches its table |
| [`billing.invoice`](../../../data-stores/harbour_events/tables/billing.invoice.md) foreign key `invoice_organisation_id_fkey` | `(organisation_id) → core.organisation (id)` | database | inferred — the chain reaches its table |
| [`billing.invoice_line`](../../../data-stores/harbour_events/tables/billing.invoice_line.md) foreign key `invoice_line_invoice_id_fkey` | `(invoice_id) → billing.invoice (id)` | database | inferred — the chain reaches its table |
| [`booking.booking_line`](../../../data-stores/harbour_events/tables/booking.booking_line.md) check `booking_line_quantity_check` | `(quantity > 0)` | database | inferred — the chain reaches its table |
| [`booking.booking_line`](../../../data-stores/harbour_events/tables/booking.booking_line.md) foreign key `booking_line_booking_id_fkey` | `(booking_id) → booking.booking (id)` | database | inferred — the chain reaches its table |
| [`booking.booking_line`](../../../data-stores/harbour_events/tables/booking.booking_line.md) foreign key `booking_line_ticket_type_id_fkey` | `(ticket_type_id) → events.ticket_type (id)` | database | inferred — the chain reaches its table |

## Invariants in play

| Domain rule | Kind | Link provenance | Why it is in play |
|---|---|---|---|
| [`invariant:Invoice@invoice_party_check`](../../../domain/harbour_events/entities/Invoice.md#r=invariant%3AInvoice%40invoice_party_check) | invariant | inferred | the chain reaches its table |
| [`side-effect:BookingLine.created_at@default`](../../../domain/harbour_events/entities/BookingLine.md#r=side-effect%3ABookingLine.created_at%40default) | side-effect | inferred | the chain reaches its table |
| [`side-effect:Invoice.created_at@default`](../../../domain/harbour_events/entities/Invoice.md#r=side-effect%3AInvoice.created_at%40default) | side-effect | inferred | the chain reaches its table |
| [`side-effect:InvoiceLine.created_at@default`](../../../domain/harbour_events/entities/InvoiceLine.md#r=side-effect%3AInvoiceLine.created_at%40default) | side-effect | inferred | the chain reaches its table |

The domain rules are on the entity pages in [`domain/harbour_events/entities/`](../../../domain/harbour_events/entities/).
