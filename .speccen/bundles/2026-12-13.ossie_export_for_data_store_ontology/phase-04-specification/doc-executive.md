---
type: Doc
audience: executive
expandable: true
status: COMPLETE
description: The data-store map of a system becomes readable by semantic-layer tools through the open Apache Ossie format
---

# ossie export for data store ontology — Business Outcome Brief (intent, seed)

## Capability To Be Delivered
- speccen writes each mapped database in the open Apache Ossie format, next to its own format.
- Other tools that read Ossie can then use the same map without a custom converter.

## Risk Delta (expected)
- Risk this closes: a speccen-only format that no other tool reads.
- Risk accepted: Ossie 0.3.0.dev0 is not a final release. A later Ossie version can need a small update.

## What It Will Unblock
- A later business capability layer can refer to the database through a standard model.
- Semantic-layer and text-to-SQL tools (for example NVIDIA Auto Ontology) can import the map.

## Scope Note
- TCO / cost / budget: out of scope for this feature-level brief.
