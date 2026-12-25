---
type: "Entity"
kind: "entity-domain"
id: "CheckIn"
codebase: "harbour_events"
description: "State rules of CheckIn: 0 state properties, 1 rules"
---

# `CheckIn` — state rules

Model: [`CheckIn`](../../../components/harbour_events/models/CheckIn.md) in the components layer.

## Implicit side effects

<a id="r=side-effect:CheckIn.created_at@default"></a>
### `side-effect:CheckIn.created_at@default`

- Explanation: The database sets `created_at` to `now()` when an insert gives no value.
- Provenance: **declared**
- DSL:

  ```text
  on CheckIn.insert
  when !has(CheckIn.created_at)
  set CheckIn.created_at = now()
  ```

- Effect: database default now()
- Governs: column `booking.check_in.created_at`
- Enforced at:
  - `booking.check_in` default of created_at — `now()` (declared)
