---
id: "data-stores/harbour_events/booking.seat_assignment"
kind: "table"
type: "Table"
database: "harbour_events"
schema: "booking"
name: "seat_assignment"
row_estimate: 380119
description: "Table booking.seat_assignment: 7 columns"
---

# booking.seat_assignment

[Data store](../summary.md) · [Ontology index](../../../index.md)

table · 7 columns · rows (estimate): 380119

## Columns

| # | Column | Type | Null | Key | Default / expression | Description |
|---:|---|---|---|---|---|---|
| 1 | `booking_line_id` | `bigint` | no | PK/FK |  |  |
| 2 | `seat_id` | `bigint` | no | PK/FK |  |  |
| 3 | `session_id` | `bigint` | no | FK |  |  |
| 4 | `created_at` | `timestamp with time zone` | no |  | default `now()` |  |
| 5 | `created_by` | `text` | no |  |  |  |
| 6 | `updated_at` | `timestamp with time zone` | yes |  |  |  |
| 7 | `updated_by` | `text` | yes |  |  |  |

## Primary key

`booking_line_id, seat_id` — seat_assignment_pkey

## Unique constraints

- `seat_id, session_id` — seat_assignment_seat_id_session_id_key

## References

- `booking_line_id` → [`booking.booking_line`](booking.booking_line.md) `(id)` — seat_assignment_booking_line_id_fkey; on delete CASCADE, on update NO ACTION
- `seat_id` → [`events.seat`](events.seat.md) `(id)` — seat_assignment_seat_id_fkey; on delete NO ACTION, on update NO ACTION
- `session_id` → [`events.session`](events.session.md) `(id)` — seat_assignment_session_id_fkey; on delete NO ACTION, on update NO ACTION
