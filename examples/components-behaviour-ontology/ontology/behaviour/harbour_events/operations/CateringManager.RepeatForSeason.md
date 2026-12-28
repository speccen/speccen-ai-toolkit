---
type: "Operation"
kind: "ontology-behaviour"
codebase: "harbour_events"
operation: "CateringManager.RepeatForSeason"
description: "How CateringManager.RepeatForSeason behaves: 8 integration rules, 4 rules and constraints in play"
---

# CateringManager.RepeatForSeason

[Summary](../summary.md) · [Component](../../../components/harbour_events/components/CateringManager.md)

`CateringManager.RepeatForSeason` reaches 4 component methods. `CateringManager.RepeatForSeason` returns early when `seats.Count == 0` is true. Then it does not call `CateringAccess.Find`. When `CateringAccess.Find` returns a fault, `CateringManager.RepeatForSeason` throws `InvalidOperationException`. When `CateringAccess.Find` returns a fault, `CateringManager.Repeat` throws `InvalidOperationException`. `CateringManager.Repeat` throws `InvalidOperationException` when `found.IsFault` is true. Then it does not call `CateringAccess.Save`. `CateringManager.Repeat` passes `found.Value! with { EventId = nextEventId }` to `CateringAccess.Save` as `order`. The caller calculates the value. When `CateringAccess.Save` returns a fault, `CateringManager.Repeat` ignores it and continues. `CateringManager.RepeatForSeason` publishes `SeasonOrdered`. `SeasonOrderedHandler.Handle` handles it. The handler reaches `MailAccess.SendCateringNotice`. `CateringManager.RepeatForSeason` runs only when `user.Role == "Planner"` is true. If not, the caller gets `NotAuthorized`. It reaches the tables `core.Speakers` and `events.seat`. 2 domain rules and 2 data-store constraints are in play.

## Steps

- calls [`EventAccess.FreeSeats`](../../../components/harbour_events/components/EventAccess.md) at `Managers/CateringManager.cs:122`
- returns when `seats.Count == 0` is true, at `Managers/CateringManager.cs:123` · `reject:CateringManager.RepeatForSeason#0117bc2c`
- calls [`CateringAccess.Find`](../../../components/harbour_events/components/CateringAccess.md) at `Managers/CateringManager.cs:126` · `failure:CateringManager.RepeatForSeason->CateringAccess.Find@fault`
- runs its own method `CateringManager.Repeat` at `Managers/CateringManager.cs:133`
  - calls [`CateringAccess.Find`](../../../components/harbour_events/components/CateringAccess.md) at `Managers/CateringManager.cs:110` · `failure:CateringManager.Repeat->CateringAccess.Find@fault`
  - throws when `found.IsFault` is true, at `Managers/CateringManager.cs:111` · `reject:CateringManager.Repeat#634ceb5c`
  - calls [`CateringAccess.Save`](../../../components/harbour_events/components/CateringAccess.md) at `Managers/CateringManager.cs:115` · `derive:CateringManager.Repeat->CateringAccess.Save.order` · `failure:CateringManager.Repeat->CateringAccess.Save@fault`
- publishes `SeasonOrdered`; `SeasonOrderedHandler.Handle` handles it, at `Managers/CateringManager.cs:136` · `sequence:SeasonOrdered=>SeasonOrderedHandler.Handle`
  - calls [`MailAccess.SendCateringNotice`](../../../components/harbour_events/components/MailAccess.md) at `Managers/CateringManager.cs:41`

## Rules triggering the behaviour

| Rule | Kind | Explanation | Where | Provenance | Depends on | Statement |
|---|---|---|---|---|---|---|
| `reject:CateringManager.RepeatForSeason#0117bc2c` | reject | `CateringManager.RepeatForSeason` returns early when `seats.Count == 0` is true. Then it does not call `CateringAccess.Find`. | `Managers/CateringManager.cs:123` (declared) | declared | — | — |
| `failure:CateringManager.RepeatForSeason->CateringAccess.Find@fault` | failure | When `CateringAccess.Find` returns a fault, `CateringManager.RepeatForSeason` throws `InvalidOperationException`. | `Managers/CateringManager.cs:127` (declared) | declared | — | — |
| `failure:CateringManager.Repeat->CateringAccess.Find@fault` | failure | When `CateringAccess.Find` returns a fault, `CateringManager.Repeat` throws `InvalidOperationException`. | `Managers/CateringManager.cs:111` (declared) | declared | — | — |
| `reject:CateringManager.Repeat#634ceb5c` | reject | `CateringManager.Repeat` throws `InvalidOperationException` when `found.IsFault` is true. Then it does not call `CateringAccess.Save`. | `Managers/CateringManager.cs:111` (declared) | declared | — | — |
| `derive:CateringManager.Repeat->CateringAccess.Save.order` | derive | `CateringManager.Repeat` passes `found.Value! with { EventId = nextEventId }` to `CateringAccess.Save` as `order`. The caller calculates the value. | `Managers/CateringManager.cs:115` (declared) | declared | — | — |
| `failure:CateringManager.Repeat->CateringAccess.Save@fault` | failure | When `CateringAccess.Save` returns a fault, `CateringManager.Repeat` ignores it and continues. | `Managers/CateringManager.cs:115` (declared) | declared | — | — |
| `sequence:SeasonOrdered=>SeasonOrderedHandler.Handle` | sequence | `CateringManager.RepeatForSeason` publishes `SeasonOrdered`. `SeasonOrderedHandler.Handle` handles it. The handler reaches `MailAccess.SendCateringNotice`. | `Managers/CateringManager.cs:136` (declared); `Managers/CateringManager.cs:30` (declared) | declared | — | — |
| `permission:CateringManager.RepeatForSeason#97610c68` | permission | `CateringManager.RepeatForSeason` runs only when `user.Role == "Planner"` is true. If not, the caller gets `NotAuthorized`. | `Managers/CateringManager.cs:22` (declared) | declared | — | — |

## Rules in the DSL

```text
// reject:CateringManager.RepeatForSeason#0117bc2c
on CateringManager.RepeatForSeason
require seats.Count != 0 else return

// failure:CateringManager.RepeatForSeason->CateringAccess.Find@fault
on CateringManager.RepeatForSeason
call CateringAccess.Find
  on fault:
    throw InvalidOperationException

// failure:CateringManager.Repeat->CateringAccess.Find@fault
on CateringManager.Repeat
call CateringAccess.Find
  on fault:
    throw InvalidOperationException

// reject:CateringManager.Repeat#634ceb5c
on CateringManager.Repeat
require !found.IsFault else throw InvalidOperationException

// failure:CateringManager.Repeat->CateringAccess.Save@fault
on CateringManager.Repeat
call CateringAccess.Save
  on fault:
    ignore

// sequence:SeasonOrdered=>SeasonOrderedHandler.Handle
// CateringManager.RepeatForSeason publishes SeasonOrdered
on SeasonOrdered
call SeasonOrderedHandler.Handle

// permission:CateringManager.RepeatForSeason#97610c68
on CateringManager.RepeatForSeason
require user.Role == "Planner" else NotAuthorized
```

Rules with no DSL text:

- `derive:CateringManager.Repeat->CateringAccess.Save.order` — `with` has no certain form in the DSL.

## Conditions and constraints

| Source | Condition or constraint | Where | Provenance |
|---|---|---|---|
| `reject:CateringManager.RepeatForSeason#0117bc2c` | `seats.Count == 0` | `Managers/CateringManager.cs:123` (declared) | declared |
| `reject:CateringManager.Repeat#634ceb5c` | `found.IsFault` | `Managers/CateringManager.cs:111` (declared) | declared |
| `permission:CateringManager.RepeatForSeason#97610c68` | `user.Role == "Planner"` | `Managers/CateringManager.cs:22` (declared) | declared |
| [`events.seat`](../../../data-stores/harbour_events/tables/events.seat.md) unique `seat_location_id_row_label_number_key` | `location_id, row_label, number` | database | inferred — the chain reaches its table |
| [`events.seat`](../../../data-stores/harbour_events/tables/events.seat.md) foreign key `seat_location_id_fkey` | `(location_id) → core.location (id)` | database | inferred — the chain reaches its table |

## Invariants in play

| Domain rule | Kind | Link provenance | Why it is in play |
|---|---|---|---|
| [`side-effect:Seat.Accessible@default`](../../../domain/harbour_events/entities/Seat.md#r=side-effect%3ASeat.Accessible%40default) | side-effect | inferred | the chain reaches its table |
| [`side-effect:Seat.created_at@default`](../../../domain/harbour_events/entities/Seat.md#r=side-effect%3ASeat.created_at%40default) | side-effect | inferred | the chain reaches its table |

The domain rules are on the entity pages in [`domain/harbour_events/entities/`](../../../domain/harbour_events/entities/).
