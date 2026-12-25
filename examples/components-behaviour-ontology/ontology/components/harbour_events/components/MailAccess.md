---
type: "Component"
id: "HarbourEvents.Access.MailAccess"
kind: "component"
role: "ResourceAccess"
codebase: "harbour_events"
description: "ResourceAccess MailAccess: operations, calls and links"
---

# `MailAccess` — ResourceAccess

[Summary](../summary.md) · [view](../view.html#c=MailAccess)

- Type: `HarbourEvents.Access.MailAccess` (class) at `Access/MailAccess.cs:12`
- Role: ResourceAccess — inferred: name ends in Access (id `role:MailAccess`)
- Dependencies: `HttpClient`

## Service contract

- `Task SendInvoice(InvoiceDto invoice)` — `IMailAccess` · `Access/MailAccess.cs:7` · declared · models [`InvoiceDto`](../models/InvoiceDto.md)
- `Task SendCateringNotice(long eventId)` — `IMailAccess` · `Access/MailAccess.cs:8` · declared

## Calls out

None.

## Calls in

| From | To | Provenance | Allowed | At | Id |
|---|---|---|---|---|---|
| `BillingManager.Invoice` | `MailAccess.SendInvoice` | declared: registered at Program.cs:25 | yes | `Managers/BillingManager.cs:32` | `call:BillingManager.Invoice->MailAccess.SendInvoice` |
| `CateringManager.Order` | `MailAccess.SendCateringNotice` | declared: registered at Program.cs:25 | yes | `Managers/CateringManager.cs:84` | `call:CateringManager.Order->MailAccess.SendCateringNotice` |
| `SeasonOrderedHandler.Handle` | `MailAccess.SendCateringNotice` | declared: registered at Program.cs:25 | yes | `Managers/CateringManager.cs:41` | `call:SeasonOrderedHandler.Handle->MailAccess.SendCateringNotice` |

## External APIs

| API | Host | Methods | Provenance | At | Id |
|---|---|---|---|---|---|
| `MailAccess` | — | SendInvoice, SendCateringNotice | declared: typed client registered at Program.cs:25; base address not a literal in code | `Access/MailAccess.cs:23` | `api:MailAccess->MailAccess` |
