---
type: "Model"
id: "HarbourEvents.Data.WaitlistEntry"
kind: "model"
role: "Entity"
codebase: "harbour_events"
description: "Entity WaitlistEntry: 3 properties; table booking.waitlist_entry"
---

# `WaitlistEntry` — Entity

[Summary](../summary.md) · [view](../view.html#m=WaitlistEntry)

- Type: `HarbourEvents.Data.WaitlistEntry` (class) at `Data/Entities.cs:19`
- Role: Entity — declared: an EF Core entity (id `role:WaitlistEntry`)
- Entity stored in [`booking.waitlist_entry`](../../../data-stores/harbour_events/tables/booking.waitlist_entry.md) — declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:26; match exact

## Properties

| Property | Type | Required | Access | Default | Attributes | Column |
|---|---|---|---|---|---|---|
| `Id` | `long` | — | get set | — | — | `id` (inferred: same name ignoring case and underscores) |
| `EventId` | `long` | — | get set | — | — | `event_id` (inferred: same name ignoring case and underscores) |
| `PersonId` | `long` | — | get set | — | — | `person_id` (inferred: same name ignoring case and underscores) |

## Exchanged

Not in a component signature: reached through another model's properties, or an entity.
