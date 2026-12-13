---
type: "Model"
id: "HarbourEvents.Contracts.PaymentReceipt"
kind: "model"
role: "Contract"
codebase: "harbour_events"
description: "Contract PaymentReceipt: 2 properties"
---

# `PaymentReceipt` — Contract

[Summary](../summary.md) · [view](../view.html#m=PaymentReceipt)

- Type: `HarbourEvents.Contracts.PaymentReceipt` (class) at `Contracts/BillingContracts.cs:35`
- Role: Contract — inferred: in folder Contracts/ (id `role:PaymentReceipt`)

## Properties

| Property | Type | Required | Access | Default | Attributes |
|---|---|---|---|---|---|
| `ProviderRef` | `string` | required | get init | — | — |
| `PaidAt` | `DateTimeOffset` | — | get init | — | — |

## Exchanged

| Method | Direction |
|---|---|
| `BillingAccess.AddPayment` | takes |
| `BillingManager.RecordPayment` | returns |
| `PaymentGatewayAccess.Capture` | returns |
