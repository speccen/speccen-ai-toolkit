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

### `side-effect:SeatAssignment.created_at@default`

- Provenance: **declared**
- Effect: database default now()
- Governs: column `booking.seat_assignment.created_at`
- Enforced at:
  - `booking.seat_assignment` default of created_at — `now()` (declared)
