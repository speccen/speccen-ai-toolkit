---
type: "Entity"
kind: "entity-domain"
id: "Person"
codebase: "harbour_events"
description: "State rules of Person: 0 state properties, 1 rules"
---

# `Person` — state rules

Model: [`Person`](../../../components/harbour_events/models/Person.md) in the components layer.

## Implicit side effects

<a id="r=side-effect:Person.created_at@default"></a>
### `side-effect:Person.created_at@default`

- Explanation: The database sets `created_at` to `now()` when an insert gives no value.
- Provenance: **declared**
- DSL:

  ```text
  on Person.insert
  when !has(Person.created_at)
  set Person.created_at = now()
  ```

- Effect: database default now()
- Governs: column `core.person.created_at`
- Enforced at:
  - `core.person` default of created_at — `now()` (declared)
