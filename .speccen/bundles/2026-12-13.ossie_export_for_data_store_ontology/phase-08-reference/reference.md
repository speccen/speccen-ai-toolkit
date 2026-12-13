---
type: Reference
phase: "08 — Reference"
status: COMPLETE
description: Reduced Markdown view of reference.html — the Apache Ossie export of the data-store ontology
---

# ossie.json: the data store as an Apache Ossie semantic model

> Reduced view. [reference.html](./reference.html) is the full, authoritative reference, with the diagrams.

`arch-ontology-data-store` now also writes each data store as an Apache Ossie `0.3.0.dev0` semantic model. The model is a projection of `schema.json`: one dataset per table and view, one field per column, the declared keys and one relationship per declared foreign key. `schema.json` stays the source of truth.

[Specification](./specification.html) — what we set out to build. This page — what was built.

| Fact | |
|---|---|
| 10 | new tests (T-1 – T-10), all seen red first |
| 26 · 34 | datasets · relationships in the sample |
| 0 | new dependencies |
| 5/5 | binding decisions decided by the Architect |
| pass | official Ossie validator, run once outside the repository |
| 1 | open MEDIUM finding (reserved words) |

## Who writes ossie.json, and who reads it

The data-store skill reads a database catalog and writes `schema.json`. It now also writes `ossie.json` for tools that read Apache Ossie. speccen's own scripts and later ontology layers keep reading `schema.json`.

*Diagram (see the HTML):* **C4 · L1 Context.** Accent: new. Amber: changed. The new file has outside readers only.

## One new module, two changed writers

Both writers of the data-store folder call the new module: `write_outputs` after a catalog read, and `regenerate` when the pages are rebuilt without a database. The viewer and `schema.json` do not change.

*Diagram (see the HTML):* **C4 · L2 Containers.** Accent fill: new. Amber border: changed. Grey: unchanged.

## ossie_export.py, function by function

`build` is a pure function of the document. `render` makes the text. `write_ossie` reads and writes the folder. The callers load the module by path.

*Diagram (see the HTML):* **C4 · L3 Components.** Accent: the steps of `build` that decide the output.

## One write_outputs run

The export text joins the other files before the leak check. So a secret in a table name stops the whole write, `ossie.json` included.

*Diagram (see the HTML):* **C4 · L4 Runtime.** Solid: calls. Dashed: returns. Accent: the steps this feature adds.

## What goes into ossie.json, and what stays behind

Ossie's core has no place for some catalog facts. Those stay in `schema.json`. That is why `schema.json` stays the source of truth and nothing reads `ossie.json` back.

*Diagram (see the HTML):* **Argument diagram.** The arrows show what is carried over. The last three rows have no Ossie place, so replacing `schema.json` would lose them.

## schema.json to Ossie, rule by rule

| schema.json | Ossie | Rule |
|---|---|---|
| a table or view | a dataset `_` | sorted by schema and name; a case-insensitive repeat gets `_2`, `_3` (DD-8) |
| — | `source` | `database.schema.name`, each part quoted when it is not a regular identifier (DD-9) |
| a column | a field, named like the column | `expression.sql` is the column, quoted when irregular or a case duplicate (DD-9, DD-22) |
| the column type | `datatype` | per-engine map; arrays and known non-scalar types → `Opaque`; a user-defined type → no `datatype` (DD-10) |
| a description | `description` | table and column descriptions are copied |
| primary key | `primary_key` | field names |
| unique constraints, unfiltered unique indexes on plain columns | `unique_keys` | de-duplicated against the primary key (DD-13) |
| a foreign key | a relationship `_` | OneToOne when its columns equal a declared key, else ManyToOne (DD-12); to a table not in the document → left out and counted in the model `description` (DD-14) |
| checks, indexes, FK actions, row estimates | — | stay in `schema.json` (DD-16) |
| no table and no view | no file | Ossie needs one dataset; a stale file is removed (DD-18) |

### Data types

| Ossie type | SQL Server | PostgreSQL |
|---|---|---|
| Integer | `tinyint smallint int bigint` | `smallint integer bigint int2 int4 int8` |
| Decimal | `decimal numeric money smallmoney` | `numeric decimal money` |
| Float | `float real` | `real double precision float4 float8` |
| Boolean | `bit` | `boolean bool` |
| String | `char varchar nchar nvarchar text ntext sysname` | `varchar char bpchar text "char" name` |
| Date · Time | `date` · `time` | `date` · `time` |
| DateTime · DateTimeTz | `datetime datetime2 smalldatetime` · `datetimeoffset` | `timestamp` · `timestamptz` |
| Opaque | `uniqueidentifier varbinary xml geography json` … | `uuid json jsonb bytea interval inet` … and every array |

### One dataset and one relationship of the sample

```json
{"name": "booking_booking",
 "source": "harbour_events.booking.booking",
 "primary_key": ["id"],
 "unique_keys": [["reference"]],
 "description": "One person's booking for one event",
 "fields": [{"name": "id", "expression": {"sql": "id"}, "datatype": "Integer"}, …]}

{"name": "booking_booking_booking_event_id_fkey",
 "from": "booking_booking", "to": "events_event",
 "from_columns": ["event_id"], "to_columns": ["id"], "cardinality": "ManyToOne"}
```

## Names stay unique; expressions stay exact

A logical name must be unique. A physical expression must point at exactly one column. The rules handle joined names and case duplicates. The retrospective found one gap: a reserved word stays unquoted.

*Diagram (see the HTML):* **Argument diagram.** Green: the case-duplicate fix (Deviation 2). Red: the open gap — `order` and `user` are regular identifiers, so they are not quoted, but they are not valid bare SQL.

## Service contracts and the component API

**Service contracts:** none. The export is a module of a CLI skill. Its outward contract is the file format. **Component API:** the functions below.

| Function | Contract |
|---|---|
| `build(doc) → dict \| None` | pure; the model of a `schema.json` document; None with no table and no view |
| `render(doc) → str \| None` | the file text: JSON, indent 2, UTF-8, trailing newline |
| `write_ossie(folder)` | reads `schema.json`, writes or removes `ossie.json` |
| `datatype(engine, type_text)` | the Ossie DataType, `Opaque`, or None for a user-defined type |
| `python ossie_export.py ` | exit 0; 2 on usage |

## Five binding decisions, all decided by the Architect

The delegate proposed them in autonomous mode. The Architect accepted each in the review round. They are standing decisions in `.speccen/decisions/`.

| Decision | Standing decision | Alternatives not taken, and why |
|---|---|---|
| `schema.json` stays the source of truth | `schema_json_stays_source` | replace it with an Ossie model — Ossie has no place for checks, indexes, FK actions and row estimates that the probe and viewer need; two equal sources — they drift |
| Ossie core spec `0.3.0.dev0` | `ossie_version_0_3_0_dev0` | `0.1.1` — the only release, with the removed `semantic_model` wrapper |
| `ossie.json`, JSON, next to `schema.json` | `ossie_file_json_next_to_schema` | block YAML from a small writer — a writer to maintain; JSON text in a `.yaml` file — misleading |
| Names `_`, the column name, `_` | `ossie_names` | `.` — clashes with `dataset.field`; lower-cased names; the table name alone where unique — unstable |
| Validate with a vendored schema, no new dependency | `ossie_validation_without_dependency` | add `jsonschema`/`pyyaml` to CI — a new dependency; no schema check — the format would go unchecked |

### Additions, and whether each was needed

| Addition | Verdict | Why |
|---|---|---|
| A peer module `ossie_export.py` | placement choice | could have been a function in `ontology_files.py`; a module keeps the format in one place (DD-17) |
| Render before the leak check | required | a table name can equal a secret; the check must see every file |
| Quote case-duplicate columns | required for correctness | two columns `Id` and `ID` could not be told apart (R-6) |
| No file for an empty data store | required for correctness | an empty `datasets` list is invalid Ossie |
| Stdlib schema checker in the tests | required | the only check in CI without a new dependency; fails loudly on keywords it does not know |

### Delegated decisions

| Decisions | Status | Basis |
|---|---|---|
| DD-6, DD-7, DD-8, DD-15, DD-22 (material) | ADOPTED | taken under `stops: proceed`; the Architect, review round: “accept”; recorded in the five ADRs |
| DD-1 – DD-5, DD-9 – DD-14, DD-16 – DD-21, DD-23 | ADOPTED | the Architect, review round: “accept” |
| DD-9 (quote only when needed) | ADOPTED — reopen? | the retrospective finds the rule misses reserved words and asks to reopen it |

## Three deviations from the plan

| # | Deviation | Resolution |
|---|---|---|
| 1 | The R-3 scenario named the folder, not the database | the test asserts the database name, as the rule says (DD-21) |
| 2 | Case-duplicate columns could not be told apart | their expressions are quoted (DD-22) |
| 3 | The schema checker crashed on nested `$ref` | it resolves full JSON pointers (DD-23) |

## What it leaves out, what proves it, what is still open

**Left out on purpose**

- metrics and inferred relationships (declared facts only)
- check constraints, indexes, FK actions, row estimates
- foreign keys to tables not in the document (counted)
- a data type for user-defined types

**How it is checked**

- a vendored, pinned Ossie schema (`fe77cfa`) and a stdlib checker that fails on unknown keywords
- the official validator, run once outside the repository on the sample, the fixture and a name-collision document
- the committed sample must equal a fresh build

| Test | Proves |
|---|---|
| T-1 | both writers write `ossie.json`; `schema.json` unchanged |
| T-2 | the fixture's export passes the vendored schema (stdlib checker) |
| T-3, T-10 | datasets, fields and the type maps of both engines |
| T-4 | primary keys and the unique keys that are left out |
| T-5 | relationships, cardinality, skipped foreign keys |
| T-6 | name collisions: joined names, case-duplicate columns, relationship names |
| T-7 | byte-identical reruns; a leak writes nothing |
| T-8 | no file for an empty document |
| T-9 | the docs and the index name `ossie.json` |

### Open retrospective findings

| Severity | Finding | Status |
|---|---|---|
| MEDIUM | reserved-word identifiers (`order`, `user`, `group`) are written unquoted — not valid SQL (R-2) | open |
| LOW | no test for the quoting rule | open |
| LOW | a dot in a name ends up in a dataset or field name | open |
| LOW | the leak check can trip on a fixed word of `ossie.json` (nothing leaks) | open |
| LOW | the vendored Apache-2.0 schema has no licence copy | open |
| LOW | T-4 lacks the positive unique-index case; `_snake` duplicates `ontology_files.snake`; DD-9 rated not material | open |

> **Next.** Quote reserved words — or every identifier — in `source` and `expression.sql`, add a test, and add the Apache-2.0 licence copy. The Architect decides whether this reopens DD-9 and ADR `ossie_names`.

## Source map and records

| What | Where |
|---|---|
| The export | `skills/arch/arch-ontology-data-store/scripts/ossie_export.py` |
| The writers | `inspect_datastore.py` (`write_outputs`), `ontology_files.py` (`regenerate`) |
| The skill | `skills/arch/arch-ontology-data-store/SKILL.md` — The ontology on disk |
| Tests and schema | `tests/arch-ontology/test_ossie_export.py`, `tests/arch-ontology/fixtures/ossie/` |
| Sample | `examples/data-store-ontology/ontology/data-stores/harbour_events/ossie.json` |
| Standing decisions | [schema_json_stays_source](../../decisions/2026-12-13.schema_json_stays_source.md), [ossie_version_0_3_0_dev0](../../decisions/2026-12-13.ossie_version_0_3_0_dev0.md), [ossie_file_json_next_to_schema](../../decisions/2026-12-13.ossie_file_json_next_to_schema.md), [ossie_names](../../decisions/2026-12-13.ossie_names.md), [ossie_validation_without_dependency](../../decisions/2026-12-13.ossie_validation_without_dependency.md) |
| Lessons | [validate_third_party_format_with_vendored_schema](../../lessons/2026-12-13.validate_third_party_format_with_vendored_schema.md), [scenario_example_values_come_from_the_fixture](../../lessons/2026-12-13.scenario_example_values_come_from_the_fixture.md) |
| Intent and tests | [specification.html](./specification.html) · [test-register.md](./test-register.md) |
