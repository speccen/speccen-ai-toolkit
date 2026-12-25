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

- Type: `HarbourEvents.Managers.CateringManager` (class) at `Managers/CateringManager.cs:23`
- Role: Manager — inferred: name ends in Manager (id `role:CateringManager`)
- Dependencies: `ICateringAccess`, `ILogger`, `IMailAccess`

## Service contract

- `Task<IReadOnlyList<string>> Menus()` — `ICateringManager` · `Managers/CateringManager.cs:10` · declared
- `Task<Outcome<CateringOrder>> Order(CateringOrder order)` — `ICateringManager` · `Managers/CateringManager.cs:13` · declared · models [`CateringOrder`](../models/CateringOrder.md), [`Outcome`](../models/Outcome.md)
- `Task<Outcome<CateringOrder>> ChangeMenu(long eventId, string menu)` — `ICateringManager` · `Managers/CateringManager.cs:16` · declared · models [`CateringOrder`](../models/CateringOrder.md), [`Outcome`](../models/Outcome.md)
- `Task Repeat(long eventId, long nextEventId)` — `ICateringManager` · `Managers/CateringManager.cs:19` · declared

## Operations

### Menus

`Managers/CateringManager.cs:36`

- Signature: `Task<IReadOnlyList<string>> Menus()`
- Contract: `ICateringManager.Menus`
- Takes: —
- Returns: —
- Reaches: `CateringAccess.Menus`
- Tables: none
- External APIs: `CateringAccess`

### Order

`Managers/CateringManager.cs:38`

- Signature: `Task<Outcome<CateringOrder>> Order(CateringOrder order)`
- Contract: `ICateringManager.Order`
- Takes: [`CateringOrder`](../models/CateringOrder.md)
- Returns: [`Outcome`](../models/Outcome.md), [`CateringOrder`](../models/CateringOrder.md)
- Reaches: `CateringAccess.Save`, `MailAccess.SendCateringNotice`
- Tables: none
- External APIs: `CateringAccess`, `MailAccess`

### ChangeMenu

`Managers/CateringManager.cs:57`

- Signature: `Task<Outcome<CateringOrder>> ChangeMenu(long eventId, string menu)`
- Contract: `ICateringManager.ChangeMenu`
- Takes: —
- Returns: [`Outcome`](../models/Outcome.md), [`CateringOrder`](../models/CateringOrder.md)
- Reaches: `CateringAccess.Find`, `CateringAccess.Save`
- Tables: none
- External APIs: `CateringAccess`

### Repeat

`Managers/CateringManager.cs:70`

- Signature: `Task Repeat(long eventId, long nextEventId)`
- Contract: `ICateringManager.Repeat`
- Takes: —
- Returns: —
- Reaches: `CateringAccess.Find`, `CateringAccess.Save`
- Tables: none
- External APIs: `CateringAccess`

## Calls out

| From | To | Provenance | Allowed | At | Id |
|---|---|---|---|---|---|
| `CateringManager.ChangeMenu` | `CateringAccess.Find` | declared: registered at Program.cs:27 | yes | `Managers/CateringManager.cs:59` | `call:CateringManager.ChangeMenu->CateringAccess.Find` |
| `CateringManager.ChangeMenu` | `CateringAccess.Save` | declared: registered at Program.cs:27 | yes | `Managers/CateringManager.cs:63` | `call:CateringManager.ChangeMenu->CateringAccess.Save` |
| `CateringManager.Menus` | `CateringAccess.Menus` | declared: registered at Program.cs:27 | yes | `Managers/CateringManager.cs:36` | `call:CateringManager.Menus->CateringAccess.Menus` |
| `CateringManager.Order` | `CateringAccess.Save` | declared: registered at Program.cs:27 | yes | `Managers/CateringManager.cs:40` | `call:CateringManager.Order->CateringAccess.Save` |
| `CateringManager.Order` | `MailAccess.SendCateringNotice` | declared: registered at Program.cs:25 | yes | `Managers/CateringManager.cs:46` | `call:CateringManager.Order->MailAccess.SendCateringNotice` |
| `CateringManager.Repeat` | `CateringAccess.Find` | declared: registered at Program.cs:27 | yes | `Managers/CateringManager.cs:72` | `call:CateringManager.Repeat->CateringAccess.Find` |
| `CateringManager.Repeat` | `CateringAccess.Save` | declared: registered at Program.cs:27 | yes | `Managers/CateringManager.cs:77` | `call:CateringManager.Repeat->CateringAccess.Save` |

## Calls in

None.
