---
id: 2026-12-14.design_language_for_the_component_ontology_view
kind: feature
work-kind: refactoring
status: active
evidence: confirmed
created: 2026-12-14T13:30:23Z
updated: 2026-12-14T13:53:36Z
date: 2026-12-14T13:30:23Z
touches: [system-ontology, arch-ontology-components, readme]
produced: [2026-12-14.role_style_in_taxonomy, 2026-12-14.style_values_validated, 2026-12-14.style_is_optional, 2026-12-14.format_changes_stay_additive, 2026-12-14.client_api_role, 2026-12-14.generic_role, 2026-12-14.legend_items_in_the_design_language, 2026-12-14.viewer_or_taxonomy_change_makes_the_sample_stale, 2026-12-14.validate_a_value_with_fullmatch]
builds-on: [2026-12-13.service_contract_and_navigation_for_the_component_ontology_view]
specification: ./specification.html
reference: ./reference.html
tests: ./test-register.md
---

# design language for the component ontology view

[Index](../../index.md)

---

|     | Info |
| --- | --- |
| **What** | A taxonomy role can carry a validated `style` (`fill`, exactly `#RRGGBB`); `components.json` gets the additive key `role_styles`; the default taxonomy gains `ClientApi` (controllers, endpoints) and `Generic` (no default rule) and the legend colours; the components view fills each box with its role colour (text black or white by contrast), draws tables as rectangles in the data colour (the Architect overrode the cylinder in review), shows a Roles legend and a coloured minimap |
| **Outcome** | 93 tests pass (10 new: 1 safety-net, 9 proof-1, level light); layout unchanged; sample controllers reclassified as ClientApi; 7 binding decisions decided by the Architect in review and graduated, 2 lessons; DD-12 overridden (tables are rectangles) |
| **Open** | A schema abstraction is drawn as a cylinder (the Architect); the view has no schema node yet — a later feature |
| **Touches** | system-ontology, arch-ontology-components, readme |
| **Origin bundle** | bundles/2026-12-14.design_language_for_the_component_ontology_view (disposable; this node is the durable residue) |

| Related | |
| --- | --- |
| **Builds on** | [2026-12-13.service_contract_and_navigation_for_the_component_ontology_view](../2026-12-13.service_contract_and_navigation_for_the_component_ontology_view/node.md) |
| **Specification** | [specification.html](./specification.html) — intent |
| **Reference** | [reference.html](./reference.html) — outcome |
| **Tests** | [test-register.md](./test-register.md) — every test, its class and its runs |
| **Produced** | [2026-12-14.role_style_in_taxonomy](../../decisions/2026-12-14.role_style_in_taxonomy.md), [2026-12-14.style_values_validated](../../decisions/2026-12-14.style_values_validated.md), [2026-12-14.style_is_optional](../../decisions/2026-12-14.style_is_optional.md), [2026-12-14.format_changes_stay_additive](../../decisions/2026-12-14.format_changes_stay_additive.md), [2026-12-14.client_api_role](../../decisions/2026-12-14.client_api_role.md), [2026-12-14.generic_role](../../decisions/2026-12-14.generic_role.md), [2026-12-14.legend_items_in_the_design_language](../../decisions/2026-12-14.legend_items_in_the_design_language.md) — decisions; [2026-12-14.viewer_or_taxonomy_change_makes_the_sample_stale](../../lessons/2026-12-14.viewer_or_taxonomy_change_makes_the_sample_stale.md), [2026-12-14.validate_a_value_with_fullmatch](../../lessons/2026-12-14.validate_a_value_with_fullmatch.md) — lessons |
