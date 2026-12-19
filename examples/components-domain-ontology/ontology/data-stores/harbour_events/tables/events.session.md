---
id: "data-stores/harbour_events/events.session"
kind: "table"
type: "Table"
database: "harbour_events"
schema: "events"
name: "session"
row_estimate: 31420
description: "Table events.session: 10 columns"
---

# events.session

[Data store](../summary.md) · [Ontology index](../../../index.md)

table · 10 columns · rows (estimate): 31420

## Columns

| # | Column | Type | Null | Key | Default / expression | Description |
|---:|---|---|---|---|---|---|
| 1 | `id` | `bigint` | no | PK | identity always |  |
| 2 | `event_id` | `bigint` | no | FK |  |  |
| 3 | `location_id` | `bigint` | no | FK |  |  |
| 4 | `title` | `varchar(200)` | no |  |  |  |
| 5 | `starts_at` | `timestamp with time zone` | no |  |  |  |
| 6 | `ends_at` | `timestamp with time zone` | no |  |  |  |
| 7 | `created_at` | `timestamp with time zone` | no |  | default `now()` |  |
| 8 | `created_by` | `text` | no |  |  |  |
| 9 | `updated_at` | `timestamp with time zone` | yes |  |  |  |
| 10 | `updated_by` | `text` | yes |  |  |  |

## Primary key

`id` — session_pkey

## References

- `event_id` → [`events.event`](events.event.md) `(id)` — session_event_id_fkey; on delete CASCADE, on update NO ACTION
- `location_id` → [`core.location`](core.location.md) `(id)` — session_location_id_fkey; on delete NO ACTION, on update NO ACTION

## Referenced by

- [`booking.check_in`](booking.check_in.md) `(session_id)` — check_in_session_id_fkey; on delete NO ACTION
- [`booking.seat_assignment`](booking.seat_assignment.md) `(session_id)` — seat_assignment_session_id_fkey; on delete NO ACTION
- [`events.speaker`](events.speaker.md) `(session_id)` — speaker_session_id_fkey; on delete CASCADE

## Indexes

- `location_id, starts_at DESC` — session_location_time_idx, btree
