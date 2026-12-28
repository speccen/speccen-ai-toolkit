---
type: "Component"
id: "HarbourEvents.Access.EventAccess"
kind: "component"
role: "ResourceAccess"
codebase: "harbour_events"
description: "ResourceAccess EventAccess: operations, calls and links"
---

# `EventAccess` — ResourceAccess

[Summary](../summary.md) · [view](../view.html#c=EventAccess)

- Type: `HarbourEvents.Access.EventAccess` (class) at `Access/EventAccess.cs:14`
- Role: ResourceAccess — inferred: name ends in Access (id `role:EventAccess`)
- Dependencies: `HarbourDbContext`

## Service contract

- `Task<object> CheapestTicketType(long eventId)` — `IEventAccess` · `Access/EventAccess.cs:8` · declared
- `Task<IReadOnlyList<SessionSummaryDto>> SessionsAfter(DateTimeOffset moment)` — `IEventAccess` · `Access/EventAccess.cs:9` · declared · models [`SessionSummaryDto`](../models/SessionSummaryDto.md)
- `Task SetStatus(long eventId, string status)` — `IEventAccess` · `Access/EventAccess.cs:10` · declared
- `Task<IReadOnlyList<long>> FreeSeats(long bookingId)` — `IEventAccess` · `Access/EventAccess.cs:11` · declared

## Calls out

None.

## Calls in

| From | To | Provenance | Allowed | At | Id |
|---|---|---|---|---|---|
| `BookingManager.Book` | `EventAccess.CheapestTicketType` | declared: registered at Program.cs:17 | yes | `Managers/BookingManager.cs:35` | `call:BookingManager.Book->EventAccess.CheapestTicketType` |
| `CateringManager.RepeatForSeason` | `EventAccess.FreeSeats` | declared: registered at Program.cs:17, through Lazy<IEventAccess> | yes | `Managers/CateringManager.cs:122` | `call:CateringManager.RepeatForSeason->EventAccess.FreeSeats` |
| `EventManager.ListUpcoming` | `EventAccess.SessionsAfter` | declared: registered at Program.cs:17 | yes | `Managers/EventManager.cs:24` | `call:EventManager.ListUpcoming->EventAccess.SessionsAfter` |
| `EventManager.Publish` | `EventAccess.SetStatus` | declared: registered at Program.cs:17 | yes | `Managers/EventManager.cs:26` | `call:EventManager.Publish->EventAccess.SetStatus` |
| `SeatingEngine.Assign` | `EventAccess.FreeSeats` | declared: registered at Program.cs:17 | yes | `Engines/SeatingEngine.cs:24` | `call:SeatingEngine.Assign->EventAccess.FreeSeats` |

## Data

| Entity | Table | Methods | Provenance | At | Id |
|---|---|---|---|---|---|
| `Event` | [`events.event`](../../../data-stores/harbour_events/tables/events.event.md) | SetStatus | declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:41; match exact | `Access/EventAccess.cs:32` | `data:EventAccess->Event` |
| `Seat` | [`events.seat`](../../../data-stores/harbour_events/tables/events.seat.md) | FreeSeats | declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:56; match exact | `Access/EventAccess.cs:40` | `data:EventAccess->Seat` |
| `Session` | [`events.session`](../../../data-stores/harbour_events/tables/events.session.md) | SessionsAfter | declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:46; match exact | `Access/EventAccess.cs:27` | `data:EventAccess->Session` |
| `Speaker` | `core.Speakers` | FreeSeats | inferred: EF Core convention: the DbSet name Speakers; match unmatched | `Access/EventAccess.cs:39` | `data:EventAccess->Speaker` |
| `TicketType` | [`events.ticket_type`](../../../data-stores/harbour_events/tables/events.ticket_type.md) | CheapestTicketType | declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:51; match exact | `Access/EventAccess.cs:24` | `data:EventAccess->TicketType` |
