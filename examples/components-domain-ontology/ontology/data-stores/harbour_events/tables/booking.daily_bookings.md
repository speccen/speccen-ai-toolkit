---
id: "data-stores/harbour_events/booking.daily_bookings"
kind: "view"
type: "View"
database: "harbour_events"
schema: "booking"
name: "daily_bookings"
row_estimate: 88200
description: "View booking.daily_bookings: 3 columns"
---

# booking.daily_bookings

[Data store](../summary.md) · [Ontology index](../../../index.md)

view (materialized) · 3 columns

## Columns

| # | Column | Type | Null | Key | Default / expression | Description |
|---:|---|---|---|---|---|---|
| 1 | `day` | `date` | yes |  |  |  |
| 2 | `event_id` | `bigint` | yes |  |  |  |
| 3 | `bookings` | `bigint` | yes |  |  |  |
