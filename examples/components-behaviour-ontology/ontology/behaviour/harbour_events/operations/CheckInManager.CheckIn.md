---
type: "Operation"
kind: "ontology-behaviour"
codebase: "harbour_events"
operation: "CheckInManager.CheckIn"
description: "How CheckInManager.CheckIn behaves: 1 integration rules, 13 rules and constraints in play"
---

# CheckInManager.CheckIn

[Summary](../summary.md) · [Component](../../../components/harbour_events/components/CheckInManager.md)

`CheckInManager.CheckIn` reaches 3 component methods. `CheckInManager.CheckIn` passes `holder` to `PersonAccess.Find` as `personId`. The value comes from `BookingAccess.Holder`. It reaches the tables `booking.booking`, `booking.check_in` and `core.person`. 5 domain rules and 8 data-store constraints are in play.

## Steps

- calls [`BookingAccess.Holder`](../../../components/harbour_events/components/BookingAccess.md) at `Managers/CheckInManager.cs:23`
- calls [`PersonAccess.Find`](../../../components/harbour_events/components/PersonAccess.md) at `Managers/CheckInManager.cs:24` · `derive:CheckInManager.CheckIn->PersonAccess.Find.personId`
- calls [`BookingAccess.RecordCheckIn`](../../../components/harbour_events/components/BookingAccess.md) at `Managers/CheckInManager.cs:25`

## Rules triggering the behaviour

| Rule | Kind | Explanation | Where | Provenance | Depends on | Statement |
|---|---|---|---|---|---|---|
| `derive:CheckInManager.CheckIn->PersonAccess.Find.personId` | derive | `CheckInManager.CheckIn` passes `holder` to `PersonAccess.Find` as `personId`. The value comes from `BookingAccess.Holder`. | `Managers/CheckInManager.cs:24` (declared) | declared | — | — |

## Rules in the DSL

```text
// derive:CheckInManager.CheckIn->PersonAccess.Find.personId
on CheckInManager.CheckIn
call holder = BookingAccess.Holder
call PersonAccess.Find(personId: holder)
```

## Conditions and constraints

| Source | Condition or constraint | Where | Provenance |
|---|---|---|---|
| [`booking.booking`](../../../data-stores/harbour_events/tables/booking.booking.md) unique `booking_reference_key` | `reference` | database | inferred — the chain reaches its table |
| [`booking.booking`](../../../data-stores/harbour_events/tables/booking.booking.md) foreign key `booking_event_id_fkey` | `(event_id) → events.event (id)` | database | inferred — the chain reaches its table |
| [`booking.booking`](../../../data-stores/harbour_events/tables/booking.booking.md) foreign key `booking_person_id_fkey` | `(person_id) → core.person (id)` | database | inferred — the chain reaches its table |
| [`booking.booking`](../../../data-stores/harbour_events/tables/booking.booking.md) foreign key `booking_status_code_fkey` | `(status_code) → booking.booking_status (code)` | database | inferred — the chain reaches its table |
| [`booking.check_in`](../../../data-stores/harbour_events/tables/booking.check_in.md) foreign key `check_in_booking_id_fkey` | `(booking_id) → booking.booking (id)` | database | inferred — the chain reaches its table |
| [`booking.check_in`](../../../data-stores/harbour_events/tables/booking.check_in.md) foreign key `check_in_scanned_by_fkey` | `(scanned_by) → core.person (id)` | database | inferred — the chain reaches its table |
| [`booking.check_in`](../../../data-stores/harbour_events/tables/booking.check_in.md) foreign key `check_in_session_id_fkey` | `(session_id) → events.session (id)` | database | inferred — the chain reaches its table |
| [`core.person`](../../../data-stores/harbour_events/tables/core.person.md) unique `person_email_key` | `email` | database | inferred — the chain reaches its table |

## Invariants in play

| Domain rule | Kind | Link provenance | Why it is in play |
|---|---|---|---|
| [`lifecycle:Booking.StatusCode`](../../../domain/harbour_events/entities/Booking.md#r=lifecycle%3ABooking.StatusCode) | lifecycle | inferred | the chain reaches its table |
| [`side-effect:Booking.BookedAt@default`](../../../domain/harbour_events/entities/Booking.md#r=side-effect%3ABooking.BookedAt%40default) | side-effect | inferred | the chain reaches its table |
| [`side-effect:Booking.created_at@default`](../../../domain/harbour_events/entities/Booking.md#r=side-effect%3ABooking.created_at%40default) | side-effect | inferred | the chain reaches its table |
| [`side-effect:CheckIn.created_at@default`](../../../domain/harbour_events/entities/CheckIn.md#r=side-effect%3ACheckIn.created_at%40default) | side-effect | inferred | the chain reaches its table |
| [`side-effect:Person.created_at@default`](../../../domain/harbour_events/entities/Person.md#r=side-effect%3APerson.created_at%40default) | side-effect | inferred | the chain reaches its table |

The domain rules are on the entity pages in [`domain/harbour_events/entities/`](../../../domain/harbour_events/entities/).
