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

### `invariant:Invoice@invoice_party_check`

- Provenance: **declared**
- Condition: `((organisation_id IS NOT NULL) OR (booking_id IS NOT NULL))`
- Governs: column `billing.invoice.booking_id`, column `billing.invoice.organisation_id`, entity `Invoice`, table `billing.invoice`
- Enforced at:
  - `billing.invoice` invoice_party_check — `((organisation_id IS NOT NULL) OR (booking_id IS NOT NULL))` (declared)

## Implicit side effects

### `side-effect:Invoice.created_at@default`

- Provenance: **declared**
- Effect: database default now()
- Governs: column `billing.invoice.created_at`
- Enforced at:
  - `billing.invoice` default of created_at — `now()` (declared)
