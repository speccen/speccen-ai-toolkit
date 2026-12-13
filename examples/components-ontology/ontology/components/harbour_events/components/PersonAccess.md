---
type: "Component"
id: "HarbourEvents.Access.PersonAccess"
kind: "component"
role: "ResourceAccess"
codebase: "harbour_events"
description: "ResourceAccess PersonAccess: operations, calls and links"
---

# `PersonAccess` — ResourceAccess

[Summary](../summary.md) · [view](../view.html#c=PersonAccess)

- Type: `HarbourEvents.Access.PersonAccess` (class) at `Access/PersonAccess.cs:10`
- Role: ResourceAccess — inferred: name ends in Access (id `role:PersonAccess`)
- Dependencies: `HarbourDbContext`

## Service contract

- `Task<object?> Find(long personId)` — `IPersonAccess` · `Access/PersonAccess.cs:7` · declared

## Calls out

None.

## Calls in

| From | To | Provenance | Allowed | At | Id |
|---|---|---|---|---|---|
| `CheckInManager.CheckIn` | `PersonAccess.Find` | declared: registered at Program.cs:19 | yes | `Managers/CheckInManager.cs:24` | `call:CheckInManager.CheckIn->PersonAccess.Find` |

## Data

| Entity | Table | Methods | Provenance | At | Id |
|---|---|---|---|---|---|
| `Person` | [`core.person`](../../../data-stores/harbour_events/tables/core.person.md) | Find | declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:76; match exact | `Access/PersonAccess.cs:19` | `data:PersonAccess->Person` |
