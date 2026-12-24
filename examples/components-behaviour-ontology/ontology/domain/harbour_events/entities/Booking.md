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

<a id="r=lifecycle:Booking.StatusCode"></a>
### `lifecycle:Booking.StatusCode`

- Explanation: `Booking.StatusCode` has 1 known state: `cancelled`. The database holds the full list of states in `booking.booking_status`. The ontology does not read it. 1 recorded write changes it.
- Provenance: **declared**
- DSL:

  ```text
  states Booking.StatusCode: "cancelled" held in booking.booking_status
  ```

- Statement (inferred): A booking has a status. The code writes only cancelled. The other statuses are rows of the booking_status table.
- States: `cancelled` (written at Access/BookingAccess.cs:38)
- The full set of states is held as data in `booking.booking_status`; the ontology does not read it.
- Transitions: `transition:Booking.StatusCode->cancelled@BookingAccess.Cancel`
- Governs: column `booking.booking.status_code`, entity `Booking`, property `Booking.StatusCode`
- Enforced at:
  - `Data/Entities.cs:12` — `Booking.StatusCode` (declared)

## Transitions

<a id="r=transition:Booking.StatusCode-&gt;cancelled@BookingAccess.Cancel"></a>
### `transition:Booking.StatusCode->cancelled@BookingAccess.Cancel`

- Explanation: `BookingAccess.Cancel` sets `Booking.StatusCode` to `cancelled`. No guard checks the current state. The operations `BookingManager.Book` and `BookingManager.Cancel` start it.
- Provenance: **declared**
- DSL:

  ```text
  on BookingAccess.Cancel
  set Booking.StatusCode = "cancelled"
  ```

- Statement (inferred): Cancel sets any booking to cancelled. The code does not check the current status.
- To: `cancelled`
- Operations: [`BookingManager.Book`](../../../behaviour/harbour_events/operations/BookingManager.Book.md), [`BookingManager.Cancel`](../../../behaviour/harbour_events/operations/BookingManager.Cancel.md)
- Governs: column `booking.booking.status_code`, method `BookingAccess.Cancel`, property `Booking.StatusCode`
- Enforced at:
  - `Access/BookingAccess.cs:38` — `booking!.StatusCode = "cancelled"` (declared)

## Implicit side effects

<a id="r=side-effect:Booking.BookedAt@default"></a>
### `side-effect:Booking.BookedAt@default`

- Explanation: The database sets `booked_at` to `now()` when an insert gives no value.
- Provenance: **declared**
- DSL:

  ```text
  on Booking.insert
  when !has(Booking.BookedAt)
  set Booking.BookedAt = now()
  ```

- Effect: database default now()
- Governs: column `booking.booking.booked_at`
- Enforced at:
  - `booking.booking` default of booked_at — `now()` (declared)

<a id="r=side-effect:Booking.created_at@default"></a>
### `side-effect:Booking.created_at@default`

- Explanation: The database sets `created_at` to `now()` when an insert gives no value.
- Provenance: **declared**
- DSL:

  ```text
  on Booking.insert
  when !has(Booking.created_at)
  set Booking.created_at = now()
  ```

- Effect: database default now()
- Governs: column `booking.booking.created_at`
- Enforced at:
  - `booking.booking` default of created_at — `now()` (declared)
