---
type: "Component"
id: "HarbourEvents.Access.PaymentGatewayAccess"
kind: "component"
role: "ResourceAccess"
codebase: "harbour_events"
description: "ResourceAccess PaymentGatewayAccess: operations, calls and links"
---

# `PaymentGatewayAccess` — ResourceAccess

[Summary](../summary.md) · [view](../view.html#c=PaymentGatewayAccess)

- Type: `HarbourEvents.Access.PaymentGatewayAccess` (class) at `Access/PaymentGatewayAccess.cs:12`
- Role: ResourceAccess — inferred: name ends in Access (id `role:PaymentGatewayAccess`)
- Dependencies: `IHttpClientFactory`

## Service contract

- `Task<PaymentReceipt> Capture(PaymentRequest request)` — `IPaymentGatewayAccess` · `Access/PaymentGatewayAccess.cs:7` · declared · models [`PaymentReceipt`](../models/PaymentReceipt.md), [`PaymentRequest`](../models/PaymentRequest.md)
- `Task Refund(RefundRequest request)` — `IPaymentGatewayAccess` · `Access/PaymentGatewayAccess.cs:8` · declared · models [`RefundRequest`](../models/RefundRequest.md)

## Calls out

None.

## Calls in

| From | To | Provenance | Allowed | At | Id |
|---|---|---|---|---|---|
| `BillingManager.RecordPayment` | `PaymentGatewayAccess.Capture` | inferred: only implementer of IPaymentGatewayAccess (not registered) | yes | `Managers/BillingManager.cs:37` | `call:BillingManager.RecordPayment->PaymentGatewayAccess.Capture` |
| `BillingManager.Refund` | `PaymentGatewayAccess.Refund` | inferred: only implementer of IPaymentGatewayAccess (not registered) | yes | `Managers/BillingManager.cs:44` | `call:BillingManager.Refund->PaymentGatewayAccess.Refund` |

## External APIs

| API | Host | Methods | Provenance | At | Id |
|---|---|---|---|---|---|
| `PaymentGateway` | api.payments.example | Capture, Refund | declared: CreateClient("PaymentGateway") at Access/PaymentGatewayAccess.cs:18 | `Access/PaymentGatewayAccess.cs:23` | `api:PaymentGatewayAccess->PaymentGateway` |
