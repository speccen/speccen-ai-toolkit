---
id: "data-stores/harbour_events/core.address"
kind: "table"
type: "Table"
database: "harbour_events"
schema: "core"
name: "address"
row_estimate: 402
description: "Table core.address: 10 columns"
---

# core.address

[Data store](../summary.md) · [Ontology index](../../../index.md)

table · 10 columns · rows (estimate): 402

## Columns

| # | Column | Type | Null | Key | Default / expression | Description |
|---:|---|---|---|---|---|---|
| 1 | `id` | `bigint` | no | PK | identity always |  |
| 2 | `location_id` | `bigint` | no | FK |  |  |
| 3 | `street` | `varchar(120)` | no |  |  |  |
| 4 | `postal_code` | `varchar(12)` | no |  |  |  |
| 5 | `city` | `varchar(80)` | no |  |  |  |
| 6 | `country_code` | `char(2)` | no | FK |  |  |
| 7 | `created_at` | `timestamp with time zone` | no |  | default `now()` |  |
| 8 | `created_by` | `text` | no |  |  |  |
| 9 | `updated_at` | `timestamp with time zone` | yes |  |  |  |
| 10 | `updated_by` | `text` | yes |  |  |  |

## Primary key

`id` — address_pkey

## Unique constraints

- `location_id` — address_location_id_key

## References

- `country_code` → [`core.country`](core.country.md) `(code)` — address_country_code_fkey; on delete NO ACTION, on update NO ACTION
- `location_id` → [`core.location`](core.location.md) `(id)` — address_location_id_fkey; on delete CASCADE, on update NO ACTION
