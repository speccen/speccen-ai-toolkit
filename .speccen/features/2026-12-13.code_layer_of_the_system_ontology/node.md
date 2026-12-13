---
id: 2026-12-13.code_layer_of_the_system_ontology
kind: feature
work-kind: feature
status: active
evidence: confirmed
created: 2026-12-13T12:21:07Z
updated: 2026-12-13T12:21:07Z
date: 2026-12-13T12:21:07Z
touches: [system-ontology, arch-ontology-components, arch-ontology-data-store, governing-workflow, readme]
produced: []
specification: ./specification.html
tests: ./test-register.md
---

# code layer of the system ontology

[Index](../../index.md)

---

|     | Info |
| --- | --- |
| **What** | New skill `arch-ontology-components`: maps a .NET / EF Core codebase by a pluggable taxonomy (IDesign default) into components, operations, call chains, the models exchanged between components (properties, attributes, defaults), and links to EF Core entities, data-store tables and columns and external APIs — each with `file:line` and a provenance (declared, inferred, certified); a self-contained view; a shared, layer-aware ontology index |
| **Outcome** | PR #49 merged (26.1213.3); 72 tests pass (22 new); sample: 17 components, 9 operations, 25 models; 9 binding ADRs decided by the Architect; graduation proposal pending |
| **Touches** | system-ontology, arch-ontology-components, arch-ontology-data-store, governing-workflow, readme |
| **Origin bundle** | bundles/2026-12-13.code_layer_of_the_system_ontology (disposable; this node is the durable residue) |

| Related | |
| --- | --- |
| **Specification** | [specification.html](./specification.html) — intent |
| **Tests** | [test-register.md](./test-register.md) — every test, its class and its runs |
| **Produced** | none yet — the graduation proposal is pending |
