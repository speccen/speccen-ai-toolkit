---
id: "data-stores/harbour_events/billing.payment_method"
kind: "table"
type: "Table"
database: "harbour_events"
schema: "billing"
name: "payment_method"
row_estimate: 5
description: "Table billing.payment_method: 2 columns"
---

# billing.payment_method

[Data store](../summary.md) · [Ontology index](../../../index.md)

table · 2 columns · rows (estimate): 5

## Columns

| # | Column | Type | Null | Key | Default / expression | Description |
|---:|---|---|---|---|---|---|
| 1 | `code` | `varchar(20)` | no | PK |  |  |
| 2 | `label` | `varchar(80)` | no |  |  |  |

## Primary key

`code` — payment_method_pkey

## Referenced by

- [`billing.payment`](billing.payment.md) `(method_code)` — payment_method_code_fkey; on delete NO ACTION
