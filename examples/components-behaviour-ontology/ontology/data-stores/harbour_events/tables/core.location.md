---
id: "data-stores/harbour_events/core.location"
kind: "table"
type: "Table"
database: "harbour_events"
schema: "core"
name: "location"
row_estimate: 1310
description: "A site, building, room or zone; nested through parent_id"
---

# core.location

[Data store](../summary.md) · [Ontology index](../../../index.md)

table · 10 columns · rows (estimate): 1310

A site, building, room or zone; nested through parent_id

## Columns

| # | Column | Type | Null | Key | Default / expression | Description |
|---:|---|---|---|---|---|---|
| 1 | `id` | `bigint` | no | PK | identity always |  |
| 2 | `organisation_id` | `bigint` | no | FK |  |  |
| 3 | `parent_id` | `bigint` | yes | FK |  |  |
| 4 | `name` | `varchar(120)` | no |  |  |  |
| 5 | `kind` | `varchar(20)` | no |  |  |  |
| 6 | `capacity` | `integer` | yes |  |  | Seats or standing places |
| 7 | `created_at` | `timestamp with time zone` | no |  | default `now()` |  |
| 8 | `created_by` | `text` | no |  |  |  |
| 9 | `updated_at` | `timestamp with time zone` | yes |  |  |  |
| 10 | `updated_by` | `text` | yes |  |  |  |

## Primary key

`id` — location_pkey

## References

- `organisation_id` → [`core.organisation`](core.organisation.md) `(id)` — location_organisation_id_fkey; on delete CASCADE, on update NO ACTION
- `parent_id` → [`core.location`](core.location.md) `(id)` — location_parent_id_fkey; on delete NO ACTION, on update NO ACTION

## Referenced by

- [`core.address`](core.address.md) `(location_id)` — address_location_id_fkey; on delete CASCADE
- [`core.location`](core.location.md) `(parent_id)` — location_parent_id_fkey; on delete NO ACTION
- [`events.seat`](events.seat.md) `(location_id)` — seat_location_id_fkey; on delete CASCADE
- [`events.session`](events.session.md) `(location_id)` — session_location_id_fkey; on delete NO ACTION

## Indexes

- `parent_id` — location_parent_idx, btree

## Check constraints

- `(capacity > 0)` — location_capacity_check
- `((kind)::text = ANY (ARRAY['site', 'building', 'room', 'zone']))` — location_kind_check
