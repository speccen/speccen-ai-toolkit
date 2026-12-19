---
id: "data-stores/harbour_events/core.country"
kind: "table"
type: "Table"
database: "harbour_events"
schema: "core"
name: "country"
row_estimate: 249
description: "Table core.country: 2 columns"
---

# core.country

[Data store](../summary.md) · [Ontology index](../../../index.md)

table · 2 columns · rows (estimate): 249

## Columns

| # | Column | Type | Null | Key | Default / expression | Description |
|---:|---|---|---|---|---|---|
| 1 | `code` | `char(2)` | no | PK |  |  |
| 2 | `name` | `varchar(80)` | no |  |  |  |

## Primary key

`code` — country_pkey

## Referenced by

- [`core.address`](core.address.md) `(country_code)` — address_country_code_fkey; on delete NO ACTION
