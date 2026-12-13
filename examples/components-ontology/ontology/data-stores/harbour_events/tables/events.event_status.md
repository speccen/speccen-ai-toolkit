---
id: "data-stores/harbour_events/events.event_status"
kind: "table"
type: "Table"
database: "harbour_events"
schema: "events"
name: "event_status"
row_estimate: 5
description: "Lookup: draft, published, sold_out, cancelled, archived"
---

# events.event_status

[Data store](../summary.md) · [Ontology index](../../../index.md)

table · 3 columns · rows (estimate): 5

Lookup: draft, published, sold_out, cancelled, archived

## Columns

| # | Column | Type | Null | Key | Default / expression | Description |
|---:|---|---|---|---|---|---|
| 1 | `code` | `varchar(20)` | no | PK |  |  |
| 2 | `label` | `varchar(80)` | no |  |  |  |
| 3 | `rank` | `smallint` | no |  |  |  |

## Primary key

`code` — event_status_pkey

## Referenced by

- [`events.event`](events.event.md) `(status_code)` — event_status_code_fkey; on delete NO ACTION
