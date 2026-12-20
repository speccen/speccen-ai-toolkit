---
id: "data-stores/harbour_events/core.person"
kind: "table"
type: "Table"
database: "harbour_events"
schema: "core"
name: "person"
row_estimate: 58210
description: "Table core.person: 9 columns"
---

# core.person

[Data store](../summary.md) · [Ontology index](../../../index.md)

table · 9 columns · rows (estimate): 58210

## Columns

| # | Column | Type | Null | Key | Default / expression | Description |
|---:|---|---|---|---|---|---|
| 1 | `id` | `bigint` | no | PK | identity always |  |
| 2 | `given_name` | `varchar(80)` | no |  |  |  |
| 3 | `family_name` | `varchar(80)` | no |  |  |  |
| 4 | `email` | `varchar(254)` | no |  |  |  |
| 5 | `phone` | `varchar(30)` | yes |  |  |  |
| 6 | `created_at` | `timestamp with time zone` | no |  | default `now()` |  |
| 7 | `created_by` | `text` | no |  |  |  |
| 8 | `updated_at` | `timestamp with time zone` | yes |  |  |  |
| 9 | `updated_by` | `text` | yes |  |  |  |

## Primary key

`id` — person_pkey

## Unique constraints

- `email` — person_email_key

## Referenced by

- [`booking.booking`](booking.booking.md) `(person_id)` — booking_person_id_fkey; on delete NO ACTION
- [`booking.check_in`](booking.check_in.md) `(scanned_by)` — check_in_scanned_by_fkey; on delete SET NULL
- [`booking.waitlist_entry`](booking.waitlist_entry.md) `(person_id)` — waitlist_entry_person_id_fkey; on delete CASCADE
- [`core.membership`](core.membership.md) `(person_id)` — membership_person_id_fkey; on delete CASCADE
- [`events.speaker`](events.speaker.md) `(person_id)` — speaker_person_id_fkey; on delete NO ACTION
