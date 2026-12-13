---
id: 2026-12-13.code_layer_of_the_system_ontology
kind: feature
work-kind: feature
status: active
evidence: confirmed
created: 2026-12-13T12:21:07Z
updated: 2026-12-13T12:27:00Z
date: 2026-12-13T12:21:07Z
touches: [system-ontology, arch-ontology-components, arch-ontology-data-store, governing-workflow, readme]
produced: [2026-12-13.taxonomy_pluggable, 2026-12-13.provenance_on_every_link, 2026-12-13.code_layer_stdlib_scanner, 2026-12-13.layer_aware_ontology_index, 2026-12-13.store_line_counts_every_layer, 2026-12-13.configuration_values_never_recorded, 2026-12-13.taxonomy_file_format, 2026-12-13.certification_file, 2026-12-13.code_layer_layout, 2026-12-13.realistic_sample_finds_what_fixtures_miss, 2026-12-13.compare_decision_text_with_the_build]
specification: ./specification.html
reference: ./reference.html
tests: ./test-register.md
---

# code layer of the system ontology

[Index](../../index.md)

---

|     | Info |
| --- | --- |
| **What** | New skill `arch-ontology-components`: maps a .NET / EF Core codebase by a pluggable taxonomy (IDesign default) into components, operations, call chains, the models exchanged between components (properties, attributes, defaults), and links to EF Core entities, data-store tables and columns and external APIs — each with `file:line` and a provenance (declared, inferred, certified); a self-contained view; a shared, layer-aware ontology index |
| **Outcome** | PR #49 merged (26.1213.3); 72 tests pass (22 new); sample: 17 components, 9 operations, 25 models; 9 binding decisions decided by the Architect and graduated, 2 lessons |
| **Touches** | system-ontology, arch-ontology-components, arch-ontology-data-store, governing-workflow, readme |
| **Origin bundle** | bundles/2026-12-13.code_layer_of_the_system_ontology (disposable; this node is the durable residue) |

| Related | |
| --- | --- |
| **Specification** | [specification.html](./specification.html) — intent |
| **Reference** | [reference.html](./reference.html) — outcome |
| **Tests** | [test-register.md](./test-register.md) — every test, its class and its runs |
| **Produced** | [2026-12-13.taxonomy_pluggable](../../decisions/2026-12-13.taxonomy_pluggable.md), [2026-12-13.provenance_on_every_link](../../decisions/2026-12-13.provenance_on_every_link.md), [2026-12-13.code_layer_stdlib_scanner](../../decisions/2026-12-13.code_layer_stdlib_scanner.md), [2026-12-13.layer_aware_ontology_index](../../decisions/2026-12-13.layer_aware_ontology_index.md), [2026-12-13.store_line_counts_every_layer](../../decisions/2026-12-13.store_line_counts_every_layer.md), [2026-12-13.configuration_values_never_recorded](../../decisions/2026-12-13.configuration_values_never_recorded.md), [2026-12-13.taxonomy_file_format](../../decisions/2026-12-13.taxonomy_file_format.md), [2026-12-13.certification_file](../../decisions/2026-12-13.certification_file.md), [2026-12-13.code_layer_layout](../../decisions/2026-12-13.code_layer_layout.md) — decisions; [2026-12-13.realistic_sample_finds_what_fixtures_miss](../../lessons/2026-12-13.realistic_sample_finds_what_fixtures_miss.md), [2026-12-13.compare_decision_text_with_the_build](../../lessons/2026-12-13.compare_decision_text_with_the_build.md) — lessons |
