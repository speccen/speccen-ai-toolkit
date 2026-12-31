# System Ontology — reading and citing it

**Applies when:** `.speccen/architecture/ontology/index.md` exists and a phase reads the system ontology (Phases 02, 03, 04, 05, 07, 08), or a phase finds that the code under analysis or change touches a data store or a codebase the ontology describes.

> Part of the governing skill (`../SKILL.md`). A bold section name without a file — for
> example **Durable Store** — refers to a section of `../SKILL.md`, or of this file where it
> appears here. This file is the single source of truth for its content. The rules in
> `../SKILL.md` → **System Ontology** and Invariant 15 always hold.

## What it is

The system ontology is a set of plain files with facts about the system, derived from a source of
truth by the `arch-ontology-*` skills. It has eight layers today — the data stores, from
`arch-ontology-data-store`; the components layer of the codebases, from `arch-ontology-components`;
the domain layer, the state rules of a codebase, from `arch-ontology-components-domain`; the
behaviour layer, the integration rules that drive how components call each other, from
`arch-ontology-components-behaviour`; the frontend layer, the units of an Angular app and the backend operations that they
use, from `arch-ontology-frontend`; the rules layer, the rules in plain English that an agent read from
code and comments, from `arch-ontology-rules-reading`; the data meaning layer, what each table is for and who owns its
content, from `arch-ontology-data-meaning`; and the system map, the parts of the complete system and the
relations between them, from `arch-ontology-system-map` — and a business capability layer is planned on top:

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
└── domain/<codebase>/
    ├── summary.md                        lifecycles, the state rules by kind, what needs attention
    ├── entities/<Entity>.md              one page per entity: its state properties and every state
    │                                     rule on it, each with where it is enforced and its provenance
    ├── domain.json                       the full model, for scripts (rules in speccen.ontology.rules/1)
    ├── view.html                         state diagrams for people — never read by a phase
    └── certified.json, proposals.json    the person's confirmations and the agent's proposals
└── behaviour/<codebase>/
    ├── summary.md                        the operations, the integration rules by kind, what needs attention
    ├── operations/<Component>.<Operation>.md   one page per operation: its explanation, steps, the rules
    │                                     that trigger them, the conditions and constraints, the
    │                                     domain rules and data-store constraints in play
    ├── behaviour.json                    the full model, for scripts (rules in speccen.ontology.rules/1)
    ├── view.html                         operation cards with sequence diagrams, for people — never read by a phase
    └── certified.json, proposals.json    the person's confirmations and the agent's proposals
└── frontend/<frontend>/
    ├── summary.md                        the features, the routes and what needs attention
    ├── api-calls.md                      each backend operation with the API call that reaches it and the components that start it
    ├── features/<folder>.md              the components and services of one feature folder: what each one uses, and who uses it
    ├── frontend.json                     the same, for scripts (format speccen.ontology.frontend/1)
    └── view.html                         the same for people — never read by a phase
└── rules/<codebase>/
    ├── rules.md                          the differences between comments and code, then the rules by subject,
    │                                     each with the file and line of its proof
    ├── rules.json                        the same, for scripts (format speccen.ontology.rules-reading/1)
    ├── view.html                         the same for people — never read by a phase
    └── rules.txt                         what the agent wrote; the source of the other files
└── data-meaning/<data store>/
    ├── catalog.md                        what each table is for, by business area; only when areas.txt is there
    ├── ownership.md                      the source of truth and the owner of the content of each table; only when owners.txt is there
    ├── codelists.md                      the small tables with fixed values, and the members of the enum in the code; only when codelists.txt is there
    ├── codelist-values.json              the rows of the code lists that a person approved, with the date; often not there
    ├── versions.md                       which version, status or date makes a row valid, with the code that tests it; only when versions.txt is there
    ├── data-meaning.json                 the same, for scripts (format speccen.ontology.data-meaning/1)
    └── areas.txt, owners.txt, codelists.txt, notes.txt, versions.txt    what the agent wrote; the source of the other files
└── system-map/                           one for the repository
    ├── system-map.md                     the parts by type, then all relations, each with its evidence, and the modules of each large codebase
    ├── system-map.json                   the same, for scripts (format speccen.ontology.system-map/2)
    ├── system-map.jsonld                 the same as linked data, for other tools — never read by a phase
    ├── system-map.html                   the same with a picture, for people — never read by a phase
    ├── lineage.md                        for each table: the components that use it, directly or through a cache
    ├── lineage.json                      the same, with the place in the code (format speccen.ontology.lineage/2)
    ├── caches.txt                        how the caches work, as search patterns; only when a person or an agent wrote it
    └── model.txt                         what the person and the agent wrote; the source of the map
```

**Rules.** Every business rule of the domain and behaviour layers is one record in the shared rule format
(`skills/arch/rule-model.md`). It has a stable id built from what it governs, for example
`transition:Order.Status->Submitted@OrderAccess.Submit`. It also has a kind and its enforcement
points: `file:line` in code, or a table and constraint in the database. A rule's **statement** is an
agent's sentence. It stays `inferred` until the person certifies the rule. Its **`dsl`** is the same rule as a formal
text in the rule DSL (`skills/arch/rule-dsl.md`), with conditions in CEL. When the facts have no certain text,
`dsl_gap` says why. One text is one rule: another rule of the same operation can stop it before.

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

The components, domain, behaviour, rules and data meaning layers and the system map also have a `sources.json`: hashes of what they were built from, for the check
below. Never read by a phase.

## Is a layer out of date?

Before a finding rests on a layer, run `python3 <toolkit>/skills/arch/ontology_status.py --root <repo-root>`. It writes nothing, and says for
each layer: `current`, `source changed`, `layer changed` or `not known`, with the changed files, the proofs that are gone and the
skills to run again, in order. Exit code 0: all is current; 3: a layer is not. For a layer that is not `current`, check each fact in the code first. Do
not build a layer again inside a phase, unless the person asks for it. A data store is always `not known`: compare it with the migrations.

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

For the domain layer:

1. The codebase's domain `summary.md`. It has these sections:
   - every lifecycle, with its states and, when the set of states lives in a lookup table, the
     table that holds it ("held as data");
   - the rule catalogue by kind: transitions, cross-field invariants, implicit side effects, hidden
     visibility, state-dependent behaviour, reactions;
   - "Needs attention".
2. Only the entity pages the work touches: `entities/<Entity>.md`. A page holds every state rule on
   the entity, with these details:
   - transitions, with their guards as written, the thrown exception and the operations that
     perform them;
   - invariants, side effects (save hooks, soft deletes, defaults, concurrency tokens) and visibility
     rules (query filters);
   - each rule's enforcement points, with their provenance.

   Read the entity pages before a change to how an entity is saved, read, deleted or moved
   between states.
3. `domain.json` only for a question across many entities. Query it rather than reading it whole.

For the behaviour layer:

1. The codebase's behaviour `summary.md`: every operation with its rule count, the rule catalogue by
   kind (gates, routes, rejects, sequences, derived arguments, failures, permissions), and "Needs
   attention", which also lists ignored faults and operations without an authorization attribute.
2. Only the operation pages the work touches: `operations/<Component>.<Operation>.md`. A page explains
   the operation in STE, then lists its steps as a call tree, the rules on each step with their
   conditions and enforcement points, the conditions and constraints (validators, attributes,
   data-store constraints), and the domain rules in play, each with its link provenance. Read the
   operation pages before a change to a call between components, a condition around a call, a
   validator or an event handler.
3. `behaviour.json` only for a question across many operations.

For the frontend layer:

1. `api-calls.md`, when the work changes an operation of a controller: search the name of the operation to find the components that use it. "Through a central
   service" says that these components can start it; it does not say that they do.
2. `features/<folder>.md`, when the work changes a component or a service: "Used by" says what a change can touch.
3. The link from an API call to a controller action is `inferred` from the route. A condition in a screen is not in this layer, and is no protection.

For the rules layer:

1. The codebase's `rules.md`: search it for the subject of the work. Read the differences of that subject first: a comment that
   disagrees with the code can mislead the analysis.
2. Each rule and difference is `inferred`: an agent read the code, and nobody ran the application. Open the line of the proof before
   a finding rests on it. The mark "check again" says that the proof is gone; treat such a rule as not known.
3. The scope is only the subjects that the page names. A subject that is not there was not read; it does not mean that it has no rule.

For the data meaning layer:

1. `catalog.md`: search it for the name of a table, or read one business area. The meaning is `inferred`: an agent wrote it from the names, the
   foreign keys and the code.
2. `ownership.md`, before a plan changes the content of a table: a change in another place than the source of truth can be lost. An owner that is "not known"
   is an open question for the person, and never a reason to choose one.
3. `codelists.md`, when the work adds or changes a value of a type or status: the table and the enum must change together.
4. `versions.md`, when the work selects rows by a version, a status, a flag or a date. "No effect" means that no code uses the column; the mark "check again" at a
   search says that this is no longer sure.
5. "Not done yet" and the mark "check again" say that the page has no answer for these tables.

For the system map:

1. `system-map.md`, for work that touches more than one part of the system: which part calls, reads or writes which other one.
2. A relation that is "documented, not found in the code" is a claim of a document. "On the branch" says that it is not in the
   present code. The mark "check again" says that the evidence is gone; treat it as not known.
3. `lineage.md`, for work that changes a table or a cache: which components read or write it. The file can be long: search it for the
   name of the table. A table without a known user can be in use; the page says what the script does not see.
3. A person and an agent wrote the map. A relation that is not there was not written; it does not mean that it does not exist.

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
- **The domain layer can establish** the state rules the source text and the catalog state:
  - writes to state properties with their literal or enum values, traced one call level;
  - guards and guard clauses as written;
  - cross-field checks;
  - save hooks, query filters, defaults and concurrency tokens;
  - events raised with a transition.

  **It cannot establish** these things:
  - states held as data in a lookup table, because the table is named, never read;
  - triggers;
  - values traced further than one call;
  - guards in other forms;
  - the chains of event handlers.

  A lifecycle may therefore be incomplete. "Needs attention" says where. A statement is a
  hypothesis until it is `certified`.
- **The behaviour layer can establish** the integration rules the source text states: calls under
  conditions, branches that call different components, guard clauses before a call, FluentValidation
  validators and validation attributes, compensating `catch` and `finally` blocks, event handler
  chains, and arguments computed one call level back. **It cannot establish** conditions in other
  forms, values traced further than one call, resilience libraries, middleware and pipelines, or
  whether model binding enforces an attribute (that link is `inferred`). "In play" for an entity or
  a table means the chain reaches it, not that it writes it, so such a link is `inferred`.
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
`ontology: components/<codebase>/components/BookingManager.md — call:BookingManager.Book->PricingEngine.Price (declared, Managers/BookingManager.cs:34)`,
or, for a state rule, with its rule id and provenance:
`ontology: domain/<codebase>/entities/Order.md — transition:Order.Status->Submitted@OrderAccess.Submit (declared, Access/OrderAccess.cs:29)`,
or, for an integration rule, with its rule id and provenance:
`ontology: behaviour/<codebase>/operations/OrderManager.Place.md — gate:OrderManager.Place->ReviewAccess.Flag#7271d49c (declared, Managers/OrderManager.cs:50)`,
or, for a rule or a difference that an agent read, with its id or key:
`ontology: rules/<codebase>/rules.md — R-12 (inferred, src/Managers/OrderManager.cs:50)`.
Quote only the rows the finding needs; never copy whole pages or `schema.json` into the bundle.

## When the work changes a data store

Phase 04 names, in the Implementation Plan, each data store whose structure the change alters
(new or dropped tables or columns, changed keys, foreign keys or their actions). Phase 05 records
a structural change outside that list as a deviation. Phase 06 reports, among the results, that the ontology of those data stores
is now stale and that the person can regenerate it with `/speccen:arch-ontology-data-store`.
Likewise, when the change adds, removes or rewires components, operations or data access in a
codebase the components layer describes, Phase 06 reports that layer as stale
(`/speccen:arch-ontology-components`). When the change alters how an entity's state is written,
guarded, saved, filtered or raised as an event, Phase 06 reports the domain layer as stale
(`/speccen:arch-ontology-components-domain`). When the change alters a call between components, a
condition or guard clause around a call, a validator, a `catch` or `finally` block around a call, or
an event handler, Phase 06 reports the behaviour layer as stale
(`/speccen:arch-ontology-components-behaviour`). When the change alters a component, a service, a route or an API call of the frontend, Phase 06 reports the
frontend layer as stale (`/speccen:arch-ontology-frontend`). When the change alters a rule, a comment or a file that a proof of the rules layer
names, Phase 06 reports the rules layer as stale (`/speccen:arch-ontology-rules-reading`). When the change adds or removes a table, or changes what
writes one, Phase 06 reports the data meaning layer as stale (`/speccen:arch-ontology-data-meaning`). When the change adds or removes a part of the
system or a relation between two parts, Phase 06 reports the system map as stale (`/speccen:arch-ontology-system-map`). No phase regenerates any of them.

## When it is missing or incomplete

No ontology, or no data store or codebase for the system in question, is not a finding and not a gap to
fill: the phase works from the code as it always has. A phase may mention in its open items that
an ontology of that data store would help, once, and never as a blocker.
