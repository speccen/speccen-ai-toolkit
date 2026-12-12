---
id: "data-stores/harbour_events/core.membership"
kind: "table"
type: "Table"
database: "harbour_events"
schema: "core"
name: "membership"
row_estimate: 611
description: "Table core.membership: 7 columns"
---

# core.membership

[Data store](../summary.md) · [Ontology index](../../../index.md)

table · 7 columns · rows (estimate): 611

## Columns

| # | Column | Type | Null | Key | Default / expression | Description |
|---:|---|---|---|---|---|---|
| 1 | `organisation_id` | `bigint` | no | PK/FK |  |  |
| 2 | `person_id` | `bigint` | no | PK/FK |  |  |
| 3 | `role_code` | `varchar(20)` | no | FK |  |  |
| 4 | `created_at` | `timestamp with time zone` | no |  | default `now()` |  |
| 5 | `created_by` | `text` | no |  |  |  |
| 6 | `updated_at` | `timestamp with time zone` | yes |  |  |  |
| 7 | `updated_by` | `text` | yes |  |  |  |

## Primary key

`organisation_id, person_id` — membership_pkey

## References

- `organisation_id` → [`core.organisation`](core.organisation.md) `(id)` — membership_organisation_id_fkey; on delete CASCADE, on update NO ACTION
- `person_id` → [`core.person`](core.person.md) `(id)` — membership_person_id_fkey; on delete CASCADE, on update NO ACTION
- `role_code` → [`core.role`](core.role.md) `(code)` — membership_role_code_fkey; on delete NO ACTION, on update NO ACTION
