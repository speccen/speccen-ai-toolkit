---
type: Specification
phase: "04 — Specification"
status: COMPLETE
description: Reduced Markdown view of specification.html — the Ossie export intent, decisions, plan, requirements and tests
---

# Ossie export for the data store ontology — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md) · [HTML view](./specification.html) · [Reference — what was built](./reference.html)

---

Intent specification. The `arch-ontology-data-store` skill writes one more file for each data store: `ossie.json`, an Apache Ossie semantic model. The skill derives the file from `schema.json`. `schema.json` stays the source of truth.

## What the change builds

- A new module, `ossie_export.py`, turns a `schema.json` document into an Ossie semantic model.
- The model has one dataset for each table and view, one field for each column, the declared keys, and one relationship for each declared foreign key.
- The skill writes `ossie.json` next to `schema.json`. The leak check reads it with every other file before the skill writes anything.
- The model holds declared facts only. It holds no metrics and no business meaning.
- The index and the summary link the file. The skill documents name the file.

## Decisions

| Decision | What | Alternative not taken, and why | Status |
|---|---|---|---|
| DD-2 | schema.json stays the only source; the export is derived and never read back | Replace schema.json with Ossie — Ossie has no place for check constraints, indexes, FK actions or row estimates, which probe.py needs | binding — ADR PENDING |
| DD-6 | Ossie 0.3.0.dev0, pinned to commit fe77cfa | 0.1.1 — the only release, but in a shape current converters no longer read | binding — ADR PENDING; MATERIAL — unconfirmed |
| DD-7 | ossie.json, JSON, next to schema.json | Block YAML — needs a YAML writer; the skill is standard library only | binding — ADR PENDING; MATERIAL — unconfirmed |
| DD-8 | Names: `<schema>_<table>`, column name, `<dataset>_<fk>`; `_2` on case repeats | `<schema>.<table>` — a dot clashes with `dataset.field` | binding — ADR PENDING; MATERIAL — unconfirmed |
| DD-10 | Fixed type map; Opaque for other built-ins; none for user-defined types | Guess the base of a user-defined type — not a declared fact | DELEGATED |
| DD-12 | OneToOne only when the FK columns equal a declared key | Always ManyToOne — loses a declared fact | DELEGATED |
| DD-14 | Skip a foreign key to a table outside the document; count it | A stub dataset — invents a table the document does not describe | DELEGATED |
| DD-15 | Stdlib tests against a vendored pinned schema; one official-validator run outside the repository | jsonschema and pyyaml in CI — a new dependency | binding — ADR PENDING; MATERIAL — unconfirmed |
| DD-16 | Physical facts stay out of the export | A speccen extension block — Ossie core must not depend on it | DELEGATED |
| DD-17 | A peer module, written by write_outputs and regenerate | Only write_outputs — the sample build would miss the file | DELEGATED |

## How it is built

| Phase | Title | What it does |
|---|---|---|
| 1 | Seams and failing tests | Vendor the schema; create ossie_export.py with seams; write T-1 – T-10; see them red. |
| 2 | The exporter | Names, types, datasets, keys, relationships, document, render. |
| 3 | Wiring | write_outputs (inside the leak check; remove a stale file), ontology_files (intro, index, regenerate). |
| 4 | Documents and sample | SKILL.md, system-ontology.md, README files; rerun make_sample.py. |
| 5 | Validation | Full suite; the official Ossie validator once, outside the repository; the test register. |

## Requirements & acceptance scenarios

### Requirement R-1: The export is written with every data store
The skill SHALL write `ossie.json` next to `schema.json` whenever it writes the data store's
files, from `write_outputs` and from `regenerate`, and SHALL NOT change `schema.json`.

#### Scenario: a run writes the file
- WHEN `write_outputs` or `regenerate` runs on a document with at least one table or view
- THEN `data-stores/<db>/ossie.json` exists, `write_outputs` lists it, and `schema.json` is as before

### Requirement R-2: The export is valid Ossie 0.3.0.dev0
The export SHALL validate against the pinned Ossie `0.3.0.dev0` schema, and every name it refers
to SHALL resolve.

#### Scenario: schema and references
- WHEN the fixture is exported
- THEN the document passes the vendored schema, and every relationship and key names existing datasets and fields

### Requirement R-3: One dataset per table and view, with mapped types
The export SHALL hold one dataset per table and view, with one field per column in column order,
a `source` of `<database>.<schema>.<name>`, and a `datatype` from the fixed type map, or none for
a user-defined type.

#### Scenario: fixture mapping
- WHEN the fixture is exported
- THEN `dbo_Venue` has `source` `ontology_fixture.dbo.Venue`, `Price` is `Decimal`, and `Name` (user-defined) has no `datatype`

### Requirement R-4: Declared keys only
The export SHALL give each table its primary key and its unique keys from unique constraints and
unfiltered plain-column unique indexes, without repeats, and SHALL give views no keys.

#### Scenario: keys and a filtered index
- WHEN a table has a unique constraint, a filtered unique index and a unique index equal to its primary key
- THEN only the primary key and the unique constraint appear

### Requirement R-5: Relationships from declared foreign keys only
The export SHALL write one relationship per declared foreign key whose referenced table is in the
document, `OneToOne` when the foreign-key columns equal a declared key of the from-table and
`ManyToOne` otherwise, and SHALL say in the root description how many it left out.

#### Scenario: a dangling foreign key
- WHEN a foreign key references a table not in the document
- THEN no relationship is written for it, and the description says "1 foreign key … not included"

### Requirement R-6: Unique names
The export SHALL give datasets, fields and relationships names that are unique case-insensitively
in their scope, with `_2`, `_3` added in sorted order.

#### Scenario: case repeats
- WHEN two columns differ only in case
- THEN the second field is named `<name>_2` and its expression still names the exact column

### Requirement R-7: Deterministic and leak-checked
The export SHALL be byte-identical for the same `schema.json`, and SHALL be checked for
connection-string values with every other file before anything is written.

#### Scenario: leak
- WHEN an output would contain a connection-string value
- THEN no file is written, `ossie.json` included

### Requirement R-8: No file for an empty data store
The export SHALL NOT be written for a document with no table and no view, and a stale `ossie.json` SHALL be removed.

#### Scenario: empty
- WHEN the document has no table and no view
- THEN no `ossie.json` exists after the run

### Requirement R-9: The documents name the file
The skill's documents and the generated index and summary SHALL name and link `ossie.json`.

#### Scenario: index
- WHEN the ontology is regenerated
- THEN `index.md` and the data store's `summary.md` link `ossie.json`

## Tests

| ID | Target | Type | Class | Traces to | When | Retire when | What must be true |
|---|---|---|---|---|---|---|---|
| T-1 | `write_outputs` and `regenerate` on the fixture | unit | proof-1 | R-1 | first | — | both write `data-stores/ontology_fixture/ossie.json`; `write_outputs` returns it; `schema.json` still equals `json.dumps(doc, indent=2, ensure_ascii=False) + "\n"` |
| T-2 | the fixture's export against the vendored schema | unit | proof-1 | R-2 | first | — | the document passes the stdlib checker against the vendored schema, with `version` `0.3.0.dev0`; every relationship's `from`/`to` names a dataset and every key or relationship column names a field of its dataset |
| T-3 | datasets and fields of the fixture | unit | proof-1 | R-3 | first | — | one dataset per table and view (`dbo_Room`, `dbo_Venue`, `sales_Booking`, `sales_OpenBookings`); `source` `ontology_fixture.dbo.Venue`; fields in column order with `expression.sql` = column name; `Price` → `Decimal`, `StartsAt` → `DateTimeTz`, `Name` (`dbo.ShortName`) has no `datatype` |
| T-4 | keys of the fixture | unit | proof-1 | R-4 | first | — | `dbo_Venue` `primary_key: [VenueId]`, `unique_keys: [[Code]]`; `dbo_Room` `primary_key: [VenueId, RoomNo]`; a filtered unique index adds no key; a unique index equal to the primary key adds none; views have no keys |
| T-5 | relationships | unit | proof-1 | R-5 | first | — | the fixture gives 3 relationships, all `ManyToOne`, with field names; a foreign key whose columns equal the from-table's primary key is `OneToOne`; a foreign key to a table not in the document is left out and the root `description` says "1 foreign key" |
| T-6 | name collisions | unit | proof-1 | R-6 | first | — | tables `s_x.T` and `s.x_T` (both `s_x_T`), columns `Id` and `ID` in one table, and a foreign key `c` on table `s.a_b` next to a foreign key `b_c` on table `s.a` (both `s_a_b_c`) give unique names with `_2`, in sorted order, and the same names on a rerun |
| T-7 | determinism and the leak check | unit | proof-1 | R-7 | first | — | two `write_outputs` runs give a byte-identical `ossie.json`; with a secret equal to a table name, nothing is written (no `ossie.json`) |
| T-8 | empty document | unit | proof-1 | R-8 | first | — | `build` returns `None` for a document with no tables and no views; `write_outputs` and `regenerate` then leave no `ossie.json`, also when one was there before |
| T-9 | documents and index | unit | proof-1 | R-9 | first | — | `SKILL.md`, `system-ontology.md`, `README.md` name `ossie.json`; the generated `index.md` and `summary.md` link `ossie.json` |
| T-10 | the type maps | unit | logic | R-3 | first | — | SQL Server: `int`, `bigint` → `Integer`; `decimal(10,2)`, `money` → `Decimal`; `float(24)` → `Float`; `bit` → `Boolean`; `nvarchar(max)` → `String`; `datetime2(7)` → `DateTime`; `datetimeoffset(0)` → `DateTimeTz`; `timestamp` → `Opaque`; `uniqueidentifier` → `Opaque`; `dbo.ShortName` → none. PostgreSQL: `integer` → `Integer`; `numeric(12,2)` → `Decimal`; `double precision` → `Float`; `boolean` → `Boolean`; `character varying(20)`, `text` → `String`; `timestamp with time zone` → `DateTimeTz`; `timestamp without time zone` → `DateTime`; `time without time zone` → `Time`; `uuid`, `jsonb`, `integer[]` → `Opaque`; `my_enum` and `public.my_enum` → none |
| T-11 | the committed sample | unit | none | — | — | — | none, because the existing `test_committed_sample_is_current` already fails when the sample builder writes a file the committed sample lacks |

## Not covered

- The stdlib checker covers only the schema keywords the vendored schema uses on the paths the
- No test imports the export into a real Ossie consumer (Auto Ontology, a converter).
- The type maps cover the types listed in T-10 and DD-10; other built-in names fall back to
- No live database run: the export is tested from `schema.json` documents only, as every other
