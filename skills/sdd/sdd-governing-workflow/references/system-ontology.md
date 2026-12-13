# System Ontology — reading and citing it

**Applies when:** `.speccen/architecture/ontology/index.md` exists and a phase reads the system ontology (Phases 02, 03, 04, 05, 07, 08), or a phase finds that the code under analysis or change touches a data store or a codebase the ontology describes.

> Part of the governing skill (`../SKILL.md`). A bold section name without a file — for
> example **Durable Store** — refers to a section of `../SKILL.md`, or of this file where it
> appears here. This file is the single source of truth for its content. The rules in
> `../SKILL.md` → **System Ontology** and Invariant 15 always hold.

## What it is

The system ontology is a set of plain files with facts about the system, derived from a source of
truth by the `arch-ontology-*` skills. It has two layers today — the data stores, from
`arch-ontology-data-store`, and the components layer of the codebases, from `arch-ontology-components`
— and a business capability layer is planned on top:

```
.speccen/architecture/ontology/
├── index.md                              entry point: every layer
├── data-stores/<database_snake_case>/
    ├── summary.md                        counts, every table, every foreign key — or, when split,
    │                                     the schemas and the links between them
    ├── summary-<schema>.md               split data stores only: one schema's tables and foreign keys
    ├── tables/<schema>.<table>.md        one page per table or view
    ├── schema.json                       the full structure, for scripts
    ├── ossie.json                        the structure as an Apache Ossie semantic model, for other
    │                                     tools — never read by a phase
    └── view.html                         a diagram for people — never read by a phase
└── components/<codebase>/
    ├── summary.md                        components by role, operations and the tables and APIs
    │                                     they reach, what needs attention
    ├── components/<Name>.md              one page per component: service contract (signatures),
    │                                     operations, calls in and out, data and API links, each
    │                                     with provenance and file:line
    ├── models/<Name>.md                  one page per model exchanged between components or EF
    │                                     Core entity: properties, attributes, table and columns
    ├── components.json                   the full model, for scripts
    ├── view.html                         a view for people — never read by a phase
    └── certified.json, classification.json   the person's confirmations and the agent's role proposals
```

**Provenance.** Every fact in the data-store layer is `declared` by the database catalog. In the
components layer every role and link states its provenance: `declared` (read from the code at its
`file:line` — a base type, a DI registration, an explicit EF Core mapping, an exact table match),
`inferred` (by a rule or convention, with its reason — a role from a class name, the only
implementer of an unregistered interface, a table named after a `DbSet`, a match on case only, a
role the agent proposed) or `certified` (the person confirmed it in `certified.json`). The
component roles come from a pluggable taxonomy (IDesign by default); read the role names from the
summary, never assume them.

It is not part of the durable store: it holds no decisions, lessons or notes, it is never
graduated, superseded or reconciled, and its files are regenerated, not edited.

## Reading order — load only what the task needs

1. `index.md` — which data stores and codebases exist, with their counts.
2. The data store's `summary.md` — every table with its primary key and referenced tables, and
   every foreign key with its delete and update actions. Read its frontmatter `database` and
   `engine_version` to know which database the facts came from. When its frontmatter has
   `split: "by-schema"` (a large data store with several schemas), `summary.md` lists the schemas
   and how many foreign keys link each pair; read `summary-<schema>.md` only for the schemas the
   work touches — each lists its tables, its foreign keys and those coming into it.
3. Only the table pages the work touches: `tables/<schema>.<table>.md`, and the pages of the
   tables they reference or are referenced by when a relation matters to the work (a cascade, a
   required parent, a delete path). Select pages by their frontmatter (`schema`, `name`) or by the
   links in `summary.md`; do not open every page.
4. `schema.json` only for a question across many tables that the markdown does not answer —
   query it (for example with `jq` or a short script) rather than reading it whole.

For the components layer:

1. The codebase's `summary.md` — the components by role, every operation with the tables and APIs
   its chain reaches, and "Needs attention" (unclassified components, calls the taxonomy does not
   allow, unresolved calls, stale certifications).
2. Only the component pages the work touches: `components/<Name>.md` — its service contract
   (each method's full signature), its operations and their chains, calls in and out, data and
   API links with ids, provenance and `file:line`. From a data link, follow the table link into
   the data-store layer.
3. Only the model pages the work touches: `models/<Name>.md` — the properties of a request, DTO or
   entity with their types, `required`/nullable, defaults and validation or serialization
   attributes, where the model is exchanged, and for an entity its table and columns. Use them for
   contract changes, validation rules and data mapping; check an `inferred` model → entity or
   property → column link in the code before a finding rests on it.
4. `components.json` only for a question across many components (for example, every operation that
   writes a given table) — query it rather than reading it whole.

Searches over the ontology may run as search units ([subagent-execution.md](subagent-execution.md)
→ Search), like searches over the code.

## What it can and cannot establish

- **It can establish** what the catalog of one database declared when the skill last ran:
  tables, columns and types, nullability, defaults, keys, foreign keys with their actions,
  checks, indexes, and estimated row counts.
- **It cannot establish** meaning, intent, or a relationship no foreign key declares. A column
  named like another table's key is not a relationship. Row counts are estimates, not data.
- **The components layer can establish** which components, operations and calls the source text
  states, and which tables and external APIs they reach through EF Core and `HttpClient`, each with
  its provenance. **It cannot establish** what reflection, source generators, convention-based DI,
  raw SQL, stored procedures, delegates or events do: such calls and tables are missing, not wrong.
  Treat an `inferred` link as a hypothesis to check in the code before a finding rests on it.
- **It is a snapshot.** It may lag behind the code. Before a finding rests on it, check it
  against the code's own data definitions (migrations, models, DDL scripts, ORM mappings):
  - Agreement: cite both.
  - Disagreement: the code states what the system will become, the ontology what one database
    held. Record the difference as a finding (`ontology lags the code` or `database differs from
    the code's model`), state which source each side comes from, and never silently prefer one.
  - Only the ontology covers it (for example, a database without migrations in this
    repository): cite the ontology and say so.

## Citing it

Cite an ontology fact like code evidence, with its path and the fact:
`ontology: data-stores/<database>/tables/<schema>.<table>.md — FK_X: (A) → schema.T (Id), on delete CASCADE`,
or, for a component link, with its id and provenance:
`ontology: components/<codebase>/components/BookingManager.md — call:BookingManager.Book->PricingEngine.Price (declared, Managers/BookingManager.cs:34)`.
Quote only the rows the finding needs; never copy whole pages or `schema.json` into the bundle.

## When the work changes a data store

Phase 04 names, in the Implementation Plan, each data store whose structure the change alters
(new or dropped tables or columns, changed keys, foreign keys or their actions). Phase 05 records
a structural change outside that list as a deviation. Phase 06 reports, among the results, that the ontology of those data stores
is now stale and that the person can regenerate it with `/speccen:arch-ontology-data-store`.
Likewise, when the change adds, removes or rewires components, operations or data access in a
codebase the components layer describes, Phase 06 reports that layer as stale
(`/speccen:arch-ontology-components`). No phase regenerates either.

## When it is missing or incomplete

No ontology, or no data store or codebase for the system in question, is not a finding and not a gap to
fill: the phase works from the code as it always has. A phase may mention in its open items that
an ontology of that data store would help, once, and never as a blocker.
