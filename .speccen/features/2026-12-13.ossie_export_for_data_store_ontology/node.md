---
id: 2026-12-13.ossie_export_for_data_store_ontology
kind: feature
work-kind: feature
status: active
evidence: confirmed
created: 2026-12-13T10:11:01Z
updated: 2026-12-13T10:11:01Z
date: 2026-12-13T10:11:01Z
touches: [system-ontology, arch-ontology-data-store, readme]
produced: []
specification: ./specification.html
tests: ./test-register.md
---

# ossie export for data store ontology

[Index](../../index.md)

---

|     | Info |
| --- | --- |
| **What** | `arch-ontology-data-store` also writes each data store as an Apache Ossie `0.3.0.dev0` semantic model, `ossie.json`, derived from `schema.json` (which stays the source of truth): datasets, fields with Ossie data types, declared keys, relationships from declared foreign keys; no metrics |
| **Outcome** | Commits f23e509, a301a76; 50 tests pass (10 new); the official Ossie validator passes on the sample, the fixture export and a name-collision document; 5 binding decisions wait as PENDING ADRs in the bundle |
| **Touches** | system-ontology, arch-ontology-data-store, readme |
| **Origin bundle** | bundles/2026-12-13.ossie_export_for_data_store_ontology (disposable; this node is the durable residue) |

| Related | |
| --- | --- |
| **Specification** | [specification.html](./specification.html) — intent |
| **Tests** | [test-register.md](./test-register.md) — every test, its class and its runs |
