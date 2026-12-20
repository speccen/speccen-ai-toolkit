---
type: "Model"
id: "HarbourEvents.Contracts.PaymentRequest"
kind: "model"
role: "Request"
codebase: "harbour_events"
description: "Request PaymentRequest: 3 properties"
---

# `PaymentRequest` — Request

[Summary](../summary.md) · [view](../view.html#m=PaymentRequest)

> A payment to record against an invoice.

- Type: `HarbourEvents.Contracts.PaymentRequest` (record) at `Contracts/BillingContracts.cs:31`
- Role: Request — inferred: name ends in Request (id `role:PaymentRequest`)
- Maps to entity [`Payment`](Payment.md) — inferred: name PaymentRequest without its suffix; 2 of 3 model properties shared (id `model:PaymentRequest->Payment`)

## Properties

| Property | Type | Required | Access | Default | Attributes |
|---|---|---|---|---|---|
| `InvoiceId` | `long` | required | get init | — | — |
| `Amount` | `decimal` | required | get init | — | `[Range(0.01, 100000)]` |
| `MethodCode` | `string` | required | get init | — | `[MaxLength(20)]` |

## Exchanged

| Method | Direction |
|---|---|
| `BillingAccess.AddPayment` | takes |
| `BillingManager.RecordPayment` | takes |
| `PaymentGatewayAccess.Capture` | takes |
