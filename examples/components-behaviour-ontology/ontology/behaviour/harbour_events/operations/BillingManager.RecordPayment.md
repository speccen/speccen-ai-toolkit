---
type: "Operation"
kind: "ontology-behaviour"
codebase: "harbour_events"
operation: "BillingManager.RecordPayment"
description: "How BillingManager.RecordPayment behaves: 3 integration rules, 4 rules and constraints in play"
---

# BillingManager.RecordPayment

[Summary](../summary.md) · [Component](../../../components/harbour_events/components/BillingManager.md)

`BillingManager.RecordPayment` reaches 2 component methods. `BillingManager.RecordPayment` passes `receipt` to `BillingAccess.AddPayment` as `receipt`. The value comes from `PaymentGatewayAccess.Capture`. `PaymentRequest.Amount` has the attribute `[Range(0.01, 100000)]`. Model binding can reject a request that breaks it. `PaymentRequest.MethodCode` has the attribute `[MaxLength(20)]`. Model binding can reject a request that breaks it. It reaches the table `billing.payment`. 1 domain rule and 3 data-store constraints are in play.

## Steps

- calls [`PaymentGatewayAccess.Capture`](../../../components/harbour_events/components/PaymentGatewayAccess.md) at `Managers/BillingManager.cs:37`
- calls [`BillingAccess.AddPayment`](../../../components/harbour_events/components/BillingAccess.md) at `Managers/BillingManager.cs:38` · `derive:BillingManager.RecordPayment->BillingAccess.AddPayment.receipt`

## Rules triggering the behaviour

| Rule | Kind | Explanation | Where | Provenance | Depends on | Statement |
|---|---|---|---|---|---|---|
| `derive:BillingManager.RecordPayment->BillingAccess.AddPayment.receipt` | derive | `BillingManager.RecordPayment` passes `receipt` to `BillingAccess.AddPayment` as `receipt`. The value comes from `PaymentGatewayAccess.Capture`. | `Managers/BillingManager.cs:38` (declared) | declared | — | — |
| `reject:PaymentRequest.Amount@Range` | reject | `PaymentRequest.Amount` has the attribute `[Range(0.01, 100000)]`. Model binding can reject a request that breaks it. | `Contracts/BillingContracts.cs:31` (declared) | declared | — | — |
| `reject:PaymentRequest.MethodCode@MaxLength` | reject | `PaymentRequest.MethodCode` has the attribute `[MaxLength(20)]`. Model binding can reject a request that breaks it. | `Contracts/BillingContracts.cs:31` (declared) | declared | — | — |

## Rules in the DSL

```text
// derive:BillingManager.RecordPayment->BillingAccess.AddPayment.receipt
on BillingManager.RecordPayment
call receipt = PaymentGatewayAccess.Capture
call BillingAccess.AddPayment(receipt: receipt)

// reject:PaymentRequest.Amount@Range
every PaymentRequest:
  require Amount >= 0.01 && Amount <= 100000 else stop

// reject:PaymentRequest.MethodCode@MaxLength
every PaymentRequest:
  require MethodCode == null || MethodCode.size() <= 20 else stop
```

## Conditions and constraints

| Source | Condition or constraint | Where | Provenance |
|---|---|---|---|
| `reject:PaymentRequest.Amount@Range` | `[Range(0.01, 100000)]` | `Contracts/BillingContracts.cs:31` (declared) | declared |
| `reject:PaymentRequest.MethodCode@MaxLength` | `[MaxLength(20)]` | `Contracts/BillingContracts.cs:31` (declared) | declared |
| [`billing.payment`](../../../data-stores/harbour_events/tables/billing.payment.md) unique `payment_provider_ref_key` | `provider_ref` | database | inferred — the chain reaches its table |
| [`billing.payment`](../../../data-stores/harbour_events/tables/billing.payment.md) foreign key `payment_invoice_id_fkey` | `(invoice_id) → billing.invoice (id)` | database | inferred — the chain reaches its table |
| [`billing.payment`](../../../data-stores/harbour_events/tables/billing.payment.md) foreign key `payment_method_code_fkey` | `(method_code) → billing.payment_method (code)` | database | inferred — the chain reaches its table |

## Invariants in play

| Domain rule | Kind | Link provenance | Why it is in play |
|---|---|---|---|
| [`side-effect:Payment.created_at@default`](../../../domain/harbour_events/entities/Payment.md#r=side-effect%3APayment.created_at%40default) | side-effect | inferred | the chain reaches its table |

The domain rules are on the entity pages in [`domain/harbour_events/entities/`](../../../domain/harbour_events/entities/).
