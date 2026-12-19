---
type: "Model"
id: "HarbourEvents.Data.Speaker"
kind: "model"
role: "Entity"
codebase: "harbour_events"
description: "Entity Speaker: 2 properties; table core.Speakers"
---

# `Speaker` — Entity

[Summary](../summary.md) · [view](../view.html#m=Speaker)

- Type: `HarbourEvents.Data.Speaker` (class) at `Data/Entities.cs:31`
- Role: Entity — declared: an EF Core entity (id `role:Speaker`)
- Entity stored in `core.Speakers` — inferred: EF Core convention: the DbSet name Speakers; match unmatched

## Properties

| Property | Type | Required | Access | Default | Attributes | Column |
|---|---|---|---|---|---|---|
| `SessionId` | `long` | — | get set | — | — | — |
| `PersonId` | `long` | — | get set | — | — | — |

## Exchanged

Not in a component signature: reached through another model's properties, or an entity.
