---
id: "data-stores/harbour_events/booking.booking_line"
kind: "table"
type: "Table"
database: "harbour_events"
schema: "booking"
name: "booking_line"
row_estimate: 455002
description: "Table booking.booking_line: 9 columns"
---

# booking.booking_line

[Data store](../summary.md) · [Ontology index](../../../index.md)

table · 9 columns · rows (estimate): 455002

## Columns

| # | Column | Type | Null | Key | Default / expression | Description |
|---:|---|---|---|---|---|---|
| 1 | `id` | `bigint` | no | PK | identity always |  |
| 2 | `booking_id` | `bigint` | no | FK |  |  |
| 3 | `ticket_type_id` | `bigint` | no | FK |  |  |
| 4 | `quantity` | `smallint` | no |  |  |  |
| 5 | `unit_price` | `numeric(10,2)` | no |  |  |  |
| 6 | `created_at` | `timestamp with time zone` | no |  | default `now()` |  |
| 7 | `created_by` | `text` | no |  |  |  |
| 8 | `updated_at` | `timestamp with time zone` | yes |  |  |  |
| 9 | `updated_by` | `text` | yes |  |  |  |

## Primary key

`id` — booking_line_pkey

## References

- `booking_id` → [`booking.booking`](booking.booking.md) `(id)` — booking_line_booking_id_fkey; on delete CASCADE, on update NO ACTION
- `ticket_type_id` → [`events.ticket_type`](events.ticket_type.md) `(id)` — booking_line_ticket_type_id_fkey; on delete RESTRICT, on update NO ACTION

## Referenced by

- [`booking.seat_assignment`](booking.seat_assignment.md) `(booking_line_id)` — seat_assignment_booking_line_id_fkey; on delete CASCADE

## Check constraints

- `(quantity > 0)` — booking_line_quantity_check
