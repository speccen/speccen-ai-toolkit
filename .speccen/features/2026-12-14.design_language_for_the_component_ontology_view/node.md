---
id: 2026-12-14.design_language_for_the_component_ontology_view
kind: feature
work-kind: refactoring
status: active
evidence: confirmed
created: 2026-12-14T13:30:23Z
updated: 2026-12-14T13:37:00Z
date: 2026-12-14T13:30:23Z
touches: [system-ontology, arch-ontology-components, readme]
produced: []
builds-on: [2026-12-13.service_contract_and_navigation_for_the_component_ontology_view]
specification: ./specification.html
tests: ./test-register.md
---

# design language for the component ontology view

[Index](../../index.md)

---

|     | Info |
| --- | --- |
| **What** | A taxonomy role can carry a validated `style` (`fill`, exactly `#RRGGBB`); `components.json` gets the additive key `role_styles`; the default taxonomy gains `ClientApi` (controllers, endpoints) and `Generic` (no default rule) and the legend colours; the components view fills each box with its role colour (text black or white by contrast), draws tables as rectangles in the data colour (the Architect overrode the cylinder in review), shows a Roles legend and a coloured minimap |
| **Outcome** | 93 tests pass (10 new: 1 safety-net, 9 proof-1, level light); layout unchanged; sample controllers reclassified as ClientApi; 7 binding placeholder ADRs and 22 delegated decisions await the Architect's review (DD-12 overridden); graduation proposal pending |
| **Open** | A schema abstraction is drawn as a cylinder (the Architect); the view has no schema node yet — a later feature |
| **Touches** | system-ontology, arch-ontology-components, readme |
| **Origin bundle** | bundles/2026-12-14.design_language_for_the_component_ontology_view (disposable; this node is the durable residue) |

| Related | |
| --- | --- |
| **Builds on** | [2026-12-13.service_contract_and_navigation_for_the_component_ontology_view](../2026-12-13.service_contract_and_navigation_for_the_component_ontology_view/node.md) |
| **Specification** | [specification.html](./specification.html) — intent |
| **Tests** | [test-register.md](./test-register.md) — every test, its class and its runs |
| **Produced** | none yet — the graduation proposal is pending the Architect's decision |
