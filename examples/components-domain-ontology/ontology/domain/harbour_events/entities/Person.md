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

### `side-effect:Person.created_at@default`

- Provenance: **declared**
- Effect: database default now()
- Governs: column `core.person.created_at`
- Enforced at:
  - `core.person` default of created_at — `now()` (declared)
