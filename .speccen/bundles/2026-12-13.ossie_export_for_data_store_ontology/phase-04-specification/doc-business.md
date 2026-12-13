---
type: Doc
audience: business
expandable: true
status: COMPLETE
description: A person who maps a database with speccen also gets an Ossie file that other tools can import
---

# ossie export for data store ontology — Business Process & Experience (intent, seed)

## Capability
- A mapped database gets one more file: `ossie.json`, an Apache Ossie semantic model.
- The file holds the tables, views, columns, keys and declared relations. It holds no business meaning.

## Business Process (end to end, intended)
1. A person runs `/speccen:arch-ontology-data-store` on a SQL Server or PostgreSQL database.
2. speccen reads the database catalog and writes the data-store files, `ossie.json` included.
3. The person gives `ossie.json` to a tool that reads Ossie, or keeps it for a later business layer.

## Where It Will Surface (UI/UX)
- No new screen. The file is in `.speccen/architecture/ontology/data-stores/<database>/`.
- The ontology index and the data-store summary link the file.

## What Will Change For The User
- Before: the map was readable only by speccen scripts and people.
- After: tools that read Ossie can also read the map.

## Not Included
- No metrics, no business terms, no guessed relations.
- No import of Ossie files into speccen.
- No change to `schema.json`, to the data probe or to the diagram page.
