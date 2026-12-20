---
type: "Model"
id: "HarbourEvents.Contracts.BookRequest"
kind: "model"
role: "Request"
codebase: "harbour_events"
description: "Request BookRequest: 3 properties"
---

# `BookRequest` — Request

[Summary](../summary.md) · [view](../view.html#m=BookRequest)

> A request to book tickets of one event for one person.

- Type: `HarbourEvents.Contracts.BookRequest` (record) at `Contracts/BookingContracts.cs:7`
- Role: Request — inferred: name ends in Request (id `role:BookRequest`)

## Properties

| Property | Type | Required | Access | Default | Attributes |
|---|---|---|---|---|---|
| `EventId` | `long` | required | get init | — | — |
| `PersonId` | `long` | required | get init | — | — |
| `Quantity` | `int` | required | get init | — | `[Range(1, 10)]` |

## Exchanged

| Method | Direction |
|---|---|
| `BookingAccess.Create` | takes |
| `BookingManager.Book` | takes |
| `BookingsController.Post` | takes |
