---
type: "Entity"
kind: "entity-domain"
id: "Invoice"
codebase: "harbour_events"
description: "State rules of Invoice: 0 state properties, 2 rules"
---

# `Invoice` — state rules

Model: [`Invoice`](../../../components/harbour_events/models/Invoice.md) in the components layer.

## Cross-field invariants

<a id="r=invariant:Invoice@invoice_party_check"></a>
### `invariant:Invoice@invoice_party_check`

- Explanation: The database refuses a row of `billing.invoice` unless `((organisation_id IS NOT NULL) OR (booking_id IS NOT NULL))` is true.
- Provenance: **declared**
- DSL:

  ```text
  every Invoice:
    require organisation_id != null || booking_id != null else stop
  ```

- Statement (inferred): Each invoice names an organisation, a booking, or both.
- Condition: `((organisation_id IS NOT NULL) OR (booking_id IS NOT NULL))`
- Governs: column `billing.invoice.booking_id`, column `billing.invoice.organisation_id`, entity `Invoice`, table `billing.invoice`
- Enforced at:
  - `billing.invoice` invoice_party_check — `((organisation_id IS NOT NULL) OR (booking_id IS NOT NULL))` (declared)

## Implicit side effects

<a id="r=side-effect:Invoice.created_at@default"></a>
### `side-effect:Invoice.created_at@default`

- Explanation: The database sets `created_at` to `now()` when an insert gives no value.
- Provenance: **declared**
- DSL:

  ```text
  on Invoice.insert
  when !has(Invoice.created_at)
  set Invoice.created_at = now()
  ```

- Effect: database default now()
- Governs: column `billing.invoice.created_at`
- Enforced at:
  - `billing.invoice` default of created_at — `now()` (declared)
