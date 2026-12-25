---
type: "Component"
id: "HarbourEvents.Access.CateringAccess"
kind: "component"
role: "ResourceAccess"
codebase: "harbour_events"
description: "ResourceAccess CateringAccess: operations, calls and links"
---

# `CateringAccess` — ResourceAccess

[Summary](../summary.md) · [view](../view.html#c=CateringAccess)

- Type: `HarbourEvents.Access.CateringAccess` (class) at `Access/CateringAccess.cs:14`
- Role: ResourceAccess — inferred: name ends in Access (id `role:CateringAccess`)
- Dependencies: `HttpClient`

## Service contract

- `Task<Outcome<CateringOrder>> Find(long eventId)` — `ICateringAccess` · `Access/CateringAccess.cs:8` · declared · models [`CateringOrder`](../models/CateringOrder.md), [`Outcome`](../models/Outcome.md)
- `Task<Outcome<CateringOrder>> Save(CateringOrder order)` — `ICateringAccess` · `Access/CateringAccess.cs:9` · declared · models [`CateringOrder`](../models/CateringOrder.md), [`Outcome`](../models/Outcome.md)
- `Task<IReadOnlyList<string>> Menus()` — `ICateringAccess` · `Access/CateringAccess.cs:10` · declared

## Calls out

None.

## Calls in

| From | To | Provenance | Allowed | At | Id |
|---|---|---|---|---|---|
| `CateringManager.ChangeMenu` | `CateringAccess.Find` | declared: registered at Program.cs:27 | yes | `Managers/CateringManager.cs:97` | `call:CateringManager.ChangeMenu->CateringAccess.Find` |
| `CateringManager.ChangeMenu` | `CateringAccess.Save` | declared: registered at Program.cs:27 | yes | `Managers/CateringManager.cs:101` | `call:CateringManager.ChangeMenu->CateringAccess.Save` |
| `CateringManager.Menus` | `CateringAccess.Menus` | declared: registered at Program.cs:27 | yes | `Managers/CateringManager.cs:74` | `call:CateringManager.Menus->CateringAccess.Menus` |
| `CateringManager.Order` | `CateringAccess.Save` | declared: registered at Program.cs:27 | yes | `Managers/CateringManager.cs:78` | `call:CateringManager.Order->CateringAccess.Save` |
| `CateringManager.Repeat` | `CateringAccess.Find` | declared: registered at Program.cs:27 | yes | `Managers/CateringManager.cs:110` | `call:CateringManager.Repeat->CateringAccess.Find` |
| `CateringManager.Repeat` | `CateringAccess.Save` | declared: registered at Program.cs:27 | yes | `Managers/CateringManager.cs:115` | `call:CateringManager.Repeat->CateringAccess.Save` |
| `CateringManager.RepeatForSeason` | `CateringAccess.Find` | declared: registered at Program.cs:27 | yes | `Managers/CateringManager.cs:126` | `call:CateringManager.RepeatForSeason->CateringAccess.Find` |
| `CateringManager.RepeatForSeason` | `CateringAccess.Save` | declared: registered at Program.cs:27 | yes | `Managers/CateringManager.cs:115` | `call:CateringManager.RepeatForSeason->CateringAccess.Save` |

## External APIs

| API | Host | Methods | Provenance | At | Id |
|---|---|---|---|---|---|
| `CateringAccess` | api.caterer.example | Find, Save, Menus | declared: typed client registered at Program.cs:27 | `Access/CateringAccess.cs:25` | `api:CateringAccess->CateringAccess` |
