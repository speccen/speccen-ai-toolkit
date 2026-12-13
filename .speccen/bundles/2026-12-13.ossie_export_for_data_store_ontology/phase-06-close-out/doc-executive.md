---
type: Doc
audience: executive
expandable: true
status: COMPLETE
description: The data-store map of a system is now also written in the open Apache Ossie format
---

# ossie export for data store ontology — Business Outcome Brief (seed)

## Capability Delivered
- speccen writes each mapped database in the open Apache Ossie format, next to its own format.
- Tools that read Ossie can use the same map without a custom converter.
- Intent: [Phase 04 executive seed](../phase-04-specification/doc-executive.md). Delivered as intended.

## Risk Delta
- Closed: the map was in a speccen-only format.
- Accepted: Ossie 0.3.0.dev0 is not a final release. A later Ossie version can need a small update.
- Open for review: five decisions wait for the Architect (for example the Ossie version and the naming rules).

## What It Unblocks
- A later business capability layer can refer to the database through a standard model.
- Semantic-layer and text-to-SQL tools can import the map.

## Scope Note
- TCO / cost / budget: out of scope for this feature-level brief.
