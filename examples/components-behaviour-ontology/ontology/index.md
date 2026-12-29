---
type: "Index"
kind: "ontology"
description: "Entry point of the system ontology: its layers and what each holds"
---

# System ontology

The system ontology: facts about this system, written for agents and people, in layers. Each layer
is plain files derived from a source of truth. Every link states its provenance: `declared` (read
from the source, with its location), `inferred` (derived by a rule or a convention, with its
reason) or `certified` (confirmed by a person).

## How to use it

- **Start here**, then open only what the task needs.
- **Data stores:** a data store's `summary.md` lists every table and foreign key — or, when its
  frontmatter says `split: "by-schema"`, lists the schemas and the links between them, with each
  schema's tables and foreign keys in `summary-<schema>.md`; `tables/<schema>.<table>.md` holds one
  table's columns, keys and relations (both directions). Load table pages, not `schema.json`,
  unless you need everything. Data-store facts are all `declared` by the database catalog.
- **Components:** a codebase's `summary.md` lists its components by role, its operations and the tables
  and external APIs each operation reaches; `components/<Name>.md` holds one component's
  operations, calls in and out, and data and API links, each with its provenance and location;
  `models/<Name>.md` holds one model exchanged between components (or an EF Core entity): its
  properties with types and attributes, where it is exchanged, and its entity, table and columns.
- **Domain:** a codebase's domain `summary.md` lists its state rules — lifecycles, transitions,
  cross-field invariants, implicit side effects, hidden visibility, state-dependent behaviour and
  reactions — and what needs attention; `entities/<Entity>.md` holds one entity's state properties and
  every state rule on it, each with where it is enforced and its provenance. A rule's statement is
  an agent's sentence (`inferred`) until the person certifies the rule. The rule format is
  `speccen.ontology.rules/1` (`skills/arch/rule-model.md`).
- **Behaviour:** a codebase's behaviour `summary.md` lists its integration rules — gates, routes,
  rejects, sequences, derived arguments, failures and permissions: the rules that control how one
  component calls the next — and what needs attention; `operations/<Component>.<Operation>.md` explains one operation:
  its steps, the rules that trigger them, the conditions and constraints, and the domain rules and
  data-store constraints in play, each with its provenance.
- **Rules read from code and comments:** an agent read the code and its comments, and wrote the business rules in plain
  English, each with a proof: a file and a text in it. A codebase's `rules.md` lists first the differences, the places where a
  comment or a name says something else than the code does, and then the rules by subject. Each rule is `inferred`. The mark
  "check again" says that the text of a proof is gone. For scripts: `rules.json` (format `speccen.ontology.rules-reading/1`).
  `rules.txt` is the agent's file; build the pages again with `/speccen:arch-ontology-rules-reading`.
- **For scripts**, read `schema.json` (format `speccen.ontology.data-store/1`), `components.json`
  (format `speccen.ontology.components/1`), `domain.json` (format `speccen.ontology.domain/1`) or
  `behaviour.json` (format `speccen.ontology.behaviour/1`).
- **For semantic-layer tools**, read a data store's `ossie.json`: the same structure as an Apache
  Ossie 0.3.0.dev0 semantic model, derived from `schema.json` (datasets, fields, keys, relationships).
- **For people**, open a layer's `view.html`: a browsable diagram in one file.
- **Facts, not meaning.** A column named like another table's key is not a relationship unless a
  foreign key says so; a class named like a role is only `inferred` to play it. Row counts are
  engine estimates. Regenerate with `/speccen:arch-ontology-data-store`,
  `/speccen:arch-ontology-components`, `/speccen:arch-ontology-components-domain` or
  `/speccen:arch-ontology-components-behaviour`; never edit
  generated files by hand (`certified.json`, `classification.json` and `proposals.json` are the
  person's and the agent's).

## Data stores

| Data store | Engine | Schemas | Tables | Views | Foreign keys | Files |
|---|---|---:|---:|---:|---:|---|
| [`harbour_events`](data-stores/harbour_events/summary.md) | PostgreSQL 17.2 | 4 | 24 | 2 | 34 | [summary](data-stores/harbour_events/summary.md) · [tables](data-stores/harbour_events/tables/) · [schema.json](data-stores/harbour_events/schema.json) · [view](data-stores/harbour_events/view.html) · [ossie.json](data-stores/harbour_events/ossie.json) |

## Components

| Codebase | Taxonomy | Data store | Components | Operations | Models | Data links | API links | Files |
|---|---|---|---:|---:|---:|---:|---:|---|
| [`harbour_events`](components/harbour_events/summary.md) | idesign | [`harbour_events`](data-stores/harbour_events/summary.md) | 21 | 16 | 29 | 15 | 3 | [summary](components/harbour_events/summary.md) · [components](components/harbour_events/components/) · [models](components/harbour_events/models/) · [components.json](components/harbour_events/components.json) · [view](components/harbour_events/view.html) |

## Domain

| Codebase | State properties | Lifecycles | Rules | Needs attention | Files |
|---|---:|---:|---:|---:|---|
| [`harbour_events`](domain/harbour_events/summary.md) | 2 | 2 | 23 | 2 | [summary](domain/harbour_events/summary.md) · [entities](domain/harbour_events/entities/) · [domain.json](domain/harbour_events/domain.json) · [view](domain/harbour_events/view.html) |

## Behaviour

| Codebase | Operations | Rules | Gates | Routes | Rejects | Sequences | Derived | Failures | Permissions | Needs attention | Files |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| [`harbour_events`](behaviour/harbour_events/summary.md) | 16 | 35 | 1 | 0 | 9 | 2 | 12 | 7 | 4 | 4 | [summary](behaviour/harbour_events/summary.md) · [operations](behaviour/harbour_events/operations/) · [behaviour.json](behaviour/harbour_events/behaviour.json) · [view](behaviour/harbour_events/view.html) |

## Rules read from code and comments

| Codebase | Subjects | Rules | Differences | Check again | Files |
|---|---:|---:|---:|---:|---|
| [`harbour_events`](rules/harbour_events/rules.md) | 3 | 7 | 3 | 0 | [rules](rules/harbour_events/rules.md) · [rules.json](rules/harbour_events/rules.json) · [view](rules/harbour_events/view.html) |
