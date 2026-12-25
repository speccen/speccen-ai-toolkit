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

<a id="r=lifecycle:Event.StatusCode"></a>
### `lifecycle:Event.StatusCode`

- Explanation: `Event.StatusCode` has 1 known state: `published`. The database holds the full list of states in `events.event_status`. The ontology does not read it. 1 recorded write changes it.
- Provenance: **declared**
- DSL:

  ```text
  states Event.StatusCode: "published" held in events.event_status
  ```

- Statement (inferred): An event has a status. The code writes only published. The other statuses are rows of the event_status table.
- States: `published` (written at Access/EventAccess.cs:33, index filter event_upcoming_idx)
- The full set of states is held as data in `events.event_status`; the ontology does not read it.
- Transitions: `transition:Event.StatusCode->published@EventAccess.SetStatus`
- Governs: column `events.event.status_code`, entity `Event`, property `Event.StatusCode`
- Enforced at:
  - `Data/Entities.cs:25` — `Event.StatusCode` (declared)

## Transitions

<a id="r=transition:Event.StatusCode-&gt;published@EventAccess.SetStatus"></a>
### `transition:Event.StatusCode->published@EventAccess.SetStatus`

- Explanation: `EventAccess.SetStatus` sets `Event.StatusCode` to `published`. The value comes from `EventManager.Publish`. No guard checks the current state. The operation `EventManager.Publish` starts it.
- Provenance: **declared**
- DSL:

  ```text
  on EventAccess.SetStatus
  when status == "published"
  set Event.StatusCode = "published"
  ```

- Statement (inferred): An organiser publishes an event. Publish sets its status to published.
- To: `published`
- Operations: [`EventManager.Publish`](../../../behaviour/harbour_events/operations/EventManager.Publish.md)
- Governs: column `events.event.status_code`, method `EventAccess.SetStatus`, property `Event.StatusCode`
- Enforced at:
  - `Access/EventAccess.cs:33` — `ev!.StatusCode = status` (declared)
  - `Managers/EventManager.cs:26` — `EventManager.Publish → EventAccess.SetStatus(eventId, "published")` (declared)

## Cross-field invariants

<a id="r=invariant:Event@event_period_check"></a>
### `invariant:Event@event_period_check`

- Explanation: The database refuses a row of `events.event` unless `(ends_at > starts_at)` is true.
- Provenance: **declared**
- DSL:

  ```text
  every Event:
    require ends_at > starts_at else stop
  ```

- Statement (inferred): An event must end after it starts.
- Condition: `(ends_at > starts_at)`
- Governs: column `events.event.ends_at`, column `events.event.starts_at`, entity `Event`, table `events.event`
- Enforced at:
  - `events.event` event_period_check — `(ends_at > starts_at)` (declared)

## Implicit side effects

<a id="r=side-effect:Event.created_at@default"></a>
### `side-effect:Event.created_at@default`

- Explanation: The database sets `created_at` to `now()` when an insert gives no value.
- Provenance: **declared**
- DSL:

  ```text
  on Event.insert
  when !has(Event.created_at)
  set Event.created_at = now()
  ```

- Effect: database default now()
- Governs: column `events.event.created_at`
- Enforced at:
  - `events.event` default of created_at — `now()` (declared)

## Hidden visibility

<a id="r=visibility:Event@event_upcoming_idx"></a>
### `visibility:Event@event_upcoming_idx`

- Explanation: The index `event_upcoming_idx` covers only rows where `((status_code)::text = 'published'::text)` is true. It does not hide rows.
- Provenance: **inferred**
- DSL:

  ```text
  index event_upcoming_idx covers Event where status_code == "published"
  ```

- Statement (inferred): Queries for upcoming events read published events. The index does not hide other events.
- Effect: indexes only the rows that match the filter
- Governs: entity `Event`, table `events.event`
- Enforced at:
  - `events.event` event_upcoming_idx — `((status_code)::text = 'published'::text)` (inferred, a filtered index does not hide rows; it shows that queries read the rows that match its filter)
