---
type: Doc
audience: executive
intent: evolution-gap
basis: rule-triggered
expandable: true
status: AWAITING ARCHITECT REVIEW
description: The system ontology can hold only one layer today; a second layer needs a shared, layer-aware index first
---

# code layer of the system ontology — Evolution Gap (seed)

> Provisional — based on current-state analysis, before solution decisions are made.
> Scoped to this feature's specifications. This is not a "modernization" statement.

## What The System Must Become
- The system ontology must hold more than one layer: the data stores, the code, and later the business capabilities.
- An agent and a person must find every layer from one entry point.

## What Is Missing Today
- The entry point of the ontology knows only data stores. Each data-store run rebuilds it and keeps only data stores.
- The entry point says that nothing in the ontology is inferred. The code layer records inferred links.
- The project store counts only data stores in its ontology line.

## Business Consequence Of The Gap
- Without a change, a new layer is hidden or erased at the next data-store run.
- The business layer cannot start until the ontology can list more than one layer.

## Basis (evidence)
- Missing seam on the required path → `ontology_files.build_index` rebuilds `index.md` with a "Data stores" section only (`skills/arch/arch-ontology-data-store/scripts/ontology_files.py:358`).
- Missing seam → `INDEX_INTRO`: "nothing here is inferred" (`ontology_files.py:339`).
- Missing seam → `durable-store.md`, "The System ontology section": `<N>` counts folders in `architecture/ontology/data-stores/` only.
