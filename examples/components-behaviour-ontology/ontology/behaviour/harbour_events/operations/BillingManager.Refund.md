---
type: "Operation"
kind: "ontology-behaviour"
codebase: "harbour_events"
operation: "BillingManager.Refund"
description: "How BillingManager.Refund behaves: 1 integration rules, 3 rules and constraints in play"
---

# BillingManager.Refund

[Summary](../summary.md) · [Component](../../../components/harbour_events/components/BillingManager.md)

`BillingManager.Refund` reaches 2 component methods. `RefundRequest.Reason` has the attribute `[Required]`. Model binding can reject a request that breaks it. It reaches the table `billing.refund`. 1 domain rule and 2 data-store constraints are in play.

## Steps

- calls [`PaymentGatewayAccess.Refund`](../../../components/harbour_events/components/PaymentGatewayAccess.md) at `Managers/BillingManager.cs:44`
- calls [`BillingAccess.AddRefund`](../../../components/harbour_events/components/BillingAccess.md) at `Managers/BillingManager.cs:45`

## Rules triggering the behaviour

| Rule | Kind | Explanation | Where | Provenance | Depends on | Statement |
|---|---|---|---|---|---|---|
| `reject:RefundRequest.Reason@Required` | reject | `RefundRequest.Reason` has the attribute `[Required]`. Model binding can reject a request that breaks it. | `Contracts/BillingContracts.cs:33` (declared) | declared | — | — |

## Rules in the DSL

```text
// reject:RefundRequest.Reason@Required
every RefundRequest:
  require Reason != null && Reason.matches("\\S") else stop
```

## Conditions and constraints

| Source | Condition or constraint | Where | Provenance |
|---|---|---|---|
| `reject:RefundRequest.Reason@Required` | `[Required]` | `Contracts/BillingContracts.cs:33` (declared) | declared |
| [`billing.refund`](../../../data-stores/harbour_events/tables/billing.refund.md) check `refund_amount_check` | `(amount > (0)::numeric)` | database | inferred — the chain reaches its table |
| [`billing.refund`](../../../data-stores/harbour_events/tables/billing.refund.md) foreign key `refund_payment_id_fkey` | `(payment_id) → billing.payment (id)` | database | inferred — the chain reaches its table |

## Invariants in play

| Domain rule | Kind | Link provenance | Why it is in play |
|---|---|---|---|
| [`side-effect:Refund.created_at@default`](../../../domain/harbour_events/entities/Refund.md#r=side-effect%3ARefund.created_at%40default) | side-effect | inferred | the chain reaches its table |

The domain rules are on the entity pages in [`domain/harbour_events/entities/`](../../../domain/harbour_events/entities/).
