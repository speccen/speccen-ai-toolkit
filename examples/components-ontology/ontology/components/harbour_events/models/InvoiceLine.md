---
type: "Model"
id: "HarbourEvents.Data.InvoiceLine"
kind: "model"
role: "Entity"
codebase: "harbour_events"
description: "Entity InvoiceLine: 5 properties; table billing.invoice_line"
---

# `InvoiceLine` — Entity

[Summary](../summary.md) · [view](../view.html#m=InvoiceLine)

- Type: `HarbourEvents.Data.InvoiceLine` (class) at `Data/Entities.cs:34`
- Role: Entity — declared: an EF Core entity (id `role:InvoiceLine`)
- Entity stored in [`billing.invoice_line`](../../../data-stores/harbour_events/tables/billing.invoice_line.md) — declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:66; match exact
- Mapped from model [`InvoiceLineDto`](InvoiceLineDto.md) — inferred: name InvoiceLineDto without its suffix; 3 of 3 model properties shared (id `model:InvoiceLineDto->InvoiceLine`)
- Contains: [`Invoice`](Invoice.md)

## Properties

| Property | Type | Required | Access | Default | Attributes | Column |
|---|---|---|---|---|---|---|
| `InvoiceId` | `long` | — | get set | — | — | `invoice_id` (inferred: same name ignoring case and underscores) |
| `Invoice` | `Invoice?` | nullable | get set | — | — | — |
| `LineNo` | `int` | — | get set | — | — | `line_no` (inferred: same name ignoring case and underscores) |
| `Description` | `string` | — | get set | `""` | — | `description` (inferred: same name ignoring case and underscores) |
| `Amount` | `decimal` | — | get set | — | — | `amount` (inferred: same name ignoring case and underscores) |

## Exchanged

Not in a component signature: reached through another model's properties, or an entity.
