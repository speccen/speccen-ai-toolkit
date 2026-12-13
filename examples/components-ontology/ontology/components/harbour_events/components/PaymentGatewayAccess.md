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

- Type: `HarbourEvents.Access.PaymentGatewayAccess` (class) at `Access/PaymentGatewayAccess.cs:10`
- Role: ResourceAccess — inferred: name ends in Access (id `role:PaymentGatewayAccess`)
- Dependencies: `IHttpClientFactory`

## Calls out

None.

## Calls in

| From | To | Provenance | Allowed | At | Id |
|---|---|---|---|---|---|
| `BillingManager.RecordPayment` | `PaymentGatewayAccess.Capture` | inferred: only implementer of IPaymentGatewayAccess (not registered) | yes | `Managers/BillingManager.cs:36` | `call:BillingManager.RecordPayment->PaymentGatewayAccess.Capture` |
| `BillingManager.Refund` | `PaymentGatewayAccess.Refund` | inferred: only implementer of IPaymentGatewayAccess (not registered) | yes | `Managers/BillingManager.cs:42` | `call:BillingManager.Refund->PaymentGatewayAccess.Refund` |

## External APIs

| API | Host | Methods | Provenance | At | Id |
|---|---|---|---|---|---|
| `PaymentGateway` | api.payments.example | Capture, Refund | declared: CreateClient("PaymentGateway") at Access/PaymentGatewayAccess.cs:16 | `Access/PaymentGatewayAccess.cs:21` | `api:PaymentGatewayAccess->PaymentGateway` |
