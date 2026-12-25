---
type: "Entity"
kind: "entity-domain"
id: "TicketType"
codebase: "harbour_events"
description: "State rules of TicketType: 0 state properties, 1 rules"
---

# `TicketType` — state rules

Model: [`TicketType`](../../../components/harbour_events/models/TicketType.md) in the components layer.

## Implicit side effects

<a id="r=side-effect:TicketType.created_at@default"></a>
### `side-effect:TicketType.created_at@default`

- Explanation: The database sets `created_at` to `now()` when an insert gives no value.
- Provenance: **declared**
- DSL:

  ```text
  on TicketType.insert
  when !has(TicketType.created_at)
  set TicketType.created_at = now()
  ```

- Effect: database default now()
- Governs: column `events.ticket_type.created_at`
- Enforced at:
  - `events.ticket_type` default of created_at — `now()` (declared)
