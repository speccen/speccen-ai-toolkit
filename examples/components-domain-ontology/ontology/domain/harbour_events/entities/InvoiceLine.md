---
type: "Entity"
kind: "entity-domain"
id: "InvoiceLine"
codebase: "harbour_events"
description: "State rules of InvoiceLine: 0 state properties, 1 rules"
---

# `InvoiceLine` — state rules

Model: [`InvoiceLine`](../../../components/harbour_events/models/InvoiceLine.md) in the components layer.

## Implicit side effects

<a id="r=side-effect:InvoiceLine.created_at@default"></a>
### `side-effect:InvoiceLine.created_at@default`

- Explanation: The database sets `created_at` to `now()` when an insert gives no value.
- Provenance: **declared**
- DSL:

  ```text
  on InvoiceLine.insert
  when !has(InvoiceLine.created_at)
  set InvoiceLine.created_at = now()
  ```

- Effect: database default now()
- Governs: column `billing.invoice_line.created_at`
- Enforced at:
  - `billing.invoice_line` default of created_at — `now()` (declared)
