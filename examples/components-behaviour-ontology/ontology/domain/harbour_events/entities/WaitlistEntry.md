---
type: "Entity"
kind: "entity-domain"
id: "WaitlistEntry"
codebase: "harbour_events"
description: "State rules of WaitlistEntry: 0 state properties, 1 rules"
---

# `WaitlistEntry` — state rules

Model: [`WaitlistEntry`](../../../components/harbour_events/models/WaitlistEntry.md) in the components layer.

## Implicit side effects

<a id="r=side-effect:WaitlistEntry.created_at@default"></a>
### `side-effect:WaitlistEntry.created_at@default`

- Explanation: The database sets `created_at` to `now()` when an insert gives no value.
- Provenance: **declared**
- DSL:

  ```text
  on WaitlistEntry.insert
  when !has(WaitlistEntry.created_at)
  set WaitlistEntry.created_at = now()
  ```

- Effect: database default now()
- Governs: column `booking.waitlist_entry.created_at`
- Enforced at:
  - `booking.waitlist_entry` default of created_at — `now()` (declared)
