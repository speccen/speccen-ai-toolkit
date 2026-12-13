---
type: "Model"
id: "HarbourEvents.Contracts.InvoiceLineDto"
kind: "model"
role: "Contract"
codebase: "harbour_events"
description: "Contract InvoiceLineDto: 3 properties"
---

# `InvoiceLineDto` — Contract

[Summary](../summary.md) · [view](../view.html#m=InvoiceLineDto)

- Type: `HarbourEvents.Contracts.InvoiceLineDto` (class) at `Contracts/BillingContracts.cs:20`
- Role: Contract — inferred: name ends in Dto (id `role:InvoiceLineDto`)
- Maps to entity [`InvoiceLine`](InvoiceLine.md) — inferred: name InvoiceLineDto without its suffix; 3 of 3 model properties shared (id `model:InvoiceLineDto->InvoiceLine`)

## Properties

| Property | Type | Required | Access | Default | Attributes |
|---|---|---|---|---|---|
| `LineNo` | `int` | — | get set | — | — |
| `Description` | `string` | — | get set | `""` | `[MaxLength(200)]` |
| `Amount` | `decimal` | — | get set | — | — |

## Exchanged

Not in a component signature: reached through another model's properties.
