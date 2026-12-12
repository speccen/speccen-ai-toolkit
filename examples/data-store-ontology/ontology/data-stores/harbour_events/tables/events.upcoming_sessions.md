---
id: "data-stores/harbour_events/events.upcoming_sessions"
kind: "view"
type: "View"
database: "harbour_events"
schema: "events"
name: "upcoming_sessions"
description: "View events.upcoming_sessions: 4 columns"
---

# events.upcoming_sessions

[Data store](../summary.md) · [Ontology index](../../../index.md)

view · 4 columns

## Columns

| # | Column | Type | Null | Key | Default / expression | Description |
|---:|---|---|---|---|---|---|
| 1 | `session_id` | `bigint` | yes |  |  |  |
| 2 | `event_title` | `varchar(200)` | yes |  |  |  |
| 3 | `location_name` | `varchar(120)` | yes |  |  |  |
| 4 | `starts_at` | `timestamp with time zone` | yes |  |  |  |
