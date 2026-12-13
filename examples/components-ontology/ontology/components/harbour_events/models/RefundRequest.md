---
type: "Model"
id: "HarbourEvents.Contracts.RefundRequest"
kind: "model"
role: "Request"
codebase: "harbour_events"
description: "Request RefundRequest: 3 properties"
---

# `RefundRequest` — Request

[Summary](../summary.md) · [view](../view.html#m=RefundRequest)

- Type: `HarbourEvents.Contracts.RefundRequest` (record) at `Contracts/BillingContracts.cs:33`
- Role: Request — inferred: name ends in Request (id `role:RefundRequest`)
- Maps to entity [`Refund`](Refund.md) — inferred: name RefundRequest without its suffix; 3 of 3 model properties shared (id `model:RefundRequest->Refund`)

## Properties

| Property | Type | Required | Access | Default | Attributes |
|---|---|---|---|---|---|
| `PaymentId` | `long` | required | get init | — | — |
| `Amount` | `decimal` | required | get init | — | — |
| `Reason` | `string` | required | get init | — | `[Required]` |

## Exchanged

| Method | Direction |
|---|---|
| `BillingAccess.AddRefund` | takes |
| `BillingManager.Refund` | takes |
| `PaymentGatewayAccess.Refund` | takes |
