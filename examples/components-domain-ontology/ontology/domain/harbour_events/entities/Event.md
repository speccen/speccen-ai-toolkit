---
type: "Entity"
kind: "entity-domain"
id: "Event"
codebase: "harbour_events"
description: "State rules of Event: 1 state properties, 5 rules"
---

# `Event` — state rules

Model: [`Event`](../../../components/harbour_events/models/Event.md) in the components layer.

## State properties

| Property | Type | How it is known |
|---|---|---|
| `StatusCode` | `string` | declared — a string named like a state (Status, State, Stage, StatusCode) |

## Lifecycles

### `lifecycle:Event.StatusCode`

- Provenance: **declared**
- States: `published` (written at Access/EventAccess.cs:33, index filter event_upcoming_idx)
- The full set of states is held as data in `events.event_status`; the ontology does not read it.
- Transitions: `transition:Event.StatusCode->published@EventAccess.SetStatus`
- Governs: column `events.event.status_code`, entity `Event`, property `Event.StatusCode`
- Enforced at:
  - `Data/Entities.cs:25` — `Event.StatusCode` (declared)

## Transitions

### `transition:Event.StatusCode->published@EventAccess.SetStatus`

- Provenance: **declared**
- To: `published`
- Operations: [`EventManager.Publish`](../../../components/harbour_events/components/EventManager.md)
- Governs: column `events.event.status_code`, method `EventAccess.SetStatus`, property `Event.StatusCode`
- Enforced at:
  - `Access/EventAccess.cs:33` — `ev!.StatusCode = status` (declared)
  - `Managers/EventManager.cs:26` — `EventManager.Publish → EventAccess.SetStatus(eventId, "published")` (declared)

## Cross-field invariants

### `invariant:Event@event_period_check`

- Provenance: **declared**
- Condition: `(ends_at > starts_at)`
- Governs: column `events.event.ends_at`, column `events.event.starts_at`, entity `Event`, table `events.event`
- Enforced at:
  - `events.event` event_period_check — `(ends_at > starts_at)` (declared)

## Implicit side effects

### `side-effect:Event.created_at@default`

- Provenance: **declared**
- Effect: database default now()
- Governs: column `events.event.created_at`
- Enforced at:
  - `events.event` default of created_at — `now()` (declared)

## Hidden visibility

### `visibility:Event@event_upcoming_idx`

- Provenance: **inferred**
- Effect: indexes only the rows that match the filter
- Governs: entity `Event`, table `events.event`
- Enforced at:
  - `events.event` event_upcoming_idx — `((status_code)::text = 'published'::text)` (inferred, a filtered index does not hide rows; it shows that queries read the rows that match its filter)
