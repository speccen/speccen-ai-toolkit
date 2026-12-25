---
type: "Entity"
kind: "entity-domain"
id: "Refund"
codebase: "harbour_events"
description: "State rules of Refund: 0 state properties, 1 rules"
---

# `Refund` — state rules

Model: [`Refund`](../../../components/harbour_events/models/Refund.md) in the components layer.

## Implicit side effects

<a id="r=side-effect:Refund.created_at@default"></a>
### `side-effect:Refund.created_at@default`

- Explanation: The database sets `created_at` to `now()` when an insert gives no value.
- Provenance: **declared**
- DSL:

  ```text
  on Refund.insert
  when !has(Refund.created_at)
  set Refund.created_at = now()
  ```

- Effect: database default now()
- Governs: column `billing.refund.created_at`
- Enforced at:
  - `billing.refund` default of created_at — `now()` (declared)
