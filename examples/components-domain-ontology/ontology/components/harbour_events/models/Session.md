---
type: "Model"
id: "HarbourEvents.Data.Session"
kind: "model"
role: "Entity"
codebase: "harbour_events"
description: "Entity Session: 3 properties; table events.session"
---

# `Session` — Entity

[Summary](../summary.md) · [view](../view.html#m=Session)

- Type: `HarbourEvents.Data.Session` (class) at `Data/Entities.cs:26`
- Role: Entity — declared: an EF Core entity (id `role:Session`)
- Entity stored in [`events.session`](../../../data-stores/harbour_events/tables/events.session.md) — declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:46; match exact

## Properties

| Property | Type | Required | Access | Default | Attributes | Column |
|---|---|---|---|---|---|---|
| `Id` | `long` | — | get set | — | — | `id` (inferred: same name ignoring case and underscores) |
| `Title` | `string` | — | get set | `""` | — | `title` (inferred: same name ignoring case and underscores) |
| `StartsAt` | `DateTimeOffset` | — | get set | — | — | `starts_at` (inferred: same name ignoring case and underscores) |

## Exchanged

Not in a component signature: reached through another model's properties, or an entity.
