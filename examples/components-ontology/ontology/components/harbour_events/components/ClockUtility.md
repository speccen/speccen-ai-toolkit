---
type: "Component"
id: "HarbourEvents.Utilities.ClockUtility"
kind: "component"
role: "Utility"
codebase: "harbour_events"
description: "Utility ClockUtility: operations, calls and links"
---

# `ClockUtility` — Utility

[Summary](../summary.md) · [view](../view.html#c=ClockUtility)

- Type: `HarbourEvents.Utilities.ClockUtility` (class) at `Utilities/ClockUtility.cs:9`
- Role: Utility — inferred: name ends in Utility (id `role:ClockUtility`)
- Dependencies: none

## Service contract

- `DateTimeOffset Now()` — `IClockUtility` · `Utilities/ClockUtility.cs:5` · declared
- `DateOnly Today()` — `IClockUtility` · `Utilities/ClockUtility.cs:6` · declared

## Calls out

None.

## Calls in

| From | To | Provenance | Allowed | At | Id |
|---|---|---|---|---|---|
| `EventManager.ListUpcoming` | `ClockUtility.Now` | declared: registered at Program.cs:20 | yes | `Managers/EventManager.cs:24` | `call:EventManager.ListUpcoming->ClockUtility.Now` |
| `InvoicingEngine.Compose` | `ClockUtility.Today` | declared: registered at Program.cs:20 | yes | `Engines/InvoicingEngine.cs:28` | `call:InvoicingEngine.Compose->ClockUtility.Today` |
