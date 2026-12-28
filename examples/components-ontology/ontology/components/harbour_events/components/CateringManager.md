---
type: "Component"
id: "HarbourEvents.Managers.CateringManager"
kind: "component"
role: "Manager"
codebase: "harbour_events"
description: "Manager CateringManager: operations, calls and links"
---

# `CateringManager` — Manager

[Summary](../summary.md) · [view](../view.html#c=CateringManager)

- Type: `HarbourEvents.Managers.CateringManager` (class) at `Managers/CateringManager.cs:57`
- Role: Manager — inferred: name ends in Manager (id `role:CateringManager`)
- Dependencies: `ICateringAccess`, `IEventAccess`, `ILogger`, `IMailAccess`, `IPublisher`

## Service contract

- `Task<IReadOnlyList<string>> Menus()` — `ICateringManager` · `Managers/CateringManager.cs:11` · declared
- `Task<Outcome<CateringOrder>> Order(CateringOrder order)` — `ICateringManager` · `Managers/CateringManager.cs:14` · declared · models [`CateringOrder`](../models/CateringOrder.md), [`Outcome`](../models/Outcome.md)
- `Task<Outcome<CateringOrder>> ChangeMenu(long eventId, string menu)` — `ICateringManager` · `Managers/CateringManager.cs:17` · declared · models [`CateringOrder`](../models/CateringOrder.md), [`Outcome`](../models/Outcome.md)
- `Task Repeat(long eventId, long nextEventId)` — `ICateringManager` · `Managers/CateringManager.cs:20` · declared
- `Task RepeatForSeason(long eventId, IReadOnlyList<long> nextEventIds)` — `ICateringManager` · `Managers/CateringManager.cs:23` · declared

## Operations

### Menus

`Managers/CateringManager.cs:74`

- Signature: `Task<IReadOnlyList<string>> Menus()`
- Contract: `ICateringManager.Menus`
- Takes: —
- Returns: —
- Reaches: `CateringAccess.Menus`
- Tables: none
- External APIs: `CateringAccess`

### Order

`Managers/CateringManager.cs:76`

- Signature: `Task<Outcome<CateringOrder>> Order(CateringOrder order)`
- Contract: `ICateringManager.Order`
- Takes: [`CateringOrder`](../models/CateringOrder.md)
- Returns: [`Outcome`](../models/Outcome.md), [`CateringOrder`](../models/CateringOrder.md)
- Reaches: `CateringAccess.Save`, `MailAccess.SendCateringNotice`
- Tables: none
- External APIs: `CateringAccess`, `MailAccess`

### ChangeMenu

`Managers/CateringManager.cs:95`

- Signature: `Task<Outcome<CateringOrder>> ChangeMenu(long eventId, string menu)`
- Contract: `ICateringManager.ChangeMenu`
- Takes: —
- Returns: [`Outcome`](../models/Outcome.md), [`CateringOrder`](../models/CateringOrder.md)
- Reaches: `CateringAccess.Find`, `CateringAccess.Save`
- Tables: none
- External APIs: `CateringAccess`

### Repeat

`Managers/CateringManager.cs:108`

- Signature: `Task Repeat(long eventId, long nextEventId)`
- Contract: `ICateringManager.Repeat`
- Takes: —
- Returns: —
- Reaches: `CateringAccess.Find`, `CateringAccess.Save`
- Tables: none
- External APIs: `CateringAccess`

### RepeatForSeason

`Managers/CateringManager.cs:120`

- Signature: `Task RepeatForSeason(long eventId, IReadOnlyList<long> nextEventIds)`
- Contract: `ICateringManager.RepeatForSeason`
- Takes: —
- Returns: —
- Reaches: `CateringAccess.Find`, `CateringAccess.Save`, `EventAccess.FreeSeats`
- Tables: `core.Speakers`, `events.seat`
- External APIs: `CateringAccess`

## Calls out

| From | To | Provenance | Allowed | At | Id |
|---|---|---|---|---|---|
| `CateringManager.ChangeMenu` | `CateringAccess.Find` | declared: registered at Program.cs:27 | yes | `Managers/CateringManager.cs:97` | `call:CateringManager.ChangeMenu->CateringAccess.Find` |
| `CateringManager.ChangeMenu` | `CateringAccess.Save` | declared: registered at Program.cs:27 | yes | `Managers/CateringManager.cs:101` | `call:CateringManager.ChangeMenu->CateringAccess.Save` |
| `CateringManager.Menus` | `CateringAccess.Menus` | declared: registered at Program.cs:27 | yes | `Managers/CateringManager.cs:74` | `call:CateringManager.Menus->CateringAccess.Menus` |
| `CateringManager.Order` | `CateringAccess.Save` | declared: registered at Program.cs:27 | yes | `Managers/CateringManager.cs:78` | `call:CateringManager.Order->CateringAccess.Save` |
| `CateringManager.Order` | `MailAccess.SendCateringNotice` | declared: registered at Program.cs:25 | yes | `Managers/CateringManager.cs:84` | `call:CateringManager.Order->MailAccess.SendCateringNotice` |
| `CateringManager.Repeat` | `CateringAccess.Find` | declared: registered at Program.cs:27 | yes | `Managers/CateringManager.cs:110` | `call:CateringManager.Repeat->CateringAccess.Find` |
| `CateringManager.Repeat` | `CateringAccess.Save` | declared: registered at Program.cs:27 | yes | `Managers/CateringManager.cs:115` | `call:CateringManager.Repeat->CateringAccess.Save` |
| `CateringManager.RepeatForSeason` | `CateringAccess.Find` | declared: registered at Program.cs:27 | yes | `Managers/CateringManager.cs:126` | `call:CateringManager.RepeatForSeason->CateringAccess.Find` |
| `CateringManager.RepeatForSeason` | `CateringAccess.Save` | declared: registered at Program.cs:27 | yes | `Managers/CateringManager.cs:115` | `call:CateringManager.RepeatForSeason->CateringAccess.Save` |
| `CateringManager.RepeatForSeason` | `EventAccess.FreeSeats` | declared: registered at Program.cs:17, through Lazy<IEventAccess> | yes | `Managers/CateringManager.cs:122` | `call:CateringManager.RepeatForSeason->EventAccess.FreeSeats` |

## Calls in

None.
