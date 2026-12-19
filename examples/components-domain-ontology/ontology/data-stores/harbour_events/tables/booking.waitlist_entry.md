---
id: "data-stores/harbour_events/booking.waitlist_entry"
kind: "table"
type: "Table"
database: "harbour_events"
schema: "booking"
name: "waitlist_entry"
row_estimate: 12004
description: "Table booking.waitlist_entry: 8 columns"
---

# booking.waitlist_entry

[Data store](../summary.md) · [Ontology index](../../../index.md)

table · 8 columns · rows (estimate): 12004

## Columns

| # | Column | Type | Null | Key | Default / expression | Description |
|---:|---|---|---|---|---|---|
| 1 | `id` | `bigint` | no | PK | identity always |  |
| 2 | `event_id` | `bigint` | no | FK |  |  |
| 3 | `person_id` | `bigint` | no | FK |  |  |
| 4 | `position` | `integer` | no |  |  |  |
| 5 | `created_at` | `timestamp with time zone` | no |  | default `now()` |  |
| 6 | `created_by` | `text` | no |  |  |  |
| 7 | `updated_at` | `timestamp with time zone` | yes |  |  |  |
| 8 | `updated_by` | `text` | yes |  |  |  |

## Primary key

`id` — waitlist_entry_pkey

## Unique constraints

- `event_id, person_id` — waitlist_entry_event_id_person_id_key

## References

- `event_id` → [`events.event`](events.event.md) `(id)` — waitlist_entry_event_id_fkey; on delete CASCADE, on update NO ACTION
- `person_id` → [`core.person`](core.person.md) `(id)` — waitlist_entry_person_id_fkey; on delete CASCADE, on update NO ACTION
