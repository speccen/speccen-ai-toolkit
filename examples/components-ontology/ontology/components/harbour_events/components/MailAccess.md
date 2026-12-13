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

- Type: `HarbourEvents.Access.MailAccess` (class) at `Access/MailAccess.cs:9`
- Role: ResourceAccess — inferred: name ends in Access (id `role:MailAccess`)
- Dependencies: `HttpClient`

## Calls out

None.

## Calls in

| From | To | Provenance | Allowed | At | Id |
|---|---|---|---|---|---|
| `BillingManager.Invoice` | `MailAccess.SendInvoice` | declared: registered at Program.cs:25 | yes | `Managers/BillingManager.cs:31` | `call:BillingManager.Invoice->MailAccess.SendInvoice` |

## External APIs

| API | Host | Methods | Provenance | At | Id |
|---|---|---|---|---|---|
| `MailAccess` | — | SendInvoice | declared: typed client registered at Program.cs:25; base address not a literal in code | `Access/MailAccess.cs:20` | `api:MailAccess->MailAccess` |
