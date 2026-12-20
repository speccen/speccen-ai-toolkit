---
type: "Operation"
kind: "ontology-behaviour"
codebase: "harbour_events"
operation: "BookingManager.Cancel"
description: "How BookingManager.Cancel behaves: 0 integration rules, 8 rules and constraints in play"
---

# BookingManager.Cancel

[Summary](../summary.md) · [Component](../../../components/harbour_events/components/BookingManager.md)

`BookingManager.Cancel` reaches 1 component method. It sets `Booking.StatusCode` to `cancelled`. It reaches the table `booking.booking`. 4 domain rules and 4 data-store constraints are in play. No integration rule controls it.

## Steps

- calls [`BookingAccess.Cancel`](../../../components/harbour_events/components/BookingAccess.md) at `Managers/BookingManager.cs:55`
  - sets `Booking.StatusCode` to `cancelled` — [`transition:Booking.StatusCode->cancelled@BookingAccess.Cancel`](../../../domain/harbour_events/entities/Booking.md#r=transition%3ABooking.StatusCode-%3Ecancelled%40BookingAccess.Cancel) (declared)

## Rules triggering the behaviour

No integration rule controls this operation.

## Conditions and constraints

| Source | Condition or constraint | Where | Provenance |
|---|---|---|---|
| [`booking.booking`](../../../data-stores/harbour_events/tables/booking.booking.md) unique `booking_reference_key` | `reference` | database | inferred — the chain reaches its table |
| [`booking.booking`](../../../data-stores/harbour_events/tables/booking.booking.md) foreign key `booking_event_id_fkey` | `(event_id) → events.event (id)` | database | inferred — the chain reaches its table |
| [`booking.booking`](../../../data-stores/harbour_events/tables/booking.booking.md) foreign key `booking_person_id_fkey` | `(person_id) → core.person (id)` | database | inferred — the chain reaches its table |
| [`booking.booking`](../../../data-stores/harbour_events/tables/booking.booking.md) foreign key `booking_status_code_fkey` | `(status_code) → booking.booking_status (code)` | database | inferred — the chain reaches its table |

## Invariants in play

| Domain rule | Kind | Link provenance | Why it is in play |
|---|---|---|---|
| [`lifecycle:Booking.StatusCode`](../../../domain/harbour_events/entities/Booking.md#r=lifecycle%3ABooking.StatusCode) | lifecycle | inferred | the chain reaches its table |
| [`side-effect:Booking.BookedAt@default`](../../../domain/harbour_events/entities/Booking.md#r=side-effect%3ABooking.BookedAt%40default) | side-effect | inferred | the chain reaches its table |
| [`side-effect:Booking.created_at@default`](../../../domain/harbour_events/entities/Booking.md#r=side-effect%3ABooking.created_at%40default) | side-effect | inferred | the chain reaches its table |
| [`transition:Booking.StatusCode->cancelled@BookingAccess.Cancel`](../../../domain/harbour_events/entities/Booking.md#r=transition%3ABooking.StatusCode-%3Ecancelled%40BookingAccess.Cancel) | transition | declared | the rule names the operation |

The domain rules are on the entity pages in [`domain/harbour_events/entities/`](../../../domain/harbour_events/entities/).
