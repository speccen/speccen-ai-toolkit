---
type: "Component"
id: "HarbourEvents.Engines.SeatingEngine"
kind: "component"
role: "Engine"
codebase: "harbour_events"
description: "Engine SeatingEngine: operations, calls and links"
---

# `SeatingEngine` — Engine

[Summary](../summary.md) · [view](../view.html#c=SeatingEngine)

- Type: `HarbourEvents.Engines.SeatingEngine` (class) at `Engines/SeatingEngine.cs:11`
- Role: Engine — inferred: name ends in Engine (id `role:SeatingEngine`)
- Dependencies: `IBookingAccess`, `IEventAccess`

## Service contract

- `Task Assign(long bookingId)` — `ISeatingEngine` · `Engines/SeatingEngine.cs:7` · declared

## Calls out

| From | To | Provenance | Allowed | At | Id |
|---|---|---|---|---|---|
| `SeatingEngine.Assign` | `BookingAccess.AssignSeats` | declared: registered at Program.cs:16 | yes | `Engines/SeatingEngine.cs:25` | `call:SeatingEngine.Assign->BookingAccess.AssignSeats` |
| `SeatingEngine.Assign` | `EventAccess.FreeSeats` | declared: registered at Program.cs:17 | yes | `Engines/SeatingEngine.cs:24` | `call:SeatingEngine.Assign->EventAccess.FreeSeats` |

## Calls in

| From | To | Provenance | Allowed | At | Id |
|---|---|---|---|---|---|
| `BookingManager.Book` | `SeatingEngine.Assign` | inferred: only implementer of ISeatingEngine (not registered) | yes | `Managers/BookingManager.cs:40` | `call:BookingManager.Book->SeatingEngine.Assign` |
