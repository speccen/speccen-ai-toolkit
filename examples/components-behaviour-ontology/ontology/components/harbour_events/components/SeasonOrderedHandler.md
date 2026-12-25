---
type: "Component"
id: "HarbourEvents.Managers.SeasonOrderedHandler"
kind: "component"
role: "Manager"
codebase: "harbour_events"
description: "Manager SeasonOrderedHandler: operations, calls and links"
---

# `SeasonOrderedHandler` — Manager

[Summary](../summary.md) · [view](../view.html#c=SeasonOrderedHandler)

- Type: `HarbourEvents.Managers.SeasonOrderedHandler` (class) at `Managers/CateringManager.cs:30`
- Role: Manager — inferred: in folder Managers/ (id `role:SeasonOrderedHandler`)
- Dependencies: `IMailAccess`

## Service contract

Inferred: no codebase interface: public methods.

- `Task Handle(SeasonOrdered notification, CancellationToken cancellationToken)` — no interface · `Managers/CateringManager.cs:39` · inferred · models [`SeasonOrdered`](../models/SeasonOrdered.md)

## Operations

### Handle

`Managers/CateringManager.cs:39`

- Signature: `Task Handle(SeasonOrdered notification, CancellationToken cancellationToken)`
- Takes: [`SeasonOrdered`](../models/SeasonOrdered.md)
- Returns: —
- Reaches: `MailAccess.SendCateringNotice`
- Tables: none
- External APIs: `MailAccess`

## Calls out

| From | To | Provenance | Allowed | At | Id |
|---|---|---|---|---|---|
| `SeasonOrderedHandler.Handle` | `MailAccess.SendCateringNotice` | declared: registered at Program.cs:25 | yes | `Managers/CateringManager.cs:41` | `call:SeasonOrderedHandler.Handle->MailAccess.SendCateringNotice` |

## Calls in

None.
