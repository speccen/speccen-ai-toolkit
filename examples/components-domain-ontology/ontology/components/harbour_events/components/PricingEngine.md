---
type: "Component"
id: "HarbourEvents.Engines.PricingEngine"
kind: "component"
role: "Engine"
codebase: "harbour_events"
description: "Engine PricingEngine: operations, calls and links"
---

# `PricingEngine` — Engine

[Summary](../summary.md) · [view](../view.html#c=PricingEngine)

- Type: `HarbourEvents.Engines.PricingEngine` (class) at `Engines/PricingEngine.cs:8`
- Role: Engine — inferred: name ends in Engine (id `role:PricingEngine`)
- Dependencies: none

## Service contract

- `decimal Price(object ticketType, int quantity)` — `IPricingEngine` · `Engines/PricingEngine.cs:5` · declared

## Calls out

None.

## Calls in

| From | To | Provenance | Allowed | At | Id |
|---|---|---|---|---|---|
| `BookingManager.Book` | `PricingEngine.Price` | declared: registered at Program.cs:14 | yes | `Managers/BookingManager.cs:35` | `call:BookingManager.Book->PricingEngine.Price` |
