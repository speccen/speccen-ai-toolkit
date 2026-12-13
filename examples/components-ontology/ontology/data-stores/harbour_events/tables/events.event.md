---
id: "data-stores/harbour_events/events.event"
kind: "table"
type: "Table"
database: "harbour_events"
schema: "events"
name: "event"
row_estimate: 9877
description: "Table events.event: 10 columns"
---

# events.event

[Data store](../summary.md) · [Ontology index](../../../index.md)

table · 10 columns · rows (estimate): 9877

## Columns

| # | Column | Type | Null | Key | Default / expression | Description |
|---:|---|---|---|---|---|---|
| 1 | `id` | `bigint` | no | PK | identity always |  |
| 2 | `organisation_id` | `bigint` | no | FK |  |  |
| 3 | `title` | `varchar(200)` | no |  |  |  |
| 4 | `status_code` | `varchar(20)` | no | FK |  |  |
| 5 | `starts_at` | `timestamp with time zone` | no |  |  |  |
| 6 | `ends_at` | `timestamp with time zone` | no |  |  |  |
| 7 | `created_at` | `timestamp with time zone` | no |  | default `now()` |  |
| 8 | `created_by` | `text` | no |  |  |  |
| 9 | `updated_at` | `timestamp with time zone` | yes |  |  |  |
| 10 | `updated_by` | `text` | yes |  |  |  |

## Primary key

`id` — event_pkey

## References

- `organisation_id` → [`core.organisation`](core.organisation.md) `(id)` — event_organisation_id_fkey; on delete CASCADE, on update NO ACTION
- `status_code` → [`events.event_status`](events.event_status.md) `(code)` — event_status_code_fkey; on delete NO ACTION, on update NO ACTION

## Referenced by

- [`booking.booking`](booking.booking.md) `(event_id)` — booking_event_id_fkey; on delete NO ACTION
- [`booking.waitlist_entry`](booking.waitlist_entry.md) `(event_id)` — waitlist_entry_event_id_fkey; on delete CASCADE
- [`events.session`](events.session.md) `(event_id)` — session_event_id_fkey; on delete CASCADE
- [`events.ticket_type`](events.ticket_type.md) `(event_id)` — ticket_type_event_id_fkey; on delete CASCADE

## Indexes

- `starts_at` — event_upcoming_idx, btree, where `((status_code)::text = 'published'::text)`

## Check constraints

- `(ends_at > starts_at)` — event_period_check
