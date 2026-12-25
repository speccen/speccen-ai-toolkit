---
type: "Entity"
kind: "entity-domain"
id: "Payment"
codebase: "harbour_events"
description: "State rules of Payment: 0 state properties, 1 rules"
---

# `Payment` — state rules

Model: [`Payment`](../../../components/harbour_events/models/Payment.md) in the components layer.

## Implicit side effects

<a id="r=side-effect:Payment.created_at@default"></a>
### `side-effect:Payment.created_at@default`

- Explanation: The database sets `created_at` to `now()` when an insert gives no value.
- Provenance: **declared**
- DSL:

  ```text
  on Payment.insert
  when !has(Payment.created_at)
  set Payment.created_at = now()
  ```

- Effect: database default now()
- Governs: column `billing.payment.created_at`
- Enforced at:
  - `billing.payment` default of created_at — `now()` (declared)
