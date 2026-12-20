---
type: "Model"
id: "HarbourEvents.Data.Invoice"
kind: "model"
role: "Entity"
codebase: "harbour_events"
description: "Entity Invoice: 6 properties; table billing.invoice"
---

# `Invoice` — Entity

[Summary](../summary.md) · [view](../view.html#m=Invoice)

- Type: `HarbourEvents.Data.Invoice` (class) at `Data/Entities.cs:33`
- Role: Entity — declared: an EF Core entity (id `role:Invoice`)
- Entity stored in [`billing.invoice`](../../../data-stores/harbour_events/tables/billing.invoice.md) — declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:61; match exact
- Mapped from model [`InvoiceDto`](InvoiceDto.md) — declared: AutoMapper CreateMap at Mapping/HarbourProfile.cs:12 (with ReverseMap) (id `model:InvoiceDto->Invoice`)
- Contains: [`InvoiceLine`](InvoiceLine.md)

## Properties

| Property | Type | Required | Access | Default | Attributes | Column |
|---|---|---|---|---|---|---|
| `Id` | `long` | — | get set | — | — | `id` (inferred: same name ignoring case and underscores) |
| `BookingId` | `long` | — | get set | — | — | `booking_id` (inferred: same name ignoring case and underscores) |
| `Number` | `string` | — | get set | `""` | — | `number` (inferred: same name ignoring case and underscores) |
| `IssuedOn` | `DateOnly` | — | get set | — | — | `issued_on` (inferred: same name ignoring case and underscores) |
| `Total` | `decimal` | — | get set | — | — | `total` (inferred: same name ignoring case and underscores) |
| `Lines` | `List<InvoiceLine>` | — | get set | `new()` | — | — |

## Exchanged

Not in a component signature: reached through another model's properties, or an entity.
