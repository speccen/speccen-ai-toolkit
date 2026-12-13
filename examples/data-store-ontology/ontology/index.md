---
type: "Index"
kind: "ontology"
description: "Entry point of the system ontology: its layers and what each holds"
---

# System ontology

The system ontology: declared facts about this system, written for agents and people. Each layer
is plain files derived from a source of truth; nothing here is inferred.

## How to use it

- **Start here**, then open only what the task needs: a data store's `summary.md` lists every
  table and foreign key — or, when its frontmatter says `split: "by-schema"`, lists the schemas
  and the links between them, with each schema's tables and foreign keys in
  `summary-<schema>.md`; `tables/<schema>.<table>.md` holds one table's columns, keys and
  relations (both directions). Load table pages, not `schema.json`, unless you need everything.
- **For scripts**, read `schema.json` (format `speccen.ontology.data-store/1`).
- **For semantic-layer tools**, read `ossie.json`: the same structure as an Apache Ossie
  0.3.0.dev0 semantic model, derived from `schema.json` (datasets, fields, keys, relationships).
- **For people**, open `view.html`: a browsable diagram in one file.
- **Facts, not meaning.** A column named like another table's key is not a relationship unless a
  foreign key says so. Row counts are engine estimates. Regenerate with
  `/speccen:arch-ontology-data-store`; never edit these files by hand.

## Data stores

| Data store | Engine | Schemas | Tables | Views | Foreign keys | Files |
|---|---|---:|---:|---:|---:|---|
| [`harbour_events`](data-stores/harbour_events/summary.md) | PostgreSQL 17.2 | 4 | 24 | 2 | 34 | [summary](data-stores/harbour_events/summary.md) · [tables](data-stores/harbour_events/tables/) · [schema.json](data-stores/harbour_events/schema.json) · [view](data-stores/harbour_events/view.html) · [ossie.json](data-stores/harbour_events/ossie.json) |
