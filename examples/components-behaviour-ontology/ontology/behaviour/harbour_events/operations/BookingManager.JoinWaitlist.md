---
type: "Operation"
kind: "ontology-behaviour"
codebase: "harbour_events"
operation: "BookingManager.JoinWaitlist"
description: "How BookingManager.JoinWaitlist behaves: 0 integration rules, 4 rules and constraints in play"
---

# BookingManager.JoinWaitlist

[Summary](../summary.md) · [Component](../../../components/harbour_events/components/BookingManager.md)

`BookingManager.JoinWaitlist` reaches 1 component method. It reaches the table `booking.waitlist_entry`. 1 domain rule and 3 data-store constraints are in play. No integration rule controls it.

## Steps

- calls [`BookingAccess.AddToWaitlist`](../../../components/harbour_events/components/BookingAccess.md) at `Managers/BookingManager.cs:57`

## Rules triggering the behaviour

No integration rule controls this operation.

## Conditions and constraints

| Source | Condition or constraint | Where | Provenance |
|---|---|---|---|
| [`booking.waitlist_entry`](../../../data-stores/harbour_events/tables/booking.waitlist_entry.md) unique `waitlist_entry_event_id_person_id_key` | `event_id, person_id` | database | inferred — the chain reaches its table |
| [`booking.waitlist_entry`](../../../data-stores/harbour_events/tables/booking.waitlist_entry.md) foreign key `waitlist_entry_event_id_fkey` | `(event_id) → events.event (id)` | database | inferred — the chain reaches its table |
| [`booking.waitlist_entry`](../../../data-stores/harbour_events/tables/booking.waitlist_entry.md) foreign key `waitlist_entry_person_id_fkey` | `(person_id) → core.person (id)` | database | inferred — the chain reaches its table |

## Invariants in play

| Domain rule | Kind | Link provenance | Why it is in play |
|---|---|---|---|
| [`side-effect:WaitlistEntry.created_at@default`](../../../domain/harbour_events/entities/WaitlistEntry.md#r=side-effect%3AWaitlistEntry.created_at%40default) | side-effect | inferred | the chain reaches its table |

The domain rules are on the entity pages in [`domain/harbour_events/entities/`](../../../domain/harbour_events/entities/).
