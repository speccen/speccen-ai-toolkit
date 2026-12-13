---
id: "data-stores/harbour_events/events.ticket_type"
kind: "table"
type: "Table"
database: "harbour_events"
schema: "events"
name: "ticket_type"
row_estimate: 24110
description: "Table events.ticket_type: 9 columns"
---

# events.ticket_type

[Data store](../summary.md) · [Ontology index](../../../index.md)

table · 9 columns · rows (estimate): 24110

## Columns

| # | Column | Type | Null | Key | Default / expression | Description |
|---:|---|---|---|---|---|---|
| 1 | `id` | `bigint` | no | PK | identity always |  |
| 2 | `event_id` | `bigint` | no | FK |  |  |
| 3 | `name` | `varchar(80)` | no |  |  |  |
| 4 | `price` | `numeric(10,2)` | no |  |  |  |
| 5 | `quota` | `integer` | yes |  |  |  |
| 6 | `created_at` | `timestamp with time zone` | no |  | default `now()` |  |
| 7 | `created_by` | `text` | no |  |  |  |
| 8 | `updated_at` | `timestamp with time zone` | yes |  |  |  |
| 9 | `updated_by` | `text` | yes |  |  |  |

## Primary key

`id` — ticket_type_pkey

## References

- `event_id` → [`events.event`](events.event.md) `(id)` — ticket_type_event_id_fkey; on delete CASCADE, on update NO ACTION

## Referenced by

- [`booking.booking_line`](booking.booking_line.md) `(ticket_type_id)` — booking_line_ticket_type_id_fkey; on delete RESTRICT

## Check constraints

- `(price >= (0)::numeric)` — ticket_type_price_check
