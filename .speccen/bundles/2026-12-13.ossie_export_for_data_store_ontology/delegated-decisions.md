---
type: DelegatedDecisions
description: Decisions taken under delegation in autonomous mode — review, adopt or override
---

# ossie export for data store ontology — Delegated Decisions

[Index](./index.md) · [State](./STATE.md) · [Log](./log.md)

---

<a id="dd-1"></a>
## DD-1 — The request is a feature

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS |
| **When** | 2026-12-13 09:55 UTC |
| **Question** | Is this a feature (a new output), not a refactoring? |
| **Interview question** | `01/1` |
| **Decision** | Feature — decided under delegation (autonomous). The session-start guess `refactoring` is replaced: a new file is added and nothing existing is restructured. |
| **Basis** | log.md: "add the ossie export via the speccen workflow" |
| **Alternatives** | refactoring |
| **Materiality** | not material |
| **Reach** | local — B-1 to B-6 do not hold: a classification of this request only |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" |

<a id="dd-2"></a>
## DD-2 — schema.json stays the source of truth

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS |
| **When** | 2026-12-13 09:55 UTC |
| **Question** | Does `schema.json` stay the source of truth, with the Ossie file derived from it and never read back? |
| **Interview question** | `01/2` |
| **Decision** | Yes — decided under delegation (autonomous). |
| **Basis** | log.md: "add the ossie export via the speccen workflow", given in reply to the recommendation to keep `schema.json` and add a derived export (carried prompts: "should the custom schema.json be replaced with an apache ossie model?") |
| **Alternatives** | replace `schema.json` with an Ossie model; keep both as equal sources |
| **Materiality** | not material — it keeps the data model as it is |
| **Reach** | binding (B-1) — later ontology layers and every script must read `schema.json`, not the export |
| **ADR** | [2026-12-13.schema_json_stays_source](./adrs/2026-12-13.schema_json_stays_source.md) (binding placeholder, written in Phase 03) |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" — ADR [2026-12-13.schema_json_stays_source](./adrs/2026-12-13.schema_json_stays_source.md), recorded on the Architect's "yes" |

<a id="dd-3"></a>
## DD-3 — Declared facts only

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS |
| **When** | 2026-12-13 09:55 UTC |
| **Question** | Does the export hold only declared facts — no metrics, no inferred relationships or meaning? |
| **Interview question** | `01/3` |
| **Decision** | Yes — decided under delegation (autonomous). |
| **Basis** | `skills/arch/arch-ontology-data-store/SKILL.md` rule 5 "Facts only" (project convention) |
| **Alternatives** | add inferred relationships or metrics |
| **Materiality** | not material — the convention decides it |
| **Reach** | local — it follows an existing rule (B-6 does not hold: the rule is applied, not changed) |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" |

<a id="dd-4"></a>
## DD-4 — arch-data-probe and the viewer unchanged

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS |
| **When** | 2026-12-13 09:55 UTC |
| **Question** | Are `arch-data-probe` and the viewer left unchanged? |
| **Interview question** | `01/4` |
| **Decision** | Yes — decided under delegation (autonomous). |
| **Basis** | DD-2 (nothing reads the export); the Architect's words name only the export |
| **Alternatives** | let the probe or the viewer read the Ossie file |
| **Materiality** | not material |
| **Reach** | local — a scope boundary of this feature |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" |

<a id="dd-5"></a>
## DD-5 — Both engines in scope

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS |
| **When** | 2026-12-13 09:55 UTC |
| **Question** | Are both engines (SQL Server, PostgreSQL) in scope? |
| **Interview question** | `01/5` |
| **Decision** | Yes — decided under delegation (autonomous). |
| **Basis** | DD-2 — the export is built from `schema.json`, which both engines produce |
| **Alternatives** | one engine first |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" |

<a id="dd-6"></a>
## DD-6 — Target Ossie 0.3.0.dev0

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW |
| **When** | 2026-12-13 09:58 UTC |
| **Question** | Which Apache Ossie core-spec version does the export write? |
| **Interview question** | `03/1` |
| **Decision** | `version: "0.3.0.dev0"`, pinned to Apache Ossie commit `fe77cfa`, held in one constant. — decided under delegation (autonomous). |
| **Basis** | the Architect's words name "an apache ossie model" and no version; the current spec and every converter in `apache/ossie-converters` use the flat `0.3.0.dev0` root (Phase 02 Data Model, target format) |
| **Alternatives** | `0.1.1` (the only release, with the removed `semantic_model` wrapper) |
| **Materiality** | MATERIAL — unconfirmed (a public contract: the output format; taken under `stops: proceed`) |
| **Reach** | binding (B-4 — a format the codebase did not write before; B-5 — the dev schema may break, a lasting limit users see) |
| **ADR** | [2026-12-13.ossie_version_0_3_0_dev0](./adrs/2026-12-13.ossie_version_0_3_0_dev0.md) |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" — ADR [2026-12-13.ossie_version_0_3_0_dev0](./adrs/2026-12-13.ossie_version_0_3_0_dev0.md), recorded on the Architect's "yes" |

<a id="dd-7"></a>
## DD-7 — ossie.json next to schema.json

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW |
| **When** | 2026-12-13 09:58 UTC |
| **Question** | Where is the export written, and in which document format? |
| **Interview question** | `03/2` |
| **Decision** | `data-stores/<database_snake_case>/ossie.json`, JSON, formatted as `schema.json` is. — decided under delegation (autonomous). |
| **Basis** | the spec accepts JSON or YAML; the scripts and tests are standard-library only (Phase 02, K-5, K-6); DD-2 (a projection next to its source) |
| **Alternatives** | block YAML written by a small writer; JSON text in a `.yaml` file |
| **Materiality** | MATERIAL — unconfirmed (a public contract: the output path and format) |
| **Reach** | binding (B-1 — later layers and tools refer to this path and format) |
| **ADR** | [2026-12-13.ossie_file_json_next_to_schema](./adrs/2026-12-13.ossie_file_json_next_to_schema.md) |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" — ADR [2026-12-13.ossie_file_json_next_to_schema](./adrs/2026-12-13.ossie_file_json_next_to_schema.md), recorded on the Architect's "yes" |

<a id="dd-8"></a>
## DD-8 — Name datasets, fields and relationships

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW |
| **When** | 2026-12-13 09:58 UTC |
| **Question** | How are Ossie dataset, field and relationship names formed? |
| **Interview question** | `03/3` |
| **Decision** | Dataset `<schema>_<table>`; field = column name; relationship `<dataset>_<foreign key name>`; exact case kept; a case-insensitive repeat in sorted order gets `_2`, `_3`; physical names stay in `source` and the expressions. — decided under delegation (autonomous). |
| **Basis** | Ossie spec: unique names, case-insensitive resolution, `dataset.field` qualification; Phase 02 Data Model facts 2 and 3 |
| **Alternatives** | `<schema>.<table>`; lower-cased names; the table name alone where it is unique |
| **Materiality** | MATERIAL — unconfirmed (a public contract: names other documents refer to) |
| **Reach** | binding (B-1 — mapping documents and metrics will refer to these names) |
| **ADR** | [2026-12-13.ossie_names](./adrs/2026-12-13.ossie_names.md) |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" — ADR [2026-12-13.ossie_names](./adrs/2026-12-13.ossie_names.md), recorded on the Architect's "yes" |

<a id="dd-9"></a>
## DD-9 — Quote identifiers only when needed

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW |
| **When** | 2026-12-13 09:58 UTC |
| **Question** | How are `source` and field expressions written? |
| **Interview question** | `03/4` |
| **Decision** | `source` = `<database>.<schema>.<table>`; each part, and each field expression, is the bare name when it matches `[A-Za-z_][A-Za-z0-9_]*`, otherwise ANSI double-quoted with `"` doubled. — decided under delegation (autonomous). |
| **Basis** | Ossie interop fixture `source-three-part` (`analytics.public.orders`); `expression_language.md:94` (ANSI `"` quoting) |
| **Alternatives** | always quote; never quote |
| **Materiality** | not material |
| **Reach** | local — a formatting rule inside the export |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" |

<a id="dd-10"></a>
## DD-10 — Map engine types to Ossie data types

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW |
| **When** | 2026-12-13 09:58 UTC |
| **Question** | How are engine-native types mapped to Ossie data types? |
| **Interview question** | `03/5` |
| **Decision** | A fixed table per engine from the base type name (the text before `(`, `[]` or a time-zone clause): integers → `Integer`; `decimal`, `numeric`, `money` → `Decimal`; `real`, `float`, `double precision` → `Float`; `bit`, `boolean` → `Boolean`; character types → `String`; `date` → `Date`; `time` (without zone) → `Time`; `datetime`, `datetime2`, `smalldatetime`, `timestamp without time zone` (PostgreSQL) → `DateTime`; `datetimeoffset`, `timestamp with time zone` → `DateTimeTz`; any other built-in type (for example `uuid`, `json`, `bytea`, SQL Server `timestamp`, arrays) → `Opaque`; a user-defined type → no `datatype`. — decided under delegation (autonomous). |
| **Basis** | Ossie spec Data types ("Omit `datatype` when the type is unknown"; `Opaque` for a known type outside the vocabulary); DD-3 (no guessing a user-defined type's base) |
| **Alternatives** | resolve user-defined types; omit `datatype` everywhere |
| **Materiality** | not material |
| **Reach** | local — a mapping inside the export |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" |

<a id="dd-11"></a>
## DD-11 — Views become datasets

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW |
| **When** | 2026-12-13 09:58 UTC |
| **Question** | Are views exported as datasets? |
| **Interview question** | `03/6` |
| **Decision** | Yes: fields only, no keys, no relationships. — decided under delegation (autonomous). |
| **Basis** | H-3; `schema.json` lists views with columns (Phase 02 Data Model fact 6); DD-3 |
| **Alternatives** | leave views out |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" |

<a id="dd-12"></a>
## DD-12 — Cardinality from declared keys

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW |
| **When** | 2026-12-13 09:58 UTC |
| **Question** | How is a relationship's cardinality set? |
| **Interview question** | `03/7` |
| **Decision** | `OneToOne` when the foreign-key columns, as a set, equal the from-table's primary key, a unique constraint or an unfiltered unique index on plain columns; otherwise `ManyToOne`. — decided under delegation (autonomous). |
| **Basis** | H-4; Ossie Cardinality (`ManyToOne` default; informational); DD-3 (declared keys only) |
| **Alternatives** | always `ManyToOne` |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" |

<a id="dd-13"></a>
## DD-13 — Unique keys from constraints and unfiltered unique indexes

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW |
| **When** | 2026-12-13 09:58 UTC |
| **Question** | What becomes `unique_keys`? |
| **Interview question** | `03/8` |
| **Decision** | Every unique constraint, and every unique index without a filter whose entries are all plain columns; duplicates of the primary key or of each other are left out. — decided under delegation (autonomous). |
| **Basis** | Phase 02 Data Model fact 5 (a filtered unique index is not a key of the whole table); Ossie Datasets (`unique_keys` name fields) |
| **Alternatives** | constraints only |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" |

<a id="dd-14"></a>
## DD-14 — Skip foreign keys to undocumented tables

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW |
| **When** | 2026-12-13 09:58 UTC |
| **Question** | What happens to a foreign key whose referenced table is not in the document? |
| **Interview question** | `03/9` |
| **Decision** | No relationship is written for it; it stays in `schema.json`, and the model's `description` says how many were left out. — decided under delegation (autonomous). |
| **Basis** | Phase 02 Data Model fact 4 (the page writer links only `known` tables, K-8); an Ossie relationship to a missing dataset is invalid |
| **Alternatives** | a dataset stub for the referenced table |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" |

<a id="dd-15"></a>
## DD-15 — Validate without a new dependency

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW |
| **When** | 2026-12-13 09:58 UTC |
| **Question** | How is the export proved valid Ossie? |
| **Interview question** | `03/10` |
| **Decision** | Vendor the pinned `ossie-schema.json` under `tests/arch-ontology/fixtures/` with its source and licence; Proof tests check the export, standard library only, against the required keys, enums and reference rules read from it. Once in Phase 05, the official validator also runs in a throwaway environment outside the repository, as evidence. — decided under delegation (autonomous). |
| **Basis** | stop condition 3 (no new dependency); Phase 02 K-5, K-6 (CI installs nothing); the bundle's test level `light` |
| **Alternatives** | add `jsonschema`/`pyyaml` to CI; no schema check |
| **Materiality** | MATERIAL — unconfirmed (it decides how acceptance is proved) |
| **Reach** | binding (B-4 — a third-party file vendored into the tests for the first time) |
| **ADR** | [2026-12-13.ossie_validation_without_dependency](./adrs/2026-12-13.ossie_validation_without_dependency.md) |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" — ADR [2026-12-13.ossie_validation_without_dependency](./adrs/2026-12-13.ossie_validation_without_dependency.md), recorded on the Architect's "yes" |

<a id="dd-16"></a>
## DD-16 — Physical facts left out of the export

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW |
| **When** | 2026-12-13 09:58 UTC |
| **Question** | Are check constraints, indexes, foreign-key actions and row estimates carried in `nonportable_extensions`? |
| **Interview question** | `03/11` |
| **Decision** | No: the export holds only what Ossie's core can say; `schema.json` keeps the rest. — decided under delegation (autonomous). |
| **Basis** | H-6; Ossie Non-portable Extensions ("Producers SHOULD use core constructs"); DD-2 |
| **Alternatives** | carry them under a `speccen` vendor extension |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" |

<a id="dd-17"></a>
## DD-17 — A peer module, written by every writer

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW |
| **When** | 2026-12-13 09:58 UTC |
| **Question** | Where is the export produced, and which entry points write it? |
| **Interview question** | `03/12` |
| **Decision** | A new module `scripts/ossie_export.py` (pure `build(doc)` returning the document, `render(doc)` returning the text, a CLI like `render_view.py`); `write_outputs` adds it to the files under the leak check and to the returned list; `ontology_files.regenerate` writes it too, so the sample build writes it. — decided under delegation (autonomous). |
| **Basis** | Phase 02: the `render_view.py` peer pattern; K-1 (the leak check covers every file in `files`); K-2, K-3 (the sample build goes through `regenerate`) |
| **Alternatives** | a function inside `ontology_files.py`; only `write_outputs` writes it |
| **Materiality** | not material |
| **Reach** | local — follows the existing projection pattern |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" |

<a id="dd-18"></a>
## DD-18 — No ossie.json for an empty data store

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION |
| **When** | 2026-12-13 10:05 UTC |
| **Question** | Is no `ossie.json` written for a document with no table or view, and a stale one removed? |
| **Interview question** | `04/1` |
| **Decision** | Yes. — decided under delegation (autonomous). |
| **Basis** | Ossie schema: `datasets` `minItems: 1`; Phase 03 Deepened understanding (O-11) |
| **Alternatives** | write a document with an empty `datasets` (invalid); write a placeholder dataset |
| **Materiality** | not material |
| **Reach** | local — follows DD-15, DD-17 or the bundle config |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" |

<a id="dd-19"></a>
## DD-19 — Keep test level light

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION |
| **When** | 2026-12-13 10:05 UTC |
| **Question** | Does the plan keep the bundle's test level `light`? |
| **Interview question** | `04/2` |
| **Decision** | Yes: red-first and green for every Proof test, no mutant checks. — decided under delegation (autonomous). |
| **Basis** | log.md: "light"; bundle `speccen-config.yaml` `tests: light` |
| **Alternatives** | `standard`, `full` |
| **Materiality** | not material |
| **Reach** | local — follows DD-15, DD-17 or the bundle config |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" |

<a id="dd-20"></a>
## DD-20 — Where the vendored schema lives

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION |
| **When** | 2026-12-13 10:05 UTC |
| **Question** | Where is the vendored Ossie schema stored, and how is its origin recorded? |
| **Interview question** | `04/3` |
| **Decision** | `tests/arch-ontology/fixtures/ossie/ossie-schema.json`, byte for byte, with a `README.md` naming the source URL, commit `fe77cfa` and the Apache-2.0 licence. — decided under delegation (autonomous). |
| **Basis** | DD-15; the existing fixture folder `tests/arch-ontology/fixtures/` |
| **Alternatives** | inline the needed enums in the test; fetch the schema at test time (network) |
| **Materiality** | not material |
| **Reach** | local — follows DD-15, DD-17 or the bundle config |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" |

<a id="dd-21"></a>
## DD-21 — Deviation 1 — the R-3 scenario names the database, not its folder

|     | Info |
| --- | --- |
| **Phase** | IMPLEMENTATION |
| **When** | 2026-12-13 10:20 UTC |
| **Question** | Does T-3 assert `ontology_fixture.dbo.Venue`, as the scenario wrote, or `OntologyFixture.dbo.Venue`, as R-3's rule gives? |
| **Interview question** | — (deviation) |
| **Decision** | `OntologyFixture.dbo.Venue` — the scenario misrecorded R-3's rule; APPROVED (delegated). — decided under delegation (autonomous). |
| **Basis** | R-3 SHALL text; DD-9 (`<database>.<schema>.<table>`); the fixture's `database` is `OntologyFixture` |
| **Alternatives** | assert the folder name (contradicts R-3 and DD-9) |
| **Materiality** | not material — repairs how a scenario recorded a decision |
| **Reach** | local — this bundle's tests and records |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" |

<a id="dd-22"></a>
## DD-22 — Deviation 2 — quote case-duplicate columns

|     | Info |
| --- | --- |
| **Phase** | IMPLEMENTATION |
| **When** | 2026-12-13 10:20 UTC |
| **Question** | How is a column written when another column of the same table differs from it only in case? |
| **Interview question** | — (deviation) |
| **Decision** | Quoted (`"Id"`, `"ID"`), even when its name is regular; APPROVED (delegated). — decided under delegation (autonomous). |
| **Basis** | R-6 scenario ("its expression still names the exact column"); Ossie `expression_language.md:90` (regular identifiers are case-insensitive) |
| **Alternatives** | keep it bare (R-6 fails: the two columns cannot be told apart) |
| **Materiality** | MATERIAL — unconfirmed (it refines the output contract DD-9 set; taken under `stops: proceed`) |
| **Reach** | local — a formatting rule inside the export |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" |

<a id="dd-23"></a>
## DD-23 — Deviation 3 — test helper details

|     | Info |
| --- | --- |
| **Phase** | IMPLEMENTATION |
| **When** | 2026-12-13 10:20 UTC |
| **Question** | Does the test checker resolve any `#/…` pointer, and does T-7 assert the file exists before reading it? |
| **Interview question** | — (deviation) |
| **Decision** | Yes to both; APPROVED (delegated). — decided under delegation (autonomous). |
| **Basis** | the vendored schema's own `$ref` values; governing skill → Tests (red for the right reason) |
| **Alternatives** | only `#/$defs/<name>` (the checker crashes on the schema) |
| **Materiality** | not material |
| **Reach** | local — this bundle's tests and records |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" |
