---
type: "Entity"
kind: "entity-domain"
id: "BookingLine"
codebase: "harbour_events"
description: "State rules of BookingLine: 0 state properties, 1 rules"
---

# `BookingLine` — state rules

Model: [`BookingLine`](../../../components/harbour_events/models/BookingLine.md) in the components layer.

## Implicit side effects

<a id="r=side-effect:BookingLine.created_at@default"></a>
### `side-effect:BookingLine.created_at@default`

- Explanation: The database sets `created_at` to `now()` when an insert gives no value.
- Provenance: **declared**
- DSL:

  ```text
  on BookingLine.insert
  when !has(BookingLine.created_at)
  set BookingLine.created_at = now()
  ```

- Effect: database default now()
- Governs: column `booking.booking_line.created_at`
- Enforced at:
  - `booking.booking_line` default of created_at — `now()` (declared)
