---
id: "data-stores/harbour_events/booking.check_in"
kind: "table"
type: "Table"
database: "harbour_events"
schema: "booking"
name: "check_in"
row_estimate: 290447
description: "Table booking.check_in: 9 columns"
---

# booking.check_in

[Data store](../summary.md) · [Ontology index](../../../index.md)

table · 9 columns · rows (estimate): 290447

## Columns

| # | Column | Type | Null | Key | Default / expression | Description |
|---:|---|---|---|---|---|---|
| 1 | `id` | `bigint` | no | PK | identity always |  |
| 2 | `booking_id` | `bigint` | no | FK |  |  |
| 3 | `session_id` | `bigint` | no | FK |  |  |
| 4 | `scanned_at` | `timestamp with time zone` | no |  |  |  |
| 5 | `scanned_by` | `bigint` | yes | FK |  |  |
| 6 | `created_at` | `timestamp with time zone` | no |  | default `now()` |  |
| 7 | `created_by` | `text` | no |  |  |  |
| 8 | `updated_at` | `timestamp with time zone` | yes |  |  |  |
| 9 | `updated_by` | `text` | yes |  |  |  |

## Primary key

`id` — check_in_pkey

## References

- `booking_id` → [`booking.booking`](booking.booking.md) `(id)` — check_in_booking_id_fkey; on delete CASCADE, on update NO ACTION
- `scanned_by` → [`core.person`](core.person.md) `(id)` — check_in_scanned_by_fkey; on delete SET NULL, on update NO ACTION
- `session_id` → [`events.session`](events.session.md) `(id)` — check_in_session_id_fkey; on delete NO ACTION, on update NO ACTION
