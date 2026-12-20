---
type: "Operation"
kind: "ontology-behaviour"
codebase: "harbour_events"
operation: "EventManager.Publish"
description: "How EventManager.Publish behaves: 0 integration rules, 8 rules and constraints in play"
---

# EventManager.Publish

[Summary](../summary.md) · [Component](../../../components/harbour_events/components/EventManager.md)

`EventManager.Publish` reaches 1 component method. It sets `Event.StatusCode` to `published`. It reaches the table `events.event`. 5 domain rules and 3 data-store constraints are in play. No integration rule controls it.

## Steps

- calls [`EventAccess.SetStatus`](../../../components/harbour_events/components/EventAccess.md) at `Managers/EventManager.cs:26`
  - sets `Event.StatusCode` to `published` — [`transition:Event.StatusCode->published@EventAccess.SetStatus`](../../../domain/harbour_events/entities/Event.md#r=transition%3AEvent.StatusCode-%3Epublished%40EventAccess.SetStatus) (declared)

## Rules triggering the behaviour

No integration rule controls this operation.

## Conditions and constraints

| Source | Condition or constraint | Where | Provenance |
|---|---|---|---|
| [`events.event`](../../../data-stores/harbour_events/tables/events.event.md) check `event_period_check` | `(ends_at > starts_at)` | database | inferred — the chain reaches its table |
| [`events.event`](../../../data-stores/harbour_events/tables/events.event.md) foreign key `event_organisation_id_fkey` | `(organisation_id) → core.organisation (id)` | database | inferred — the chain reaches its table |
| [`events.event`](../../../data-stores/harbour_events/tables/events.event.md) foreign key `event_status_code_fkey` | `(status_code) → events.event_status (code)` | database | inferred — the chain reaches its table |

## Invariants in play

| Domain rule | Kind | Link provenance | Why it is in play |
|---|---|---|---|
| [`invariant:Event@event_period_check`](../../../domain/harbour_events/entities/Event.md#r=invariant%3AEvent%40event_period_check) | invariant | inferred | the chain reaches its table |
| [`lifecycle:Event.StatusCode`](../../../domain/harbour_events/entities/Event.md#r=lifecycle%3AEvent.StatusCode) | lifecycle | inferred | the chain reaches its table |
| [`side-effect:Event.created_at@default`](../../../domain/harbour_events/entities/Event.md#r=side-effect%3AEvent.created_at%40default) | side-effect | inferred | the chain reaches its table |
| [`transition:Event.StatusCode->published@EventAccess.SetStatus`](../../../domain/harbour_events/entities/Event.md#r=transition%3AEvent.StatusCode-%3Epublished%40EventAccess.SetStatus) | transition | declared | the rule names the operation |
| [`visibility:Event@event_upcoming_idx`](../../../domain/harbour_events/entities/Event.md#r=visibility%3AEvent%40event_upcoming_idx) | visibility | inferred | the chain reaches its table |

The domain rules are on the entity pages in [`domain/harbour_events/entities/`](../../../domain/harbour_events/entities/).
