---
type: Phase
phase: "02 — Code Analysis"
status: COMPLETE
description: The export slots into write_outputs and regenerate as one more pure projection of schema.json; the naming, type-mapping and validation gaps go to Phase 03
---

<a id="phase-top"></a>
# ossie export for data store ontology — Code Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied |
|---|---|---|
| none | — | `.speccen/extensions/` does not exist |

<a id="code-analysis"></a>
## Code Analysis

### Orientation

- **Component:** the `arch-ontology-data-store` skill —
  `skills/arch/arch-ontology-data-store/SKILL.md` and three scripts under `scripts/`:
  `inspect_datastore.py` (747 lines: connect, read the catalog, build `schema.json`, write every
  file), `ontology_files.py` (410 lines: the markdown pages and `index.md`, all derived from
  `schema.json`), `render_view.py` (68 lines: `view.html`). Introduced in `4d2af97`.
- **Dependents:** `skills/arch/arch-data-probe/scripts/probe.py` reads `schema.json`
  (`probe.py:89`); `examples/data-store-ontology/make_sample.py` builds the committed sample with
  the skill's own functions; `tests/arch-ontology/` tests both skills; the governing skill reads
  the ontology through `references/system-ontology.md`.
- **Durable store:** `.speccen/index.md` lists no decision, lesson or note about the system
  ontology. The lesson "Escape `|` in every table cell, also inside backticks" applies to bundle
  tables.
- **System ontology:** `.speccen/architecture/ontology/` does not exist in this repository; the
  committed sample `examples/data-store-ontology/ontology/` plays its role for tests.

### Architecture Overview

```
inspect_datastore.main ─► inspect_<engine>(c) ─► normalise ─► build_document  (schema.json dict)
                                                                   │
                                                                   ▼
                                                          write_outputs(root, doc, secrets)
                                                          ├─ ontology_files.store_files  → *.md
                                                          ├─ render_view.render           → view.html
                                                          └─ ontology_files.build_index   → index.md

ontology_files.regenerate(root)   (no connection; reruns the markdown + index from schema.json)
render_view.write_view(folder)    (no connection; reruns view.html from schema.json)
```

Every output except `schema.json` is a pure function of the `schema.json` document. Sibling
modules are loaded by path (`load_sibling`, `inspect_datastore.py:654`), because the script runs
under `python -I`, which drops the script directory from `sys.path`.

### Behavioural Analysis — `write_outputs`

`inspect_datastore.py:664–688`:

```
        ┌───────────────────────────────────────┐
        │ write_outputs(root, doc, secrets)     │
        └──────────────────┬────────────────────┘
                           ▼
        ┌───────────────────────────────────────┐
        │ folder = ontology/data-stores/        │
        │          snake(doc["database"])       │
        │ markdown = store_files(doc, store_id) │
        │ files = {schema.json, view.html}      │
        │         + markdown                    │
        └──────────────────┬────────────────────┘
                           ▼
              ┌─────────────────────────────┐
              │ any file holds a secret     │
              │ value (find_secrets)?       │
              └──────┬───────────────┬──────┘
                  yes│               │no
                     ▼               ▼
   ┌────────────────────────┐  ┌──────────────────────────────┐
   │ raise Fail(code 4):    │  │ mkdir tables/                │
   │ nothing written        │  │ remove_stale(folder, markdown)│
   └────────────────────────┘  │ write every file             │
                               │ write index.md (build_index) │
                               └──────────────┬───────────────┘
                                              ▼
                               ┌──────────────────────────────┐
                               │ return folder, [schema.json, │
                               │ summaries, view.html,        │
                               │ tables/, index.md]           │
                               └──────────────────────────────┘
```

- The leak check runs over **every** file text before anything is written
  (`inspect_datastore.py:676`), so a new file added to `files` is covered automatically.
- `index.md` is written after the check and is not itself checked; it holds only counts and
  links.
- The return list drives the "wrote …" lines that `main` prints (`inspect_datastore.py:730–732`)
  and that the skill's Step 3 reports.
- `remove_stale` (`ontology_files.py:245`) only removes `summary-*.md` and `tables/*.md`; any
  other file in the folder is overwritten, never removed.

### Behavioural Analysis — `regenerate` and the sample

- `ontology_files.regenerate` (`ontology_files.py:384–396`) rewrites the markdown and `index.md`
  from each `schema.json`, but **not** `view.html`; the skill documents a separate
  `render_view.py` call for that (`SKILL.md`, "After a change to the viewer or the page writers").
- `make_sample.build` (`make_sample.py:165–173`) writes `schema.json` itself, then calls
  `files.regenerate(out)` and `view.write_view(folder)`. It does **not** call `write_outputs`.
  So a file written only by `write_outputs` would not appear in the sample.
- `ExampleTests.test_committed_sample_is_current` (`test_arch_ontology.py:217`) compares the
  sample's files, byte for byte and **by file list**, with a fresh build. Any change to what the
  sample builder writes must be followed by rerunning `make_sample.py`.

### Data Model

`schema.json` (`build_document`, `inspect_datastore.py:614`), format
`speccen.ontology.data-store/1`:

| Level | Keys relevant to an Ossie export |
|---|---|
| document | `format`, `engine` (`sqlserver` · `postgresql`), `engine_version`, `database`, `tables[]`, `views[]` |
| table / view | `schema`, `name`, `description`?, `columns[]`, `primary_key`? `{name, columns}`, `unique_constraints`? `[{name, columns}]`, `foreign_keys`? (tables only), `indexes`? (`unique`, `filter`?) |
| column | `name`, `position`, `type` (engine-native text), `nullable`, `default`?, `identity`?, `computed`?, `description`? |
| foreign key | `name`, `columns[]`, `references {schema, table, columns[]}`, `on_delete`, `on_update`, `enforced`, `trusted` |

Facts that bear on the export:

1. **Types are engine-native strings**, for example `int`, `decimal(10,2)`, `nvarchar(max)`,
   `datetimeoffset(0)` (SQL Server, `mssql_type`, `inspect_datastore.py:306`) and `bigint`,
   `numeric(12,2)`, `timestamp with time zone`, `text` (PostgreSQL, `format_type`). A
   user-defined type is recorded by its name only (`dbo.ShortName` in the test fixture), so its
   base type is unknown. Ossie needs a logical `datatype` from a fixed list, or none.
2. **Names are case-sensitive and schema-qualified** in `schema.json`. The same table name may
   occur in two schemas (the sample has 4 schemas). Ossie dataset names must be unique in the
   model, and field names resolve case-insensitively (Ossie `spec.md` → Datasets, Version
   History).
3. **Constraint names are not unique across a database on PostgreSQL** (they are per table), so
   a foreign key's `name` alone cannot name an Ossie relationship uniquely.
4. **A foreign key may reference a table that is not in `schema.json`** — for example a table
   owned by an extension, which `PG_RELS` excludes (`inspect_datastore.py:476–481`). The table
   page writer already handles this: it links only references in its `known` set
   (`ontology_files.py:258`, `:328`). An Ossie relationship to a missing dataset would be
   invalid.
5. **Unique indexes** are recorded under `indexes` with `unique: true` and an optional `filter`,
   separate from `unique_constraints`. A filtered unique index is not a key of the whole table.
6. **Views** have columns and an optional description, but no keys and no foreign keys.
7. **Cardinalities** in the sample: 24 tables, 2 views, 186 columns, 34 foreign keys, 9 unique
   constraints, 4 schemas; the fixture: 3 tables, 1 view, 20 columns, 3 foreign keys (one
   composite).

**Target format (external, Apache Ossie `fe77cfa`, core spec `0.3.0.dev0`):** root `version`,
`name`, `datasets` required; a dataset has `name`, `source` (`database.schema.table`),
`primary_key`, `unique_keys`, `description`, `fields`; a field has `name`, `expression`
(`sql`, a portable `OSSIE_SQL_2026` expression; identifiers quoted with `"`), `datatype`
(`String`, `Integer`, `Decimal`, `Float`, `Boolean`, `Date`, `Time`, `DateTime`, `DateTimeTz`,
`Opaque`; omit when unknown), `description`; a relationship has `name`, `from`, `to`,
`from_columns`, `to_columns` (field names) and `cardinality` (`ManyToOne` default, `OneToMany`,
`OneToOne`; informational). The spec marks the version as mutable ("do not depend on this version
in production"). Its validator, `validation/validate.py`, needs `pyyaml` and `jsonschema`.

### Coding Patterns & Style

- **Standard library only** in every script and test; the only third-party imports are the
  database drivers, loaded on demand. The test module says "no database, no driver, standard
  library only" (`test_arch_ontology.py:1`).
- **Deterministic output, no timestamps**: keys in a fixed order (`normalise`), lists sorted by
  name, `json.dumps(..., indent=2, ensure_ascii=False) + "\n"`. A test asserts byte-identical
  reruns (`test_deterministic`).
- **YAML without a YAML library**: `ontology_files.yaml_str` writes a scalar as a JSON string,
  "a JSON string is a valid YAML scalar" (`ontology_files.py:51–52`); `front()` builds the
  frontmatter from it.
- **Small pure functions** returning text (`build_summary`, `build_table_page`, `build_index`),
  with the writing done in one place (`write_outputs`, `regenerate`).
- **Errors**: `Fail(message, code)` with exit codes 0–4; every message is scrubbed of the
  connection string.
- **Naming**: snake_case functions, module docstrings that list the files written.

**Test conventions**

- Framework: `unittest`, run as `python -I -m unittest discover -s tests/arch-ontology`
  (`.github/workflows/arch-ontology.yml`), on any `python-version: '3.x'`, with no
  `pip install` step.
- Layout: `tests/arch-ontology/test_arch_ontology.py` (class per concern: `OutputTests`,
  `SplitTests`, `ViewerTests`, `ExampleTests`, `SkillTextTests`) and `test_data_probe.py`;
  fixture `tests/arch-ontology/fixtures/schema.json`.
- Modules are loaded by path (`load()`), outputs written into a `tempfile.TemporaryDirectory`.
- Text checks on skill files with `assertIn` (`SkillTextTests`).
- The CI job runs on changes under `skills/arch/**`, `tests/arch-ontology/**` and
  `examples/data-store-ontology/**`.

### Performance Characteristics

Building any output is O(tables × columns + foreign keys) over an in-memory document; the sample
(186 columns) and the fixture are trivial. The only size rule is the summary split at 16 KB
(`SPLIT_BYTES`, `ontology_files.py:81`). An Ossie document holds one entry per column, so it
grows like `schema.json` itself; no split exists or is needed for scripts.

### Relationship to Similar Components

- `render_view.py` is the closest peer: a second projection of `schema.json` with its own module,
  a `render(doc)` function returning text, a `write_view(folder)` that rereads `schema.json`, and
  a CLI (`render_view.py:29`, `:45`, `:53`).
- `ontology_files.py` is the projection for agents, with `regenerate` as its no-connection
  entry point.
- `probe.py` is the only consumer of `schema.json` outside the skill; it reads names, keys and
  foreign keys.

### Where the data store's files are listed

| Place | What it lists |
|---|---|
| `inspect_datastore.py:17–22` | module docstring: the files written |
| `inspect_datastore.py:670–688` | `write_outputs`: the `files` dict and the returned list |
| `ontology_files.py:6–16` | module docstring: the layout |
| `ontology_files.py:148–162` | `_store_intro`: the links at the top of every summary |
| `ontology_files.py:335–351` | `INDEX_INTRO`: "For scripts, read `schema.json`" |
| `ontology_files.py:373–378` | `build_index`: the Files column per data store |
| `skills/arch/arch-ontology-data-store/SKILL.md:3` | frontmatter `description` |
| `SKILL.md:137–150`, `:170–176` | "The ontology on disk" tree; "What the script records" |
| `skills/sdd/sdd-governing-workflow/references/system-ontology.md:17–26` | the tree a phase reads |
| `README.md:85` | the skill row |
| `examples/README.md:41–45` | the sample's files |
| `examples/data-store-ontology/make_sample.py:165–173` | what the sample build writes |

### Template Structure

Not applicable.

### Known Issues & Code Commentary

No `TODO`, `FIXME`, `HACK` or `XXX` in `skills/arch/arch-ontology-data-store/scripts/`. The
relevant comment is `inspect_datastore.py:675`: "Check every file before anything is written: a
leak leaves nothing behind."

<a id="conventions"></a>
## Project Conventions Confirmation

#### `.claude/`
**Read:** the folder does not exist.

#### `.github/SECURITY.md`
**Read:** ✓
**CRITICAL/MANDATORY Rules:** "Please do not report security vulnerabilities through public GitHub issues, discussions, or pull requests."
**Architecture Boundaries:** N/A
**Technology Constraints:** calendar versions `YY.MDD.N`; fixes on the latest release only
**Naming Conventions:** N/A
**Critical Workflows:** private vulnerability reporting
**Hard Constraints:** in scope: "Instructions or commands that could cause an assistant to run unintended or destructive actions", "Prompt-injection weaknesses in the skills and workflows", "Secrets or credentials committed to the repository"

#### `.github/workflows/arch-ontology.yml` (no `.md`; read because it runs this component's tests)
**Read:** ✓
**Critical Workflows:** `python -I -m unittest discover -s tests/arch-ontology`; `node --check` on the viewer modules
**Technology Constraints:** `python-version: '3.x'`; no dependency installation

No other `.md` file exists in `.claude/` or `.github/`. The skill's own rules
(`SKILL.md` → "Rules that hold in every step") bind the change: rule 5 "**Facts only.** Report
what the catalog declares. Do not add business meaning, guessed relationships (a column named
`customer_id` without a foreign key is not a relationship), or groupings." and rule 6 "No file
has a timestamp, so an unchanged database gives identical files. Never edit these files by hand."
Governing Invariant 15: "only the `arch-ontology-*` skills write it".

<a id="binding-decisions"></a>
## Binding decisions for Phase 03

None new in this phase. DD-2 is carried from [Phase 01](../phase-01-feature-analysis/phase.md#binding-decisions).

<a id="outcome"></a>
## Executive Summary

- **Dominant finding:** every output but `schema.json` is already a pure projection of it, and
  `write_outputs` checks every file for leaks before writing. An Ossie projection fits this
  pattern as a peer of `render_view.py`; no structure resists it.
- **What the mapping must settle (Phase 03):** engine-native types to Ossie data types (with
  user-defined types unknown); unique dataset names across schemas and case-insensitive field
  names; unique relationship names; foreign keys to tables outside the document; whether
  filtered unique indexes count as keys; the file's format and name; whether `regenerate` and the
  sample build write it.
- **Key constraint:** the code and CI are standard-library only. Ossie's validator needs `pyyaml`
  and `jsonschema`, so validating against the schema in CI would add a dependency (a hard stop
  in autonomous mode) unless the check is done without them.

<a id="open-items"></a>
## Open Items

| # | Item | Settles in |
|---|---|---|
| O-1 | `[O-1 \| Which Ossie version and document format does the export write?]` — the code favours JSON-compatible text (`yaml_str`) | Phase 03 |
| O-2 | `[O-2 \| How is the output proved valid Ossie without a new dependency?]` | Phase 03 / 04 |
| O-3 | `[O-3 \| Which files list the data store's output?]` — answered: the table "Where the data store's files are listed" | closed |
| O-4 | `[O-4 \| Is the sample regenerated with the new file?]` — answered as a fact: `test_committed_sample_is_current` forces it once the sample builder writes the file | Phase 04 (plan) |
| O-5 | `[O-5 \| What is "done"?]` | Phase 04 |
| O-6 | `[O-6 \| How are engine-native types mapped to Ossie data types, and what happens to user-defined types?]` | Phase 03 |
| O-7 | `[O-7 \| How are dataset, field and relationship names made unique (schemas, case, per-table constraint names)?]` | Phase 03 |
| O-8 | `[O-8 \| What happens to a foreign key whose referenced table is not in the document?]` | Phase 03 |
| O-9 | `[O-9 \| Do filtered or unfiltered unique indexes become unique_keys?]` | Phase 03 |
| O-10 | `[O-10 \| Do regenerate and make_sample write the Ossie file, as they write the markdown?]` | Phase 03 |
