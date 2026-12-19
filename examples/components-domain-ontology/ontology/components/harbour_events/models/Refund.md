---
type: "Model"
id: "HarbourEvents.Data.Refund"
kind: "model"
role: "Entity"
codebase: "harbour_events"
description: "Entity Refund: 4 properties; table billing.refund"
---

# `Refund` — Entity

[Summary](../summary.md) · [view](../view.html#m=Refund)

- Type: `HarbourEvents.Data.Refund` (class) at `Data/Entities.cs:36`
- Role: Entity — declared: an EF Core entity (id `role:Refund`)
- Entity stored in [`billing.refund`](../../../data-stores/harbour_events/tables/billing.refund.md) — declared: fluent mapping at Data/HarbourDbContext.cs:28; match case-only
- Mapped from model [`RefundRequest`](RefundRequest.md) — inferred: name RefundRequest without its suffix; 3 of 3 model properties shared (id `model:RefundRequest->Refund`)

## Properties

| Property | Type | Required | Access | Default | Attributes | Column |
|---|---|---|---|---|---|---|
| `Id` | `long` | — | get set | — | — | `id` (inferred: same name ignoring case and underscores) |
| `PaymentId` | `long` | — | get set | — | — | `payment_id` (inferred: same name ignoring case and underscores) |
| `Amount` | `decimal` | — | get set | — | — | `amount` (inferred: same name ignoring case and underscores) |
| `Reason` | `string` | — | get set | `""` | — | `reason` (inferred: same name ignoring case and underscores) |

## Exchanged

Not in a component signature: reached through another model's properties, or an entity.
