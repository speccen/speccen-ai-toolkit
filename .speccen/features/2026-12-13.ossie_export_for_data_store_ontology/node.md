---
id: 2026-12-13.ossie_export_for_data_store_ontology
kind: feature
work-kind: feature
status: active
evidence: confirmed
created: 2026-12-13T10:11:01Z
updated: 2026-12-13T12:55:22Z
date: 2026-12-13T10:11:01Z
touches: [system-ontology, arch-ontology-data-store, readme]
produced: [2026-12-13.schema_json_stays_source, 2026-12-13.ossie_version_0_3_0_dev0, 2026-12-13.ossie_file_json_next_to_schema, 2026-12-13.ossie_names, 2026-12-13.ossie_validation_without_dependency, 2026-12-13.validate_third_party_format_with_vendored_schema, 2026-12-13.scenario_example_values_come_from_the_fixture]
specification: ./specification.html
tests: ./test-register.md
reference: ./reference.html
---

# ossie export for data store ontology

[Index](../../index.md)

---

|     | Info |
| --- | --- |
| **What** | `arch-ontology-data-store` also writes each data store as an Apache Ossie `0.3.0.dev0` semantic model, `ossie.json`, derived from `schema.json` (which stays the source of truth): datasets, fields with Ossie data types, declared keys, relationships from declared foreign keys; no metrics |
| **Outcome** | Commits f23e509, a301a76; 50 tests pass (10 new); the official Ossie validator passes on the sample, the fixture export and a name-collision document; 5 binding decisions decided by the Architect and graduated |
| **Touches** | system-ontology, arch-ontology-data-store, readme |
| **Origin bundle** | bundles/2026-12-13.ossie_export_for_data_store_ontology (disposable; this node is the durable residue) |

| Related | |
| --- | --- |
| **Reference** | [reference.html](./reference.html) — outcome |
| **Specification** | [specification.html](./specification.html) — intent |
| **Tests** | [test-register.md](./test-register.md) — every test, its class and its runs |
| **Produced** | [2026-12-13.schema_json_stays_source](../../decisions/2026-12-13.schema_json_stays_source.md), [2026-12-13.ossie_version_0_3_0_dev0](../../decisions/2026-12-13.ossie_version_0_3_0_dev0.md), [2026-12-13.ossie_file_json_next_to_schema](../../decisions/2026-12-13.ossie_file_json_next_to_schema.md), [2026-12-13.ossie_names](../../decisions/2026-12-13.ossie_names.md), [2026-12-13.ossie_validation_without_dependency](../../decisions/2026-12-13.ossie_validation_without_dependency.md) — decisions; [2026-12-13.validate_third_party_format_with_vendored_schema](../../lessons/2026-12-13.validate_third_party_format_with_vendored_schema.md), [2026-12-13.scenario_example_values_come_from_the_fixture](../../lessons/2026-12-13.scenario_example_values_come_from_the_fixture.md) — lessons |
