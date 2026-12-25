---
type: "Summary"
kind: "domain"
codebase: "harbour_events"
description: "State rules of harbour_events: lifecycles, transitions, invariants, side effects, visibility, state-dependent behaviour and reactions"
---

# Domain — `harbour_events`

2 entities with state · 2 state properties · 23 rules · 2 need attention. Rule format `speccen.ontology.rules/1` (see `skills/arch/rule-model.md`). Read from `components.json` with SHA-256 `373ed1989dc40cc478fa09c3316448b7e553043b4d4b8b89d343067e499d979e`.

Facts, not verdicts: every rule lists where it is enforced and how that is known (`declared`, `inferred`, `certified`). A statement is the agent's sentence and stays `inferred` until the person certifies the rule. The fenced blocks give the same rules in the rule DSL (see `skills/arch/rule-dsl.md`).

## Lifecycles

| Entity | State property | States | Transitions | Held as data |
|---|---|---|---|---|
| [`Booking`](entities/Booking.md) | `Booking.StatusCode` | `cancelled` | 1 | `booking.booking_status` |
| [`Event`](entities/Event.md) | `Event.StatusCode` | `published` | 1 | `events.event_status` |

```text
// lifecycle:Booking.StatusCode
states Booking.StatusCode: "cancelled" held in booking.booking_status

// lifecycle:Event.StatusCode
states Event.StatusCode: "published" held in events.event_status
```

## Rules by kind

### Transitions

| Rule | Explanation | Statement | Provenance | Where |
|---|---|---|---|---|
| [`transition:Booking.StatusCode->cancelled@BookingAccess.Cancel`](entities/Booking.md) | `BookingAccess.Cancel` sets `Booking.StatusCode` to `cancelled`. No guard checks the current state. The operations `BookingManager.Book` and `BookingManager.Cancel` start it. | Cancel sets any booking to cancelled. The code does not check the current status. | declared | `Access/BookingAccess.cs:38` |
| [`transition:Event.StatusCode->published@EventAccess.SetStatus`](entities/Event.md) | `EventAccess.SetStatus` sets `Event.StatusCode` to `published`. The value comes from `EventManager.Publish`. No guard checks the current state. The operation `EventManager.Publish` starts it. | An organiser publishes an event. Publish sets its status to published. | declared | `Access/EventAccess.cs:33`, `Managers/EventManager.cs:26` |

```text
// transition:Booking.StatusCode->cancelled@BookingAccess.Cancel
on BookingAccess.Cancel
set Booking.StatusCode = "cancelled"

// transition:Event.StatusCode->published@EventAccess.SetStatus
on EventAccess.SetStatus
when status == "published"
set Event.StatusCode = "published"
```

### Cross-field invariants

| Rule | Explanation | Statement | Provenance | Where |
|---|---|---|---|---|
| [`invariant:Event@event_period_check`](entities/Event.md) | The database refuses a row of `events.event` unless `(ends_at > starts_at)` is true. | An event must end after it starts. | declared | `events.event` event_period_check |
| [`invariant:Invoice@invoice_party_check`](entities/Invoice.md) | The database refuses a row of `billing.invoice` unless `((organisation_id IS NOT NULL) OR (booking_id IS NOT NULL))` is true. | Each invoice names an organisation, a booking, or both. | declared | `billing.invoice` invoice_party_check |

```text
// invariant:Event@event_period_check
every Event:
  require ends_at > starts_at else stop

// invariant:Invoice@invoice_party_check
every Invoice:
  require organisation_id != null || booking_id != null else stop
```

### Implicit side effects

| Rule | Explanation | Statement | Provenance | Where |
|---|---|---|---|---|
| [`side-effect:Booking.BookedAt@default`](entities/Booking.md) | The database sets `booked_at` to `now()` when an insert gives no value. | no statement | declared | `booking.booking` default of booked_at |
| [`side-effect:Booking.created_at@default`](entities/Booking.md) | The database sets `created_at` to `now()` when an insert gives no value. | no statement | declared | `booking.booking` default of created_at |
| [`side-effect:BookingLine.created_at@default`](entities/BookingLine.md) | The database sets `created_at` to `now()` when an insert gives no value. | no statement | declared | `booking.booking_line` default of created_at |
| [`side-effect:CheckIn.created_at@default`](entities/CheckIn.md) | The database sets `created_at` to `now()` when an insert gives no value. | no statement | declared | `booking.check_in` default of created_at |
| [`side-effect:Event.created_at@default`](entities/Event.md) | The database sets `created_at` to `now()` when an insert gives no value. | no statement | declared | `events.event` default of created_at |
| [`side-effect:Invoice.created_at@default`](entities/Invoice.md) | The database sets `created_at` to `now()` when an insert gives no value. | no statement | declared | `billing.invoice` default of created_at |
| [`side-effect:InvoiceLine.created_at@default`](entities/InvoiceLine.md) | The database sets `created_at` to `now()` when an insert gives no value. | no statement | declared | `billing.invoice_line` default of created_at |
| [`side-effect:Payment.created_at@default`](entities/Payment.md) | The database sets `created_at` to `now()` when an insert gives no value. | no statement | declared | `billing.payment` default of created_at |
| [`side-effect:Person.created_at@default`](entities/Person.md) | The database sets `created_at` to `now()` when an insert gives no value. | no statement | declared | `core.person` default of created_at |
| [`side-effect:Refund.created_at@default`](entities/Refund.md) | The database sets `created_at` to `now()` when an insert gives no value. | no statement | declared | `billing.refund` default of created_at |
| [`side-effect:Seat.Accessible@default`](entities/Seat.md) | The database sets `accessible` to `false` when an insert gives no value. | no statement | declared | `events.seat` default of accessible |
| [`side-effect:Seat.created_at@default`](entities/Seat.md) | The database sets `created_at` to `now()` when an insert gives no value. | no statement | declared | `events.seat` default of created_at |
| [`side-effect:SeatAssignment.created_at@default`](entities/SeatAssignment.md) | The database sets `created_at` to `now()` when an insert gives no value. | no statement | declared | `booking.seat_assignment` default of created_at |
| [`side-effect:Session.created_at@default`](entities/Session.md) | The database sets `created_at` to `now()` when an insert gives no value. | no statement | declared | `events.session` default of created_at |
| [`side-effect:TicketType.created_at@default`](entities/TicketType.md) | The database sets `created_at` to `now()` when an insert gives no value. | no statement | declared | `events.ticket_type` default of created_at |
| [`side-effect:WaitlistEntry.created_at@default`](entities/WaitlistEntry.md) | The database sets `created_at` to `now()` when an insert gives no value. | no statement | declared | `booking.waitlist_entry` default of created_at |

```text
// side-effect:Booking.BookedAt@default
on Booking.insert
when !has(Booking.BookedAt)
set Booking.BookedAt = now()

// side-effect:Booking.created_at@default
on Booking.insert
when !has(Booking.created_at)
set Booking.created_at = now()

// side-effect:BookingLine.created_at@default
on BookingLine.insert
when !has(BookingLine.created_at)
set BookingLine.created_at = now()

// side-effect:CheckIn.created_at@default
on CheckIn.insert
when !has(CheckIn.created_at)
set CheckIn.created_at = now()

// side-effect:Event.created_at@default
on Event.insert
when !has(Event.created_at)
set Event.created_at = now()

// side-effect:Invoice.created_at@default
on Invoice.insert
when !has(Invoice.created_at)
set Invoice.created_at = now()

// side-effect:InvoiceLine.created_at@default
on InvoiceLine.insert
when !has(InvoiceLine.created_at)
set InvoiceLine.created_at = now()

// side-effect:Payment.created_at@default
on Payment.insert
when !has(Payment.created_at)
set Payment.created_at = now()

// side-effect:Person.created_at@default
on Person.insert
when !has(Person.created_at)
set Person.created_at = now()

// side-effect:Refund.created_at@default
on Refund.insert
when !has(Refund.created_at)
set Refund.created_at = now()

// side-effect:Seat.Accessible@default
on Seat.insert
when !has(Seat.Accessible)
set Seat.Accessible = false

// side-effect:Seat.created_at@default
on Seat.insert
when !has(Seat.created_at)
set Seat.created_at = now()

// side-effect:SeatAssignment.created_at@default
on SeatAssignment.insert
when !has(SeatAssignment.created_at)
set SeatAssignment.created_at = now()

// side-effect:Session.created_at@default
on Session.insert
when !has(Session.created_at)
set Session.created_at = now()

// side-effect:TicketType.created_at@default
on TicketType.insert
when !has(TicketType.created_at)
set TicketType.created_at = now()

// side-effect:WaitlistEntry.created_at@default
on WaitlistEntry.insert
when !has(WaitlistEntry.created_at)
set WaitlistEntry.created_at = now()
```

### Hidden visibility

| Rule | Explanation | Statement | Provenance | Where |
|---|---|---|---|---|
| [`visibility:Event@event_upcoming_idx`](entities/Event.md) | The index `event_upcoming_idx` covers only rows where `((status_code)::text = 'published'::text)` is true. It does not hide rows. | Queries for upcoming events read published events. The index does not hide other events. | inferred | `events.event` event_upcoming_idx |

```text
// visibility:Event@event_upcoming_idx
index event_upcoming_idx covers Event where status_code == "published"
```

### State-dependent behaviour

None found.

### Reactions

None found.

## Needs attention

- `Booking.StatusCode`: the full set of states is held as data in `booking.booking_status`; the ontology does not read it.
- `Event.StatusCode`: the full set of states is held as data in `events.event_status`; the ontology does not read it.
