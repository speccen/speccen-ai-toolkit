---
type: "Entity"
kind: "entity-domain"
id: "Session"
codebase: "harbour_events"
description: "State rules of Session: 0 state properties, 1 rules"
---

# `Session` — state rules

Model: [`Session`](../../../components/harbour_events/models/Session.md) in the components layer.

## Implicit side effects

<a id="r=side-effect:Session.created_at@default"></a>
### `side-effect:Session.created_at@default`

- Explanation: The database sets `created_at` to `now()` when an insert gives no value.
- Provenance: **declared**
- DSL:

  ```text
  on Session.insert
  when !has(Session.created_at)
  set Session.created_at = now()
  ```

- Effect: database default now()
- Governs: column `events.session.created_at`
- Enforced at:
  - `events.session` default of created_at — `now()` (declared)
