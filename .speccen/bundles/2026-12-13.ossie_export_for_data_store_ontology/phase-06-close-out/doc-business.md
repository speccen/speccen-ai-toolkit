---
type: Doc
audience: business
expandable: true
status: COMPLETE
description: A person who maps a database with speccen now also gets ossie.json, which tools that read Apache Ossie can import
---

# ossie export for data store ontology — Business Process & Experience (seed)

## Capability
- A mapped database now has one more file: `ossie.json`, an Apache Ossie semantic model.
- Tools that read Ossie can import the tables, views, columns, keys and declared relations.
- Intent: [Phase 04 business seed](../phase-04-specification/doc-business.md). The delivered capability matches the intent.

## Business Process (end to end)
1. A person runs `/speccen:arch-ontology-data-store` on a SQL Server or PostgreSQL database.
2. speccen reads the catalog and writes the data-store files. `ossie.json` is one of them.
3. The person gives `ossie.json` to a tool that reads Ossie, or keeps it for a later business layer.

## Where It Surfaces (UI/UX)
- No new screen. The file is in `.speccen/architecture/ontology/data-stores/<database>/`.
- The ontology index and the data-store summary link the file.

## What Changes for the User
- Before: only speccen scripts and people could read the map.
- After: tools that read Ossie can also read the map.

## Not Included
- No metrics, no business terms, no guessed relations.
- No import of Ossie files into speccen.
- No change to `schema.json`, to the data probe or to the diagram page.
