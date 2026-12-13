---
id: 2026-12-13.service_contract_and_navigation_for_the_component_ontology_view
kind: feature
work-kind: feature
status: active
evidence: confirmed
created: 2026-12-13T20:18:29Z
updated: 2026-12-13T20:31:14Z
date: 2026-12-13T20:18:29Z
touches: [system-ontology, arch-ontology-components, governing-workflow, readme]
produced: [2026-12-13.service_contract_for_every_component, 2026-12-13.contract_method_record, 2026-12-13.additive_components_format, 2026-12-13.view_logic_tested_with_node, 2026-12-13.check_a_generated_sample_for_empty_collections]
builds-on: [2026-12-13.code_layer_of_the_system_ontology]
specification: ./specification.html
reference: ./reference.html
tests: ./test-register.md
---

# service contract and navigation for the component ontology view

[Index](../../index.md)

---

|     | Info |
| --- | --- |
| **What** | The components layer records every component's service contract — the methods of the codebase interfaces its class implements, else its public methods (`inferred`) — each with a full signature (ordered parameters with modifier, default and models; return type, unwrapped, async), added under format `/1`; operations and calls carry the signature; component pages show it; the components view gets Names / Contract / Signatures levels, a minimap and the data-store view's navigation |
| **Outcome** | 83 tests pass (11 new); sample: 37 contract methods over 17 components; 4 binding decisions decided by the Architect and graduated, 1 lesson |
| **Touches** | system-ontology, arch-ontology-components, governing-workflow, readme |
| **Origin bundle** | bundles/2026-12-13.service_contract_and_navigation_for_the_component_ontology_view (disposable; this node is the durable residue) |

| Related | |
| --- | --- |
| **Builds on** | [2026-12-13.code_layer_of_the_system_ontology](../2026-12-13.code_layer_of_the_system_ontology/node.md) |
| **Specification** | [specification.html](./specification.html) — intent |
| **Reference** | [reference.html](./reference.html) — outcome |
| **Tests** | [test-register.md](./test-register.md) — every test, its class and its runs |
| **Produced** | [2026-12-13.service_contract_for_every_component](../../decisions/2026-12-13.service_contract_for_every_component.md), [2026-12-13.contract_method_record](../../decisions/2026-12-13.contract_method_record.md), [2026-12-13.additive_components_format](../../decisions/2026-12-13.additive_components_format.md), [2026-12-13.view_logic_tested_with_node](../../decisions/2026-12-13.view_logic_tested_with_node.md) — decisions; [2026-12-13.check_a_generated_sample_for_empty_collections](../../lessons/2026-12-13.check_a_generated_sample_for_empty_collections.md) — lesson |
