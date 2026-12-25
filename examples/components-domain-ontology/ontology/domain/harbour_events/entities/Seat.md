---
type: "Entity"
kind: "entity-domain"
id: "Seat"
codebase: "harbour_events"
description: "State rules of Seat: 0 state properties, 2 rules"
---

# `Seat` — state rules

Model: [`Seat`](../../../components/harbour_events/models/Seat.md) in the components layer.

## Implicit side effects

<a id="r=side-effect:Seat.Accessible@default"></a>
### `side-effect:Seat.Accessible@default`

- Explanation: The database sets `accessible` to `false` when an insert gives no value.
- Provenance: **declared**
- DSL:

  ```text
  on Seat.insert
  when !has(Seat.Accessible)
  set Seat.Accessible = false
  ```

- Effect: database default false
- Governs: column `events.seat.accessible`
- Enforced at:
  - `events.seat` default of accessible — `false` (declared)

<a id="r=side-effect:Seat.created_at@default"></a>
### `side-effect:Seat.created_at@default`

- Explanation: The database sets `created_at` to `now()` when an insert gives no value.
- Provenance: **declared**
- DSL:

  ```text
  on Seat.insert
  when !has(Seat.created_at)
  set Seat.created_at = now()
  ```

- Effect: database default now()
- Governs: column `events.seat.created_at`
- Enforced at:
  - `events.seat` default of created_at — `now()` (declared)
