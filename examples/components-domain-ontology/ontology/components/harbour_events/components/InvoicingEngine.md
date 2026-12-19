---
type: "Component"
id: "HarbourEvents.Engines.InvoicingEngine"
kind: "component"
role: "Engine"
codebase: "harbour_events"
description: "Engine InvoicingEngine: operations, calls and links"
---

# `InvoicingEngine` — Engine

[Summary](../summary.md) · [view](../view.html#c=InvoicingEngine)

- Type: `HarbourEvents.Engines.InvoicingEngine` (class) at `Engines/InvoicingEngine.cs:12`
- Role: Engine — inferred: name ends in Engine (id `role:InvoicingEngine`)
- Dependencies: `IBillingAccess`, `IBookingAccess`, `IClockUtility`

## Service contract

- `Task<InvoiceDto> Compose(long bookingId)` — `IInvoicingEngine` · `Engines/InvoicingEngine.cs:9` · declared · models [`InvoiceDto`](../models/InvoiceDto.md)

## Calls out

| From | To | Provenance | Allowed | At | Id |
|---|---|---|---|---|---|
| `InvoicingEngine.Compose` | `BillingAccess.CreateInvoice` | declared: registered at Program.cs:18 | yes | `Engines/InvoicingEngine.cs:28` | `call:InvoicingEngine.Compose->BillingAccess.CreateInvoice` |
| `InvoicingEngine.Compose` | `BookingAccess.Lines` | declared: registered at Program.cs:16 | yes | `Engines/InvoicingEngine.cs:27` | `call:InvoicingEngine.Compose->BookingAccess.Lines` |
| `InvoicingEngine.Compose` | `ClockUtility.Today` | declared: registered at Program.cs:20 | yes | `Engines/InvoicingEngine.cs:28` | `call:InvoicingEngine.Compose->ClockUtility.Today` |

## Calls in

| From | To | Provenance | Allowed | At | Id |
|---|---|---|---|---|---|
| `BillingManager.Invoice` | `InvoicingEngine.Compose` | declared: registered at Program.cs:15 | yes | `Managers/BillingManager.cs:31` | `call:BillingManager.Invoice->InvoicingEngine.Compose` |
