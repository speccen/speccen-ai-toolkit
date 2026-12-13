---
id: "data-stores/harbour_events/booking.booking"
kind: "table"
type: "Table"
database: "harbour_events"
schema: "booking"
name: "booking"
row_estimate: 402331
description: "One person's booking for one event"
---

# booking.booking

[Data store](../summary.md) · [Ontology index](../../../index.md)

table · 10 columns · rows (estimate): 402331

One person's booking for one event

## Columns

| # | Column | Type | Null | Key | Default / expression | Description |
|---:|---|---|---|---|---|---|
| 1 | `id` | `bigint` | no | PK | identity always |  |
| 2 | `event_id` | `bigint` | no | FK |  |  |
| 3 | `person_id` | `bigint` | no | FK |  |  |
| 4 | `status_code` | `varchar(20)` | no | FK |  |  |
| 5 | `reference` | `char(8)` | no |  |  |  |
| 6 | `booked_at` | `timestamp with time zone` | no |  | default `now()` |  |
| 7 | `created_at` | `timestamp with time zone` | no |  | default `now()` |  |
| 8 | `created_by` | `text` | no |  |  |  |
| 9 | `updated_at` | `timestamp with time zone` | yes |  |  |  |
| 10 | `updated_by` | `text` | yes |  |  |  |

## Primary key

`id` — booking_pkey

## Unique constraints

- `reference` — booking_reference_key

## References

- `event_id` → [`events.event`](events.event.md) `(id)` — booking_event_id_fkey; on delete NO ACTION, on update NO ACTION
- `person_id` → [`core.person`](core.person.md) `(id)` — booking_person_id_fkey; on delete NO ACTION, on update NO ACTION
- `status_code` → [`booking.booking_status`](booking.booking_status.md) `(code)` — booking_status_code_fkey; on delete NO ACTION, on update NO ACTION

## Referenced by

- [`billing.invoice`](billing.invoice.md) `(booking_id)` — invoice_booking_id_fkey; on delete NO ACTION
- [`booking.booking_line`](booking.booking_line.md) `(booking_id)` — booking_line_booking_id_fkey; on delete CASCADE
- [`booking.check_in`](booking.check_in.md) `(booking_id)` — check_in_booking_id_fkey; on delete CASCADE

## Indexes

- `person_id` — booking_person_idx, btree, include status_code
