---
id: "data-stores/harbour_events/billing.refund"
kind: "table"
type: "Table"
database: "harbour_events"
schema: "billing"
name: "refund"
row_estimate: 4110
description: "Table billing.refund: 8 columns"
---

# billing.refund

[Data store](../summary.md) · [Ontology index](../../../index.md)

table · 8 columns · rows (estimate): 4110

## Columns

| # | Column | Type | Null | Key | Default / expression | Description |
|---:|---|---|---|---|---|---|
| 1 | `id` | `bigint` | no | PK | identity always |  |
| 2 | `payment_id` | `bigint` | no | FK |  |  |
| 3 | `amount` | `numeric(12,2)` | no |  |  |  |
| 4 | `reason` | `text` | yes |  |  |  |
| 5 | `created_at` | `timestamp with time zone` | no |  | default `now()` |  |
| 6 | `created_by` | `text` | no |  |  |  |
| 7 | `updated_at` | `timestamp with time zone` | yes |  |  |  |
| 8 | `updated_by` | `text` | yes |  |  |  |

## Primary key

`id` — refund_pkey

## References

- `payment_id` → [`billing.payment`](billing.payment.md) `(id)` — refund_payment_id_fkey; on delete RESTRICT, on update NO ACTION

## Check constraints

- `(amount > (0)::numeric)` — refund_amount_check
