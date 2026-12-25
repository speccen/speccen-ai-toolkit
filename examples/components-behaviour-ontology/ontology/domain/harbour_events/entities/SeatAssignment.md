---
type: "Entity"
kind: "entity-domain"
id: "SeatAssignment"
codebase: "harbour_events"
description: "State rules of SeatAssignment: 0 state properties, 1 rules"
---

# `SeatAssignment` — state rules

Model: [`SeatAssignment`](../../../components/harbour_events/models/SeatAssignment.md) in the components layer.

## Implicit side effects

<a id="r=side-effect:SeatAssignment.created_at@default"></a>
### `side-effect:SeatAssignment.created_at@default`

- Explanation: The database sets `created_at` to `now()` when an insert gives no value.
- Provenance: **declared**
- DSL:

  ```text
  on SeatAssignment.insert
  when !has(SeatAssignment.created_at)
  set SeatAssignment.created_at = now()
  ```

- Effect: database default now()
- Governs: column `booking.seat_assignment.created_at`
- Enforced at:
  - `booking.seat_assignment` default of created_at — `now()` (declared)
