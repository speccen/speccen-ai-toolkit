---
type: "Component"
id: "HarbourEvents.Clients.EventsController"
kind: "component"
role: "Client"
codebase: "harbour_events"
description: "Client EventsController: operations, calls and links"
---

# `EventsController` — Client

[Summary](../summary.md) · [view](../view.html#c=EventsController)

- Type: `HarbourEvents.Clients.EventsController` (class) at `Clients/EventsController.cs:8`
- Role: Client — inferred: name ends in Controller (id `role:EventsController`)
- Dependencies: `IEventManager`

## Calls out

| From | To | Provenance | Allowed | At | Id |
|---|---|---|---|---|---|
| `EventsController.Publish` | `EventManager.Publish` | declared: registered at Program.cs:11 | yes | `Clients/EventsController.cs:21` | `call:EventsController.Publish->EventManager.Publish` |
| `EventsController.Upcoming` | `EventManager.ListUpcoming` | declared: registered at Program.cs:11 | yes | `Clients/EventsController.cs:18` | `call:EventsController.Upcoming->EventManager.ListUpcoming` |

## Calls in

None.
