---
type: "Operation"
kind: "ontology-behaviour"
codebase: "harbour_events"
operation: "EventManager.ListUpcoming"
description: "How EventManager.ListUpcoming behaves: 1 integration rules, 3 rules and constraints in play"
---

# EventManager.ListUpcoming

[Summary](../summary.md) · [Component](../../../components/harbour_events/components/EventManager.md)

`EventManager.ListUpcoming` reaches 2 component methods. `EventManager.ListUpcoming` passes `_clock.Now()` to `EventAccess.SessionsAfter` as `moment`. The caller calculates the value. It reaches the table `events.session`. 1 domain rule and 2 data-store constraints are in play.

## Steps

- calls [`EventAccess.SessionsAfter`](../../../components/harbour_events/components/EventAccess.md) at `Managers/EventManager.cs:24` · `derive:EventManager.ListUpcoming->EventAccess.SessionsAfter.moment`
- calls [`ClockUtility.Now`](../../../components/harbour_events/components/ClockUtility.md) at `Managers/EventManager.cs:24`

## Rules triggering the behaviour

| Rule | Kind | Explanation | Where | Provenance | Depends on | Statement |
|---|---|---|---|---|---|---|
| `derive:EventManager.ListUpcoming->EventAccess.SessionsAfter.moment` | derive | `EventManager.ListUpcoming` passes `_clock.Now()` to `EventAccess.SessionsAfter` as `moment`. The caller calculates the value. | `Managers/EventManager.cs:24` (declared) | declared | — | — |

## Rules in the DSL

Rules with no DSL text:

- `derive:EventManager.ListUpcoming->EventAccess.SessionsAfter.moment` — `_clock.Now(…)` has no certain form in the DSL.

## Conditions and constraints

| Source | Condition or constraint | Where | Provenance |
|---|---|---|---|
| [`events.session`](../../../data-stores/harbour_events/tables/events.session.md) foreign key `session_event_id_fkey` | `(event_id) → events.event (id)` | database | inferred — the chain reaches its table |
| [`events.session`](../../../data-stores/harbour_events/tables/events.session.md) foreign key `session_location_id_fkey` | `(location_id) → core.location (id)` | database | inferred — the chain reaches its table |

## Invariants in play

| Domain rule | Kind | Link provenance | Why it is in play |
|---|---|---|---|
| [`side-effect:Session.created_at@default`](../../../domain/harbour_events/entities/Session.md#r=side-effect%3ASession.created_at%40default) | side-effect | inferred | the chain reaches its table |

The domain rules are on the entity pages in [`domain/harbour_events/entities/`](../../../domain/harbour_events/entities/).
