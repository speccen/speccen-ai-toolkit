---
id: "data-stores/harbour_events/core.role"
kind: "table"
type: "Table"
database: "harbour_events"
schema: "core"
name: "role"
row_estimate: 6
description: "Lookup: owner, planner, host, steward, finance, viewer"
---

# core.role

[Data store](../summary.md) · [Ontology index](../../../index.md)

table · 2 columns · rows (estimate): 6

Lookup: owner, planner, host, steward, finance, viewer

## Columns

| # | Column | Type | Null | Key | Default / expression | Description |
|---:|---|---|---|---|---|---|
| 1 | `code` | `varchar(20)` | no | PK |  |  |
| 2 | `label` | `varchar(80)` | no |  |  |  |

## Primary key

`code` — role_pkey

## Referenced by

- [`core.membership`](core.membership.md) `(role_code)` — membership_role_code_fkey; on delete NO ACTION
