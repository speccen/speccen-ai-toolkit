---
type: "Component"
id: "HarbourEvents.Managers.EventManager"
kind: "component"
role: "Manager"
codebase: "harbour_events"
description: "Manager EventManager: operations, calls and links"
---

# `EventManager` — Manager

[Summary](../summary.md) · [view](../view.html#c=EventManager)

- Type: `HarbourEvents.Managers.EventManager` (class) at `Managers/EventManager.cs:13`
- Role: Manager — inferred: name ends in Manager (id `role:EventManager`)
- Dependencies: `IClockUtility`, `IEventAccess`

## Service contract

- `Task<IReadOnlyList<SessionSummaryDto>> ListUpcoming()` — `IEventManager` · `Managers/EventManager.cs:9` · declared · models [`SessionSummaryDto`](../models/SessionSummaryDto.md)
- `Task Publish(long eventId)` — `IEventManager` · `Managers/EventManager.cs:10` · declared

## Operations

### ListUpcoming

`Managers/EventManager.cs:24`

- Signature: `Task<IReadOnlyList<SessionSummaryDto>> ListUpcoming()`
- Contract: `IEventManager.ListUpcoming`
- Takes: —
- Returns: [`SessionSummaryDto`](../models/SessionSummaryDto.md)
- Reaches: `ClockUtility.Now`, `EventAccess.SessionsAfter`
- Tables: `events.session`
- External APIs: none

### Publish

`Managers/EventManager.cs:26`

- Signature: `Task Publish(long eventId)`
- Contract: `IEventManager.Publish`
- Takes: —
- Returns: —
- Reaches: `EventAccess.SetStatus`
- Tables: `events.event`
- External APIs: none

## Calls out

| From | To | Provenance | Allowed | At | Id |
|---|---|---|---|---|---|
| `EventManager.ListUpcoming` | `ClockUtility.Now` | declared: registered at Program.cs:20 | yes | `Managers/EventManager.cs:24` | `call:EventManager.ListUpcoming->ClockUtility.Now` |
| `EventManager.ListUpcoming` | `EventAccess.SessionsAfter` | declared: registered at Program.cs:17 | yes | `Managers/EventManager.cs:24` | `call:EventManager.ListUpcoming->EventAccess.SessionsAfter` |
| `EventManager.Publish` | `EventAccess.SetStatus` | declared: registered at Program.cs:17 | yes | `Managers/EventManager.cs:26` | `call:EventManager.Publish->EventAccess.SetStatus` |

## Calls in

| From | To | Provenance | Allowed | At | Id |
|---|---|---|---|---|---|
| `EventsController.Publish` | `EventManager.Publish` | declared: registered at Program.cs:11 | yes | `Clients/EventsController.cs:22` | `call:EventsController.Publish->EventManager.Publish` |
| `EventsController.Upcoming` | `EventManager.ListUpcoming` | declared: registered at Program.cs:11 | yes | `Clients/EventsController.cs:19` | `call:EventsController.Upcoming->EventManager.ListUpcoming` |
