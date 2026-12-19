---
id: "data-stores/harbour_events/events.speaker"
kind: "table"
type: "Table"
database: "harbour_events"
schema: "events"
name: "speaker"
row_estimate: 18890
description: "Table events.speaker: 7 columns"
---

# events.speaker

[Data store](../summary.md) · [Ontology index](../../../index.md)

table · 7 columns · rows (estimate): 18890

## Columns

| # | Column | Type | Null | Key | Default / expression | Description |
|---:|---|---|---|---|---|---|
| 1 | `session_id` | `bigint` | no | PK/FK |  |  |
| 2 | `person_id` | `bigint` | no | PK/FK |  |  |
| 3 | `is_lead` | `boolean` | no |  | default `false` |  |
| 4 | `created_at` | `timestamp with time zone` | no |  | default `now()` |  |
| 5 | `created_by` | `text` | no |  |  |  |
| 6 | `updated_at` | `timestamp with time zone` | yes |  |  |  |
| 7 | `updated_by` | `text` | yes |  |  |  |

## Primary key

`session_id, person_id` — speaker_pkey

## References

- `person_id` → [`core.person`](core.person.md) `(id)` — speaker_person_id_fkey; on delete NO ACTION, on update NO ACTION
- `session_id` → [`events.session`](events.session.md) `(id)` — speaker_session_id_fkey; on delete CASCADE, on update NO ACTION
