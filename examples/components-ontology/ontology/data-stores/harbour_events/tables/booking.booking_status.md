---
id: "data-stores/harbour_events/booking.booking_status"
kind: "table"
type: "Table"
database: "harbour_events"
schema: "booking"
name: "booking_status"
row_estimate: 4
description: "Table booking.booking_status: 2 columns"
---

# booking.booking_status

[Data store](../summary.md) · [Ontology index](../../../index.md)

table · 2 columns · rows (estimate): 4

## Columns

| # | Column | Type | Null | Key | Default / expression | Description |
|---:|---|---|---|---|---|---|
| 1 | `code` | `varchar(20)` | no | PK |  |  |
| 2 | `label` | `varchar(80)` | no |  |  |  |

## Primary key

`code` — booking_status_pkey

## Referenced by

- [`booking.booking`](booking.booking.md) `(status_code)` — booking_status_code_fkey; on delete NO ACTION
