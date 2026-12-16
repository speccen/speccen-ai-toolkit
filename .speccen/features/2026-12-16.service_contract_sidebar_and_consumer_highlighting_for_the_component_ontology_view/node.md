---
id: 2026-12-16.service_contract_sidebar_and_consumer_highlighting_for_the_component_ontology_view
kind: feature
work-kind: feature
status: active
evidence: confirmed
created: 2026-12-16T06:38:40Z
updated: 2026-12-16T06:48:54Z
date: 2026-12-16T06:38:40Z
touches: [system-ontology, arch-ontology-components]
produced: [2026-12-16.chain_for_every_contract_method, 2026-12-16.method_chains_key]
builds-on: [2026-12-14.design_language_for_the_component_ontology_view]
specification: ./specification.html
reference: ./reference.html
tests: ./test-register.md
---

# service contract sidebar and consumer highlighting for the component ontology view

[Index](../../index.md)

---

|     | Info |
| --- | --- |
| **What** | `components.json` gets the additive key `method_chains` (a trace chain for every contract method and operation; `chains` unchanged); the components view's sidebar lists every component's service contract by role in groups that start open, with no Operations section; any method traces (`#o=` takes any method; the view falls back to `chains` for older files); a click on a component box marks its direct callers and the edges from them |
| **Outcome** | 98 tests pass (5 new proof-1, level light); sample: 37 traceable methods (was 9 operations); 2 local deviations decided under delegation; 2 binding decisions decided by the Architect in review and graduated |
| **Open** | none — the Architect decided both binding ADRs, adopted all 18 delegated decisions and the graduation proposal in review (2026-12-16) |
| **Touches** | system-ontology, arch-ontology-components |
| **Origin bundle** | bundles/2026-12-16.service_contract_sidebar_and_consumer_highlighting_for_the_component_ontology_view (disposable; this node is the durable residue) |

| Related | |
| --- | --- |
| **Builds on** | [2026-12-14.design_language_for_the_component_ontology_view](../2026-12-14.design_language_for_the_component_ontology_view/node.md) |
| **Specification** | [specification.html](./specification.html) — intent |
| **Reference** | [reference.html](./reference.html) — outcome |
| **Tests** | [test-register.md](./test-register.md) — every test, its class and its runs |
| **Produced** | [2026-12-16.chain_for_every_contract_method](../../decisions/2026-12-16.chain_for_every_contract_method.md), [2026-12-16.method_chains_key](../../decisions/2026-12-16.method_chains_key.md) — decisions |
