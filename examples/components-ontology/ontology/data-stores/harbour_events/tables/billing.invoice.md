---
id: "data-stores/harbour_events/billing.invoice"
kind: "table"
type: "Table"
database: "harbour_events"
schema: "billing"
name: "invoice"
row_estimate: 301877
description: "Table billing.invoice: 10 columns"
---

# billing.invoice

[Data store](../summary.md) · [Ontology index](../../../index.md)

table · 10 columns · rows (estimate): 301877

## Columns

| # | Column | Type | Null | Key | Default / expression | Description |
|---:|---|---|---|---|---|---|
| 1 | `id` | `bigint` | no | PK | identity always |  |
| 2 | `organisation_id` | `bigint` | yes | FK |  |  |
| 3 | `booking_id` | `bigint` | yes | FK |  |  |
| 4 | `number` | `varchar(20)` | no |  |  |  |
| 5 | `issued_on` | `date` | no |  |  |  |
| 6 | `total` | `numeric(12,2)` | no |  |  |  |
| 7 | `created_at` | `timestamp with time zone` | no |  | default `now()` |  |
| 8 | `created_by` | `text` | no |  |  |  |
| 9 | `updated_at` | `timestamp with time zone` | yes |  |  |  |
| 10 | `updated_by` | `text` | yes |  |  |  |

## Primary key

`id` — invoice_pkey

## Unique constraints

- `number` — invoice_number_key

## References

- `booking_id` → [`booking.booking`](booking.booking.md) `(id)` — invoice_booking_id_fkey; on delete NO ACTION, on update NO ACTION
- `organisation_id` → [`core.organisation`](core.organisation.md) `(id)` — invoice_organisation_id_fkey; on delete NO ACTION, on update NO ACTION

## Referenced by

- [`billing.invoice_line`](billing.invoice_line.md) `(invoice_id)` — invoice_line_invoice_id_fkey; on delete CASCADE
- [`billing.payment`](billing.payment.md) `(invoice_id)` — payment_invoice_id_fkey; on delete RESTRICT

## Check constraints

- `((organisation_id IS NOT NULL) OR (booking_id IS NOT NULL))` — invoice_party_check
