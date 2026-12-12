# Probe plan format

**Applies when:** writing or changing a `round-NN.plan.json`, before running `probe.py check`.

A plan is one round: the question, the hypotheses, and the queries that settle them. The agent
writes it; `scripts/probe.py` validates it against the data store's ontology (`schema.json`) and
builds the SQL. Every name in a plan must be declared in the ontology. There is no field for SQL.

```json
{
  "question": "I don't see invoices for March; which data is missing?",
  "environment": "production",
  "data_store": ".speccen/architecture/ontology/data-stores/harbour_events",
  "round": 1,
  "hypotheses": [
    {"id": "H1", "text": "March bookings exist but have no invoice",
     "basis": "FK billing.invoice.booking_id → booking.booking (NO ACTION)"}
  ],
  "queries": [
    {"id": "Q1", "hypothesis": "H1", "purpose": "bookings without an invoice, per month and status",
     "from": "booking.booking",
     "joins": [],
     "where": [{"column": "booking.booking.booked_at", "op": ">=", "value": "2026-01-01"}],
     "not_exists": [{"fk": "billing.invoice.invoice_booking_id_fkey"}],
     "group_by": [{"column": "booking.booking.booked_at", "bucket": "month"},
                  {"column": "booking.booking.status_code"}],
     "select": [{"agg": "count"}]}
  ],
  "conclusions": {"H1": "Confirmed: Q1 finds 560 confirmed March bookings without an invoice."}
}
```

## Fields

| Field | Rule |
|---|---|
| `question`, `environment` | The person's words; the environment they named in Step 1. |
| `data_store` | The data store's ontology folder, relative to the repository root. |
| `round` | 1, 2, … — the file is `round-<NN>.plan.json` with the same number, two digits. |
| `hypotheses[]` | `id` `H1`, `H2`, …; `text` — one testable statement; `basis` — the declared fact (a foreign key, a check, a nullability, a lookup, a code filter with its file and line) that makes it plausible. |
| `queries[]` | `id` `Q1`, `Q2`, …; each settles one `hypothesis`; at most 8 per round. |
| `conclusions` | Added after the results: per hypothesis `Confirmed: …`, `Ruled out: …` or `Open: …`, citing query ids and counts. Never row values. |

## A query

| Key | Form | Rule |
|---|---|---|
| `from` | `schema.table` | A table or view in the ontology. |
| `joins[]` | `{"fk": "schema.table.constraint", "type": "inner" \| "left"}` | A declared foreign key, named by its owning table and constraint name; it must lead from a table already in the query to a new one. A table appears once per query. |
| `where[]` | `{"column": "schema.table.column", "op": …, "value": …}` | `op`: `=`, `<>`, `<`, `<=`, `>`, `>=`, `in`, `not in` (1–100 values), `between` (`[low, high]`), `is null`, `is not null`. Values are numbers, booleans or strings up to 200 characters, always sent as parameters. |
| `exists[]`, `not_exists[]` | `{"fk": "schema.table.constraint", "where": [...]}` | A declared foreign key from a table in the query to another table: rows that have (or lack) a related row. `where` filters the related table. |
| `select[]` | `{"agg": "count"}`, `{"agg": "count_distinct", "column": …}`, `{"agg": "min" \| "max", "column": …}` | Default `count`. `min`/`max` only on date, time or numeric columns. |
| `group_by[]` | `{"column": …}` or `{"column": …, "bucket": "day" \| "month" \| "year"}` | Only a boolean column; a date or time column with a bucket; a code column (text of at most 50 characters) of a lookup table; or a single-column foreign key to a lookup table. A lookup table has no foreign keys, at most 200 estimated rows, and is referenced by a foreign key. At most 50 groups are returned, largest first. |

`probe.py check` names the rule a plan breaks. Fix the plan; never work around a refusal by
choosing a column that leaks the same value another way (for example grouping by a lookup that
is really a list of people).

## Choosing hypotheses

Start from what the ontology declares and the code filters, not from guesses:

- **Required parents** — a foreign key or NOT NULL column that a row needs; a missing parent hides
  the child on an inner join.
- **Cascades** — an ON DELETE CASCADE path that removes children with their parent.
- **Checks** — a check constraint that a row must satisfy (for example "a booking or an
  organisation").
- **Status and type lookups** — the codes a screen filters on.
- **Dates** — gaps per day, month or year; a date filter in the code.
- **Code filters** — tenant, soft-delete flag, status, date window, permissions, found in the data
  access behind the named screen or endpoint.
- **Untrusted or disabled foreign keys** (`trusted: false`, `enforced: false`) — orphans are
  possible only there.
