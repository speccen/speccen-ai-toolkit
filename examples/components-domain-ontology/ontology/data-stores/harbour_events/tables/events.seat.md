---
id: "data-stores/harbour_events/events.seat"
kind: "table"
type: "Table"
database: "harbour_events"
schema: "events"
name: "seat"
row_estimate: 120400
description: "Table events.seat: 9 columns"
---

# events.seat

[Data store](../summary.md) · [Ontology index](../../../index.md)

table · 9 columns · rows (estimate): 120400

## Columns

| # | Column | Type | Null | Key | Default / expression | Description |
|---:|---|---|---|---|---|---|
| 1 | `id` | `bigint` | no | PK | identity always |  |
| 2 | `location_id` | `bigint` | no | FK |  |  |
| 3 | `row_label` | `varchar(4)` | no |  |  |  |
| 4 | `number` | `smallint` | no |  |  |  |
| 5 | `accessible` | `boolean` | no |  | default `false` |  |
| 6 | `created_at` | `timestamp with time zone` | no |  | default `now()` |  |
| 7 | `created_by` | `text` | no |  |  |  |
| 8 | `updated_at` | `timestamp with time zone` | yes |  |  |  |
| 9 | `updated_by` | `text` | yes |  |  |  |

## Primary key

`id` — seat_pkey

## Unique constraints

- `location_id, row_label, number` — seat_location_id_row_label_number_key

## References

- `location_id` → [`core.location`](core.location.md) `(id)` — seat_location_id_fkey; on delete CASCADE, on update NO ACTION

## Referenced by

- [`booking.seat_assignment`](booking.seat_assignment.md) `(seat_id)` — seat_assignment_seat_id_fkey; on delete NO ACTION
