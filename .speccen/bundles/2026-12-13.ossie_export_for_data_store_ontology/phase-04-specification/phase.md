---
type: Phase
phase: "04 — Specification"
status: COMPLETE
description: Five-phase plan — seams and failing tests, the exporter, the wiring, the documents and sample, validation — with ten Proof and Logic tests at level light
---

<a id="phase-top"></a>
# ossie export for data store ontology — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied |
|---|---|---|
| none | — | `.speccen/extensions/` does not exist |

<a id="interview"></a>
## Interview

**Round 1**

| # | question | depends on | proposed | answer |
|---|---|---|---|---|
| 04/1 | Is no `ossie.json` written for a document with no table or view, and a stale one removed? | — | yes | delegate: yes — basis: Ossie schema `datasets` `minItems: 1`; Phase 03 Deepened understanding (O-11) — [DD-18](../delegated-decisions.md#dd-18) |
| 04/2 | Does the plan keep the bundle's test level `light` (no mutant checks)? | — | yes | delegate: yes — basis: log.md "light" (bundle config) — [DD-19](../delegated-decisions.md#dd-19) |
| 04/3 | Is the vendored schema stored as `tests/arch-ontology/fixtures/ossie/ossie-schema.json` with a `README.md` naming its commit and licence? | — | yes | delegate: yes — basis: DD-15; Apache-2.0 attribution — [DD-20](../delegated-decisions.md#dd-20) |

<a id="adrs-raised"></a>
## ADRs raised in this phase

| ADR | Status | Reach | Decision |
|---|---|---|---|
| — | — | — | none |

DD-18 – DD-20 are local: each follows a Phase 03 decision or the bundle config.

<a id="implementation-plan"></a>
## Implementation Plan

### Proposed Changes Summary

**Create**
- `skills/arch/arch-ontology-data-store/scripts/ossie_export.py` — `build(doc)` (the Ossie
  document as a dict, or `None` when there is no dataset), `render(doc)` (its text, or `None`),
  `write_ossie(folder)` (rereads `schema.json`, writes or removes `ossie.json`), a CLI
  `python ossie_export.py <data-store-folder>`; constants `OSSIE_VERSION = "0.3.0.dev0"`,
  `OSSIE_FILE = "ossie.json"`, the per-engine type maps.
- `tests/arch-ontology/fixtures/ossie/ossie-schema.json` — Apache Ossie `core-spec/ossie-schema.json` at `fe77cfa`, unchanged.
- `tests/arch-ontology/fixtures/ossie/README.md` — source URL, commit, licence (Apache-2.0).
- `tests/arch-ontology/test_ossie_export.py` — T-1 – T-10 and a small JSON-schema checker
  (standard library only) for the subset the vendored schema uses.
- `examples/data-store-ontology/ontology/data-stores/harbour_events/ossie.json` — regenerated sample output.

**Modify**
- `scripts/inspect_datastore.py` — docstring lists `ossie.json`; `write_outputs` adds it to
  `files` (under the leak check), removes a stale one when `build` returns `None`, and returns it.
- `scripts/ontology_files.py` — docstring layout; `_store_intro` link; `INDEX_INTRO` line for
  Ossie; `build_index` Files column link; `regenerate` writes `ossie.json` (through
  `ossie_export`, loaded by path).
- `skills/arch/arch-ontology-data-store/SKILL.md` — `description`, "The ontology on disk",
  "What the script records", the regenerate note.
- `skills/sdd/sdd-governing-workflow/references/system-ontology.md` — the tree.
- `README.md` (skill row), `examples/README.md` (sample files).
- `examples/data-store-ontology/ontology/index.md`, `.../harbour_events/summary.md` — regenerated.

**Delete** — none. **Data stores whose structure changes** — none.

**New patterns** — a vendored third-party schema in the tests (DD-15); everything else follows
the `render_view.py` projection pattern.

<a id="target-flow"></a>
### Target-State Execution Flow

```
        ┌───────────────────────────────────────┐
        │ write_outputs(root, doc, secrets)     │
        └──────────────────┬────────────────────┘
                           ▼
        ┌───────────────────────────────────────┐
        │ markdown = store_files(doc, store_id) │
        │ ossie = ossie_export.render(doc)      │   ◄── new
        │ files = {schema.json, view.html}      │
        │         + markdown                    │
        └──────────────────┬────────────────────┘
                           ▼
                 ┌──────────────────┐
                 │ ossie is None?   │                ◄── new
                 └───┬──────────┬───┘
                  no │          │ yes (no dataset)
                     ▼          ▼
   ┌───────────────────────┐  ┌───────────────────────┐
   │ files[ossie.json]     │  │ mark ossie.json for    │
   │   = ossie             │  │ removal                │
   └──────────┬────────────┘  └──────────┬─────────────┘
              └─────────────┬────────────┘
                            ▼
              ┌─────────────────────────────┐
              │ any file holds a secret     │
              │ value (find_secrets)?       │
              └──────┬───────────────┬──────┘
                  yes│               │no
                     ▼               ▼
   ┌────────────────────────┐  ┌──────────────────────────────┐
   │ raise Fail(code 4):    │  │ remove_stale; remove stale    │
   │ nothing written        │  │ ossie.json if marked; write   │
   └────────────────────────┘  │ every file; write index.md    │
                               └──────────────┬───────────────┘
                                              ▼
                               ┌──────────────────────────────┐
                               │ return folder, [schema.json, │
                               │ summaries, view.html,        │
                               │ ossie.json?, tables/, index] │
                               └──────────────────────────────┘
```

Change against the [current-state flow](../phase-02-code-analysis/phase.md#code-analysis): the
Ossie text joins `files` before the leak check, and an empty document removes a stale
`ossie.json`. `regenerate` gains the same write-or-remove step through `write_ossie`.

`ossie_export.build(doc)`:

```
 doc ─► objects = tables + views (sorted by schema, name)
          │
          ├─ none? ──► return None
          ▼
 dataset names: <schema>_<table>, _2/_3 on case-insensitive repeat (sorted order)
          ▼
 per object: source <db>.<schema>.<table> (parts quoted when not regular)
             fields: per column (position order) — name (_2 on repeat), expression.sql
                     (quoted when not regular), datatype (type map; none for user-defined),
                     description
             tables only: primary_key, unique_keys (constraints + unfiltered plain unique
                     indexes, without duplicates)
          ▼
 relationships: per declared FK of each table (sorted)
          ├─ referenced table not documented? ──► skip, count it
          ▼
             name <dataset>_<fk name> (_2 on repeat), from/to datasets,
             from_columns/to_columns (field names), cardinality OneToOne when the FK
             columns equal a declared key of the from-table, else ManyToOne
          ▼
 return {version, name, description (+ skipped count), datasets, relationships?}
```

### Strategy Evaluation

One approach — a peer projection module (DD-17). No alternative was viable within the
constraints (standard library only, DD-15); none was prototyped.

### Implementation Phases

#### Phase 1: Seams and failing tests ✅

**Why:** the Proof tests must exist and fail before the exporter exists, so they test the
decisions and not the code. — source: governing skill → Tests; DD-19

##### 1.1 Vendor the schema
- [x] Copy `core-spec/ossie-schema.json` from Apache Ossie `fe77cfa` to `tests/arch-ontology/fixtures/ossie/ossie-schema.json`, byte for byte.
- [x] Write `tests/arch-ontology/fixtures/ossie/README.md`: source URL, commit `fe77cfa`, licence Apache-2.0, "do not edit; replace when the export's Ossie version changes".

##### 1.2 Seams
- [x] [seam] Create `scripts/ossie_export.py` with `OSSIE_VERSION`, `OSSIE_FILE`, `build(doc)`, `render(doc)`, `write_ossie(folder)` raising `NotImplementedError`, and the CLI `main`.

##### 1.3 Failing tests
- [x] Write `tests/arch-ontology/test_ossie_export.py` with T-1 – T-10 (Test Plan), each with its marker `2026-12-13.ossie_export_for_data_store_ontology/T-<n>` in a comment.
- [x] Write the schema checker helper in the test module: `type`, `required`, `properties`, `additionalProperties: false`, `enum`, `const`, `minItems`, `uniqueItems`, `minLength`, `items`, `$ref` to `#/$defs/…`, `anyOf`, `oneOf`; the annotations `$schema`, `$id`, `title`, `description`, `examples` are skipped; any other keyword in a reached subschema fails the check loudly.
- [x] Run `python3 -I -m unittest discover -s tests/arch-ontology`: T-1 – T-10 red on `NotImplementedError` or an assertion; every existing test green.

##### 1.4 Build and Validate
- [x] Record the red runs in Phase 05 `test-runs`.

#### Phase 2: The exporter ✅

**Why:** the mapping decisions of Phase 03 live in one pure module, testable without files. — source: DD-8 – DD-14, DD-16, DD-17

##### 2.1 Names
- [x] `_regular(name)`: `re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name)`.
- [x] `_quote(name)`: bare when regular, else `"` + name with `"` doubled + `"`.
- [x] `_unique(names)`: in the given order, a name equal case-insensitively to an earlier one gets `_2`, `_3`, … (also unique against the names already taken).

##### 2.2 Types
- [x] `_base(type_text)`: lower-case, cut at `(` and at `[`; keep `with time zone` / `without time zone`.
- [x] `SQLSERVER_TYPES`, `POSTGRESQL_TYPES`: base name → Ossie `DataType`, per DD-10 (SQL Server `timestamp`/`rowversion` → `Opaque`; PostgreSQL `timestamp`/`timestamp without time zone` → `DateTime`; arrays → `Opaque`).
- [x] `datatype(engine, type_text)`: an array (`[]`) → `Opaque`; a mapped base → its type; a base in the engine's list of other built-in types (`OPAQUE_SQLSERVER`, `OPAQUE_POSTGRESQL`: for example `uniqueidentifier`, `xml`, `varbinary`, `uuid`, `json`, `jsonb`, `bytea`, `interval`, `inet`) → `Opaque`; anything else — a user-defined type, schema-qualified or not — → `None`.

##### 2.3 Datasets and keys
- [x] Datasets from tables then views, sorted by (schema, name); dataset name via `_unique`.
- [x] `source` = `.`-joined `_quote` of database, schema, name.
- [x] Fields per column in position order: `name` (via `_unique` per dataset), `expression: {"sql": _quote(column)}`, `datatype` when not `None`, `description` when present.
- [x] Tables: `primary_key` (field names); `unique_keys` from unique constraints and unfiltered unique indexes whose entries are all column names, without the primary key's set and without repeats; omit when empty.
- [x] `description` on a dataset when `schema.json` has one.

##### 2.4 Relationships
- [x] Per table, per foreign key sorted by name: skip when `(references.schema, references.table)` is not documented, and count it.
- [x] `name` = `_unique` of `<from dataset>_<fk name>` across the model; `from`, `to` (dataset names), `from_columns`, `to_columns` (field names).
- [x] `cardinality: "OneToOne"` when `set(fk.columns)` equals the set of the primary key, a unique constraint or an unfiltered plain unique index of the from-table; else `"ManyToOne"`.

##### 2.5 Document
- [x] Root: `version`, `name` = `snake(database)`, `description` = "Catalog facts of the <database> database (<engine_version>), derived from schema.json: declared keys and foreign keys only, no metrics." plus " <n> foreign key(s) to tables not in this document are not included." when n > 0; `datasets`; `relationships` only when not empty.
- [x] `render(doc)`: `None` when `build` is `None`, else `json.dumps(…, indent=2, ensure_ascii=False) + "\n"`.

##### 2.6 Build and Validate
- [x] T-2 – T-6, T-8, T-10 green.

#### Phase 3: Wiring ✅

**Why:** every writer of the data store's files must write `ossie.json` too, inside the leak check, or the sample and a rerun drift. — source: DD-17; Phase 02 K-1 – K-3

##### 3.1 `inspect_datastore.py`
- [x] Docstring: add `data-stores/<database_snake_case>/ossie.json  the structure as an Apache Ossie semantic model`.
- [x] `write_outputs`: `ossie_mod = load_sibling("ossie_export")`; `text = ossie_mod.render(doc)`; when not `None` add `folder / OSSIE_FILE`; after the leak check and `remove_stale`, unlink a stale `ossie.json` when `text` is `None`; include it in the returned list after `view.html` when written.

##### 3.2 `ontology_files.py`
- [x] Docstring layout line for `ossie.json`.
- [x] `_store_intro`: "- Apache Ossie semantic model: [`ossie.json`](ossie.json)" — only when the store has a dataset.
- [x] `INDEX_INTRO`: "- **For semantic-layer tools**, read `ossie.json` (Apache Ossie 0.3.0.dev0, derived from `schema.json`)."
- [x] `build_index`: Files column adds `· [ossie.json](data-stores/<folder>/ossie.json)` when the store has a dataset.
- [x] `regenerate`: after the markdown, call `write_ossie(folder)` from `ossie_export`, loaded by path as `inspect_datastore.load_sibling` does.

##### 3.3 Build and Validate
- [x] T-1, T-7, T-9 (index and intro parts) green; existing tests green except `test_committed_sample_is_current` until Phase 4.

#### Phase 4: Documents and sample ✅

**Why:** the skill's documents list every file it writes, and the committed sample must match a fresh build. — source: Phase 02 "Where the data store's files are listed"; `test_committed_sample_is_current`

##### 4.1 Skill and governing documents
- [x] `SKILL.md` frontmatter `description`: "… schema.json for scripts, an Apache Ossie semantic model (ossie.json) for semantic-layer tools and a single-page browsable diagram for people."
- [x] `SKILL.md` "The ontology on disk": `ossie.json` line in the tree; one paragraph: derived from `schema.json`, Ossie `0.3.0.dev0`, datasets/fields/keys/relationships only, declared facts, no metrics, not read by any speccen script.
- [x] `SKILL.md` "What the script records": one line for `ossie.json`.
- [x] `SKILL.md` regenerate note: `python3 <skill-folder>/scripts/ossie_export.py <data-store-folder>` — or say that `ontology_files.py` writes it.
- [x] `system-ontology.md` tree: `ossie.json  the structure as an Apache Ossie semantic model, for other tools — never read by a phase`.
- [x] `README.md` skill row and `examples/README.md`: name `ossie.json`.

##### 4.2 Sample
- [x] Run `python3 -I examples/data-store-ontology/make_sample.py`; commit the new `ossie.json` and the changed `summary.md`, `index.md`.

##### 4.3 Build and Validate
- [x] Full suite green, including `test_committed_sample_is_current`; T-9 green.

#### Phase 5: Validation ✅

**Why:** the stdlib checker reads only the schema subset; the official validator is the independent evidence DD-15 asks for. — source: DD-15

##### 5.1 Checks
- [x] `python3 -I -m unittest discover -s tests/arch-ontology` — all green; record green runs.
- [x] In a throwaway virtual environment in the session scratchpad (outside the repository): install `pyyaml` and `jsonschema`, run Apache Ossie `validation/validate.py` on the sample `ossie.json` and on the fixture's export; record the output in Phase 05.
- [x] `node --check` on the viewer modules (unchanged, CI parity).
- [x] `python skills/sdd/sdd-implementation/scripts/test_register.py sync <bundle> --write` exits 0.

### Risk Mitigation

| Risk | Impact | Mitigation |
|---|---|---|
| Ossie `0.3.0.dev0` changes again | Medium | one version constant; the vendored schema is pinned; replacing both is a known step (fixture README) |
| The stdlib checker passes what the real validator rejects | Medium | Phase 5 runs the official validator once; the checker fails loudly on any schema keyword it does not implement |
| A type maps wrongly (for example SQL Server `timestamp`) | Low | engine-specific maps; T-10 pins the edge types |
| Names collide in real databases | Low | `_unique` with sorted, deterministic suffixes; T-6 |
| The export leaks a connection-string value | Low | it is in `files` before the leak check (K-1); it holds only names already in `schema.json` |

<a id="test-plan"></a>
### Test Plan

Test Plan — kind feature, profile default, level light.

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

Mutant checks: required none (level light); not required T-1 – T-9.

**Behaviours to cover:** error and failure — the leak check writes nothing (T-7); the empty
document writes no file and removes a stale one (T-8); a dangling foreign key is skipped, not an
error (T-5). Edges — case-insensitive repeats (T-6), user-defined and engine-specific types
(T-10), filtered and duplicate unique indexes (T-4), a view with no keys (T-4). Side effects —
`index.md` and `summary.md` link the file (T-9); `schema.json` is unchanged (T-1).

<a id="not-covered"></a>
**Not covered:**
- The stdlib checker covers only the schema keywords the vendored schema uses on the paths the
  export reaches; the full Ossie validator's semantic checks run once in Phase 5, not in CI.
- No test imports the export into a real Ossie consumer (Auto Ontology, a converter).
- The type maps cover the types listed in T-10 and DD-10; other built-in names fall back to
  `Opaque` without a test per name.
- No live database run: the export is tested from `schema.json` documents only, as every other
  output of the skill.

**Coverage intent:** qualitative — every requirement has a Proof row; the edges above are covered.

### Deviations Protocol

> "Any deviation from this Implementation Plan during Phase 05 must be:
> 1. Stopped immediately
> 2. Documented in `phase-05-implementation/phase.md` under the `deviations` anchor
> 3. Reviewed by the Architect before implementation continues"

In `autonomous` mode the delegate decides and records a deviation that stays within
implementation detail; a larger one is a stop.

<a id="requirements"></a>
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

<a id="outcome"></a>
## Outcome

Selected approach: a peer projection module, `ossie_export.py`, written by every writer inside
the leak check, proved by ten standard-library tests against a vendored, pinned Ossie schema and
one recorded run of the official validator.

<a id="open-items"></a>
## Open Items

| # | Item | Settles in |
|---|---|---|
| O-4 | `[O-4 \| The sample is regenerated]` — plan Phase 4.2 | Phase 05 |
| O-5 | `[O-5 \| What is "done"?]` — answered: R-1 – R-9 with their scenarios | closed |
| ADRs | the five binding placeholders of Phase 03 | review round |
