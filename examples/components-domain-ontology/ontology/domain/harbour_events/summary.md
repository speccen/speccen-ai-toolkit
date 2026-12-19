---
type: "Summary"
kind: "domain"
codebase: "harbour_events"
description: "State rules of harbour_events: lifecycles, transitions, invariants, side effects, visibility, state-dependent behaviour and reactions"
---

# Domain — `harbour_events`

2 entities with state · 2 state properties · 23 rules · 2 need attention. Rule format `speccen.ontology.rules/1` (see `skills/arch/rule-model.md`). Read from `components.json` with SHA-256 `e9515337f1cf02e018170203e60a56314f4b53e24424979c8afa7d4743d0b311`.

Facts, not verdicts: every rule lists where it is enforced and how that is known (`declared`, `inferred`, `certified`). A statement is the agent's sentence and stays `inferred` until the person certifies the rule.

## Lifecycles

| Entity | State property | States | Transitions | Held as data |
|---|---|---|---|---|
| [`Booking`](entities/Booking.md) | `Booking.StatusCode` | `cancelled` | 1 | `booking.booking_status` |
| [`Event`](entities/Event.md) | `Event.StatusCode` | `published` | 1 | `events.event_status` |

## Rules by kind

### Transitions

| Rule | Statement | Provenance | Where |
|---|---|---|---|
| [`transition:Booking.StatusCode->cancelled@BookingAccess.Cancel`](entities/Booking.md) | no statement | declared | `Access/BookingAccess.cs:38` |
| [`transition:Event.StatusCode->published@EventAccess.SetStatus`](entities/Event.md) | no statement | declared | `Access/EventAccess.cs:33`, `Managers/EventManager.cs:26` |

### Cross-field invariants

| Rule | Statement | Provenance | Where |
|---|---|---|---|
| [`invariant:Event@event_period_check`](entities/Event.md) | no statement | declared | `events.event` event_period_check |
| [`invariant:Invoice@invoice_party_check`](entities/Invoice.md) | no statement | declared | `billing.invoice` invoice_party_check |

### Implicit side effects

| Rule | Statement | Provenance | Where |
|---|---|---|---|
| [`side-effect:Booking.BookedAt@default`](entities/Booking.md) | no statement | declared | `booking.booking` default of booked_at |
| [`side-effect:Booking.created_at@default`](entities/Booking.md) | no statement | declared | `booking.booking` default of created_at |
| [`side-effect:BookingLine.created_at@default`](entities/BookingLine.md) | no statement | declared | `booking.booking_line` default of created_at |
| [`side-effect:CheckIn.created_at@default`](entities/CheckIn.md) | no statement | declared | `booking.check_in` default of created_at |
| [`side-effect:Event.created_at@default`](entities/Event.md) | no statement | declared | `events.event` default of created_at |
| [`side-effect:Invoice.created_at@default`](entities/Invoice.md) | no statement | declared | `billing.invoice` default of created_at |
| [`side-effect:InvoiceLine.created_at@default`](entities/InvoiceLine.md) | no statement | declared | `billing.invoice_line` default of created_at |
| [`side-effect:Payment.created_at@default`](entities/Payment.md) | no statement | declared | `billing.payment` default of created_at |
| [`side-effect:Person.created_at@default`](entities/Person.md) | no statement | declared | `core.person` default of created_at |
| [`side-effect:Refund.created_at@default`](entities/Refund.md) | no statement | declared | `billing.refund` default of created_at |
| [`side-effect:Seat.Accessible@default`](entities/Seat.md) | no statement | declared | `events.seat` default of accessible |
| [`side-effect:Seat.created_at@default`](entities/Seat.md) | no statement | declared | `events.seat` default of created_at |
| [`side-effect:SeatAssignment.created_at@default`](entities/SeatAssignment.md) | no statement | declared | `booking.seat_assignment` default of created_at |
| [`side-effect:Session.created_at@default`](entities/Session.md) | no statement | declared | `events.session` default of created_at |
| [`side-effect:TicketType.created_at@default`](entities/TicketType.md) | no statement | declared | `events.ticket_type` default of created_at |
| [`side-effect:WaitlistEntry.created_at@default`](entities/WaitlistEntry.md) | no statement | declared | `booking.waitlist_entry` default of created_at |

### Hidden visibility

| Rule | Statement | Provenance | Where |
|---|---|---|---|
| [`visibility:Event@event_upcoming_idx`](entities/Event.md) | no statement | inferred | `events.event` event_upcoming_idx |

### State-dependent behaviour

None found.

### Reactions

None found.

## Needs attention

- `Booking.StatusCode`: the full set of states is held as data in `booking.booking_status`; the ontology does not read it.
- `Event.StatusCode`: the full set of states is held as data in `events.event_status`; the ontology does not read it.
