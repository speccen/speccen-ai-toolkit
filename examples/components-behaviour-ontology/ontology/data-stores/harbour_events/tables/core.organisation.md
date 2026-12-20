---
id: "data-stores/harbour_events/core.organisation"
kind: "table"
type: "Table"
database: "harbour_events"
schema: "core"
name: "organisation"
row_estimate: 42
description: "A customer organisation that runs events"
---

# core.organisation

[Data store](../summary.md) · [Ontology index](../../../index.md)

table · 7 columns · rows (estimate): 42

A customer organisation that runs events

## Columns

| # | Column | Type | Null | Key | Default / expression | Description |
|---:|---|---|---|---|---|---|
| 1 | `id` | `bigint` | no | PK | identity always |  |
| 2 | `name` | `varchar(120)` | no |  |  |  |
| 3 | `vat_number` | `varchar(20)` | yes |  |  |  |
| 4 | `created_at` | `timestamp with time zone` | no |  | default `now()` |  |
| 5 | `created_by` | `text` | no |  |  |  |
| 6 | `updated_at` | `timestamp with time zone` | yes |  |  |  |
| 7 | `updated_by` | `text` | yes |  |  |  |

## Primary key

`id` — organisation_pkey

## Unique constraints

- `vat_number` — organisation_vat_number_key

## Referenced by

- [`billing.invoice`](billing.invoice.md) `(organisation_id)` — invoice_organisation_id_fkey; on delete NO ACTION
- [`core.location`](core.location.md) `(organisation_id)` — location_organisation_id_fkey; on delete CASCADE
- [`core.membership`](core.membership.md) `(organisation_id)` — membership_organisation_id_fkey; on delete CASCADE
- [`events.event`](events.event.md) `(organisation_id)` — event_organisation_id_fkey; on delete CASCADE
