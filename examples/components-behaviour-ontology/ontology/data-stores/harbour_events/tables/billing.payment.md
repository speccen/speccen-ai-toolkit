---
id: "data-stores/harbour_events/billing.payment"
kind: "table"
type: "Table"
database: "harbour_events"
schema: "billing"
name: "payment"
row_estimate: 297003
description: "Table billing.payment: 10 columns"
---

# billing.payment

[Data store](../summary.md) · [Ontology index](../../../index.md)

table · 10 columns · rows (estimate): 297003

## Columns

| # | Column | Type | Null | Key | Default / expression | Description |
|---:|---|---|---|---|---|---|
| 1 | `id` | `bigint` | no | PK | identity always |  |
| 2 | `invoice_id` | `bigint` | no | FK |  |  |
| 3 | `method_code` | `varchar(20)` | no | FK |  |  |
| 4 | `amount` | `numeric(12,2)` | no |  |  |  |
| 5 | `paid_at` | `timestamp with time zone` | no |  |  |  |
| 6 | `provider_ref` | `varchar(64)` | yes |  |  |  |
| 7 | `created_at` | `timestamp with time zone` | no |  | default `now()` |  |
| 8 | `created_by` | `text` | no |  |  |  |
| 9 | `updated_at` | `timestamp with time zone` | yes |  |  |  |
| 10 | `updated_by` | `text` | yes |  |  |  |

## Primary key

`id` — payment_pkey

## Unique constraints

- `provider_ref` — payment_provider_ref_key

## References

- `invoice_id` → [`billing.invoice`](billing.invoice.md) `(id)` — payment_invoice_id_fkey; on delete RESTRICT, on update NO ACTION
- `method_code` → [`billing.payment_method`](billing.payment_method.md) `(code)` — payment_method_code_fkey; on delete NO ACTION, on update NO ACTION

## Referenced by

- [`billing.refund`](billing.refund.md) `(payment_id)` — refund_payment_id_fkey; on delete RESTRICT
