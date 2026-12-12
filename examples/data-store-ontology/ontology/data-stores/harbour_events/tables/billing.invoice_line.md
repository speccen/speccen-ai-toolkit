---
id: "data-stores/harbour_events/billing.invoice_line"
kind: "table"
type: "Table"
database: "harbour_events"
schema: "billing"
name: "invoice_line"
row_estimate: 640220
description: "Table billing.invoice_line: 9 columns"
---

# billing.invoice_line

[Data store](../summary.md) · [Ontology index](../../../index.md)

table · 9 columns · rows (estimate): 640220

## Columns

| # | Column | Type | Null | Key | Default / expression | Description |
|---:|---|---|---|---|---|---|
| 1 | `invoice_id` | `bigint` | no | PK/FK |  |  |
| 2 | `line_no` | `smallint` | no | PK |  |  |
| 3 | `description` | `varchar(200)` | no |  |  |  |
| 4 | `amount` | `numeric(12,2)` | no |  |  |  |
| 5 | `vat_rate` | `numeric(4,2)` | no |  |  |  |
| 6 | `created_at` | `timestamp with time zone` | no |  | default `now()` |  |
| 7 | `created_by` | `text` | no |  |  |  |
| 8 | `updated_at` | `timestamp with time zone` | yes |  |  |  |
| 9 | `updated_by` | `text` | yes |  |  |  |

## Primary key

`invoice_id, line_no` — invoice_line_pkey

## References

- `invoice_id` → [`billing.invoice`](billing.invoice.md) `(id)` — invoice_line_invoice_id_fkey; on delete CASCADE, on update NO ACTION
