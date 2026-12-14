---
type: "Component"
id: "HarbourEvents.Clients.EventsController"
kind: "component"
role: "ClientApi"
codebase: "harbour_events"
description: "ClientApi EventsController: operations, calls and links"
---

# `EventsController` — ClientApi

[Summary](../summary.md) · [view](../view.html#c=EventsController)

- Type: `HarbourEvents.Clients.EventsController` (class) at `Clients/EventsController.cs:9`
- Role: ClientApi — inferred: name ends in Controller (id `role:EventsController`)
- Dependencies: `IEventManager`

## Service contract

Inferred: no codebase interface: public methods.

- `Task<IReadOnlyList<SessionSummaryDto>> Upcoming()` — no interface · `Clients/EventsController.cs:19` · inferred · models [`SessionSummaryDto`](../models/SessionSummaryDto.md)
- `Task Publish(long id)` — no interface · `Clients/EventsController.cs:22` · inferred

## Calls out

| From | To | Provenance | Allowed | At | Id |
|---|---|---|---|---|---|
| `EventsController.Publish` | `EventManager.Publish` | declared: registered at Program.cs:11 | yes | `Clients/EventsController.cs:22` | `call:EventsController.Publish->EventManager.Publish` |
| `EventsController.Upcoming` | `EventManager.ListUpcoming` | declared: registered at Program.cs:11 | yes | `Clients/EventsController.cs:19` | `call:EventsController.Upcoming->EventManager.ListUpcoming` |

## Calls in

None.
