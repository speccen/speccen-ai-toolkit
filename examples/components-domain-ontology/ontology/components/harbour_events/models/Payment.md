---
type: "Model"
id: "HarbourEvents.Data.Payment"
kind: "model"
role: "Entity"
codebase: "harbour_events"
description: "Entity Payment: 4 properties; table billing.payment"
---

# `Payment` — Entity

[Summary](../summary.md) · [view](../view.html#m=Payment)

- Type: `HarbourEvents.Data.Payment` (class) at `Data/Entities.cs:35`
- Role: Entity — declared: an EF Core entity (id `role:Payment`)
- Entity stored in [`billing.payment`](../../../data-stores/harbour_events/tables/billing.payment.md) — declared: snapshot mapping at Migrations/HarbourDbContextModelSnapshot.cs:71; match exact
- Mapped from model [`PaymentRequest`](PaymentRequest.md) — inferred: name PaymentRequest without its suffix; 2 of 3 model properties shared (id `model:PaymentRequest->Payment`)

## Properties

| Property | Type | Required | Access | Default | Attributes | Column |
|---|---|---|---|---|---|---|
| `Id` | `long` | — | get set | — | — | `id` (inferred: same name ignoring case and underscores) |
| `InvoiceId` | `long` | — | get set | — | — | `invoice_id` (inferred: same name ignoring case and underscores) |
| `Amount` | `decimal` | — | get set | — | — | `amount` (inferred: same name ignoring case and underscores) |
| `ProviderRef` | `string` | — | get set | `""` | — | `provider_ref` (inferred: same name ignoring case and underscores) |

## Exchanged

Not in a component signature: reached through another model's properties, or an entity.
