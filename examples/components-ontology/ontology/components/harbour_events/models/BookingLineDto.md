---
type: "Model"
id: "HarbourEvents.Contracts.BookingLineDto"
kind: "model"
role: "Contract"
codebase: "harbour_events"
description: "Contract BookingLineDto: 3 properties"
---

# `BookingLineDto` — Contract

[Summary](../summary.md) · [view](../view.html#m=BookingLineDto)

- Type: `HarbourEvents.Contracts.BookingLineDto` (class) at `Contracts/BookingContracts.cs:29`
- Role: Contract — inferred: name ends in Dto (id `role:BookingLineDto`)
- Maps to entity [`BookingLine`](BookingLine.md) — inferred: name BookingLineDto without its suffix; 2 of 3 model properties shared (id `model:BookingLineDto->BookingLine`)

## Properties

| Property | Type | Required | Access | Default | Attributes |
|---|---|---|---|---|---|
| `TicketTypeId` | `long` | — | get init | — | — |
| `Quantity` | `int` | — | get init | — | `[Range(1, 10)]` |
| `UnitPrice` | `decimal` | — | get init | — | — |

## Exchanged

| Method | Direction |
|---|---|
| `BillingAccess.CreateInvoice` | takes |
| `BookingAccess.Lines` | returns |
