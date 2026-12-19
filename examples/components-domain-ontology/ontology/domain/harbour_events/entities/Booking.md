---
type: "Entity"
kind: "entity-domain"
id: "Booking"
codebase: "harbour_events"
description: "State rules of Booking: 1 state properties, 4 rules"
---

# `Booking` — state rules

Model: [`Booking`](../../../components/harbour_events/models/Booking.md) in the components layer.

## State properties

| Property | Type | How it is known |
|---|---|---|
| `StatusCode` | `string` | declared — a string named like a state (Status, State, Stage, StatusCode) |

## Lifecycles

### `lifecycle:Booking.StatusCode`

- Provenance: **declared**
- States: `cancelled` (written at Access/BookingAccess.cs:38)
- The full set of states is held as data in `booking.booking_status`; the ontology does not read it.
- Transitions: `transition:Booking.StatusCode->cancelled@BookingAccess.Cancel`
- Governs: column `booking.booking.status_code`, entity `Booking`, property `Booking.StatusCode`
- Enforced at:
  - `Data/Entities.cs:12` — `Booking.StatusCode` (declared)

## Transitions

### `transition:Booking.StatusCode->cancelled@BookingAccess.Cancel`

- Provenance: **declared**
- To: `cancelled`
- Operations: [`BookingManager.Cancel`](../../../components/harbour_events/components/BookingManager.md)
- Governs: column `booking.booking.status_code`, method `BookingAccess.Cancel`, property `Booking.StatusCode`
- Enforced at:
  - `Access/BookingAccess.cs:38` — `booking!.StatusCode = "cancelled"` (declared)

## Implicit side effects

### `side-effect:Booking.BookedAt@default`

- Provenance: **declared**
- Effect: database default now()
- Governs: column `booking.booking.booked_at`
- Enforced at:
  - `booking.booking` default of booked_at — `now()` (declared)

### `side-effect:Booking.created_at@default`

- Provenance: **declared**
- Effect: database default now()
- Governs: column `booking.booking.created_at`
- Enforced at:
  - `booking.booking` default of created_at — `now()` (declared)
