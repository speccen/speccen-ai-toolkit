---
id: "data-stores/harbour_events"
kind: "data-store"
type: "Summary"
database: "harbour_events"
engine: "postgresql"
engine_version: "PostgreSQL 17.2"
format: "speccen.ontology.data-store/1"
description: "Catalog facts of the harbour_events database: 24 tables, 2 views, 34 foreign keys"
---

# Data store: harbour_events

[Ontology index](../../index.md)

Engine: PostgreSQL 17.2. Source: the database catalog only (no table data). Row counts are engine estimates. Declared facts only: no inferred meaning or relationships.

- Per table: [`tables/`](tables/) — one page each, linked below
- Full structure: [`schema.json`](schema.json)
- Browsable diagram: [`view.html`](view.html)
- Apache Ossie semantic model: [`ossie.json`](ossie.json)

| Schemas | Tables | Views | Columns | Primary keys | Foreign keys | Unique | Checks | Indexes |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 24 | 2 | 186 | 24 | 34 | 9 | 7 | 4 |

## Tables

| Table | Columns | Primary key | References | Rows (est.) |
|---|---:|---|---|---:|
| [`billing.invoice`](tables/billing.invoice.md) | 10 | id | booking.booking, core.organisation | 301877 |
| [`billing.invoice_line`](tables/billing.invoice_line.md) | 9 | invoice_id, line_no | billing.invoice | 640220 |
| [`billing.payment`](tables/billing.payment.md) | 10 | id | billing.invoice, billing.payment_method | 297003 |
| [`billing.payment_method`](tables/billing.payment_method.md) | 2 | code | — | 5 |
| [`billing.refund`](tables/billing.refund.md) | 8 | id | billing.payment | 4110 |
| [`booking.booking`](tables/booking.booking.md) | 10 | id | booking.booking_status, core.person, events.event | 402331 |
| [`booking.booking_line`](tables/booking.booking_line.md) | 9 | id | booking.booking, events.ticket_type | 455002 |
| [`booking.booking_status`](tables/booking.booking_status.md) | 2 | code | — | 4 |
| [`booking.check_in`](tables/booking.check_in.md) | 9 | id | booking.booking, core.person, events.session | 290447 |
| [`booking.seat_assignment`](tables/booking.seat_assignment.md) | 7 | booking_line_id, seat_id | booking.booking_line, events.seat, events.session | 380119 |
| [`booking.waitlist_entry`](tables/booking.waitlist_entry.md) | 8 | id | core.person, events.event | 12004 |
| [`core.address`](tables/core.address.md) | 10 | id | core.country, core.location | 402 |
| [`core.country`](tables/core.country.md) | 2 | code | — | 249 |
| [`core.location`](tables/core.location.md) | 10 | id | core.location, core.organisation | 1310 |
| [`core.membership`](tables/core.membership.md) | 7 | organisation_id, person_id | core.organisation, core.person, core.role | 611 |
| [`core.organisation`](tables/core.organisation.md) | 7 | id | — | 42 |
| [`core.person`](tables/core.person.md) | 9 | id | — | 58210 |
| [`core.role`](tables/core.role.md) | 2 | code | — | 6 |
| [`events.event`](tables/events.event.md) | 10 | id | core.organisation, events.event_status | 9877 |
| [`events.event_status`](tables/events.event_status.md) | 3 | code | — | 5 |
| [`events.seat`](tables/events.seat.md) | 9 | id | core.location | 120400 |
| [`events.session`](tables/events.session.md) | 10 | id | core.location, events.event | 31420 |
| [`events.speaker`](tables/events.speaker.md) | 7 | session_id, person_id | core.person, events.session | 18890 |
| [`events.ticket_type`](tables/events.ticket_type.md) | 9 | id | events.event | 24110 |

## Views

| View | Columns |
|---|---:|
| [`booking.daily_bookings`](tables/booking.daily_bookings.md) | 3 |
| [`events.upcoming_sessions`](tables/events.upcoming_sessions.md) | 4 |

## Foreign keys

| From | Columns | To | Columns | On delete | On update |
|---|---|---|---|---|---|
| `billing.invoice` | booking_id | `booking.booking` | id | NO ACTION | NO ACTION |
| `billing.invoice` | organisation_id | `core.organisation` | id | NO ACTION | NO ACTION |
| `billing.invoice_line` | invoice_id | `billing.invoice` | id | CASCADE | NO ACTION |
| `billing.payment` | invoice_id | `billing.invoice` | id | RESTRICT | NO ACTION |
| `billing.payment` | method_code | `billing.payment_method` | code | NO ACTION | NO ACTION |
| `billing.refund` | payment_id | `billing.payment` | id | RESTRICT | NO ACTION |
| `booking.booking` | event_id | `events.event` | id | NO ACTION | NO ACTION |
| `booking.booking` | person_id | `core.person` | id | NO ACTION | NO ACTION |
| `booking.booking` | status_code | `booking.booking_status` | code | NO ACTION | NO ACTION |
| `booking.booking_line` | booking_id | `booking.booking` | id | CASCADE | NO ACTION |
| `booking.booking_line` | ticket_type_id | `events.ticket_type` | id | RESTRICT | NO ACTION |
| `booking.check_in` | booking_id | `booking.booking` | id | CASCADE | NO ACTION |
| `booking.check_in` | scanned_by | `core.person` | id | SET NULL | NO ACTION |
| `booking.check_in` | session_id | `events.session` | id | NO ACTION | NO ACTION |
| `booking.seat_assignment` | booking_line_id | `booking.booking_line` | id | CASCADE | NO ACTION |
| `booking.seat_assignment` | seat_id | `events.seat` | id | NO ACTION | NO ACTION |
| `booking.seat_assignment` | session_id | `events.session` | id | NO ACTION | NO ACTION |
| `booking.waitlist_entry` | event_id | `events.event` | id | CASCADE | NO ACTION |
| `booking.waitlist_entry` | person_id | `core.person` | id | CASCADE | NO ACTION |
| `core.address` | country_code | `core.country` | code | NO ACTION | NO ACTION |
| `core.address` | location_id | `core.location` | id | CASCADE | NO ACTION |
| `core.location` | organisation_id | `core.organisation` | id | CASCADE | NO ACTION |
| `core.location` | parent_id | `core.location` | id | NO ACTION | NO ACTION |
| `core.membership` | organisation_id | `core.organisation` | id | CASCADE | NO ACTION |
| `core.membership` | person_id | `core.person` | id | CASCADE | NO ACTION |
| `core.membership` | role_code | `core.role` | code | NO ACTION | NO ACTION |
| `events.event` | organisation_id | `core.organisation` | id | CASCADE | NO ACTION |
| `events.event` | status_code | `events.event_status` | code | NO ACTION | NO ACTION |
| `events.seat` | location_id | `core.location` | id | CASCADE | NO ACTION |
| `events.session` | event_id | `events.event` | id | CASCADE | NO ACTION |
| `events.session` | location_id | `core.location` | id | NO ACTION | NO ACTION |
| `events.speaker` | person_id | `core.person` | id | NO ACTION | NO ACTION |
| `events.speaker` | session_id | `events.session` | id | CASCADE | NO ACTION |
| `events.ticket_type` | event_id | `events.event` | id | CASCADE | NO ACTION |
