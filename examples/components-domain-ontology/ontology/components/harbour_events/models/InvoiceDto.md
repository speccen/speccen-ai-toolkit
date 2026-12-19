---
type: "Model"
id: "HarbourEvents.Contracts.InvoiceDto"
kind: "model"
role: "Contract"
codebase: "harbour_events"
description: "Contract InvoiceDto: 5 properties"
---

# `InvoiceDto` — Contract

[Summary](../summary.md) · [view](../view.html#m=InvoiceDto)

- Type: `HarbourEvents.Contracts.InvoiceDto` (class) at `Contracts/BillingContracts.cs:5`
- Role: Contract — inferred: name ends in Dto (id `role:InvoiceDto`)
- Maps to entity [`Invoice`](Invoice.md) — declared: AutoMapper CreateMap at Mapping/HarbourProfile.cs:12 (with ReverseMap) (id `model:InvoiceDto->Invoice`)
- Contains: [`InvoiceLineDto`](InvoiceLineDto.md)

## Properties

| Property | Type | Required | Access | Default | Attributes |
|---|---|---|---|---|---|
| `Id` | `long` | — | get set | — | — |
| `Number` | `string` | — | get set | `""` | `[Required]` `[MaxLength(30)]` |
| `IssuedOn` | `DateOnly` | — | get set | — | — |
| `Total` | `decimal` | — | get set | — | — |
| `Lines` | `List<InvoiceLineDto>` | — | get set | `new()` | — |

## Exchanged

| Method | Direction |
|---|---|
| `BillingAccess.CreateInvoice` | returns |
| `InvoicingEngine.Compose` | returns |
| `MailAccess.SendInvoice` | takes |
