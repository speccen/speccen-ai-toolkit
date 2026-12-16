---
id: 2026-12-16.service_contract_sidebar_and_consumer_highlighting_for_the_component_ontology_view
kind: feature
work-kind: feature
status: active
evidence: confirmed
created: 2026-12-16T06:38:40Z
updated: 2026-12-16T06:38:40Z
date: 2026-12-16T06:38:40Z
touches: [system-ontology, arch-ontology-components]
produced: []
builds-on: [2026-12-14.design_language_for_the_component_ontology_view]
specification: ./specification.html
tests: ./test-register.md
---

# service contract sidebar and consumer highlighting for the component ontology view

[Index](../../index.md)

---

|     | Info |
| --- | --- |
| **What** | `components.json` gets the additive key `method_chains` (a trace chain for every contract method and operation; `chains` unchanged); the components view's sidebar lists every component's service contract by role in groups that start open, with no Operations section; any method traces (`#o=` takes any method; the view falls back to `chains` for older files); a click on a component box marks its direct callers and the edges from them |
| **Outcome** | 98 tests pass (5 new proof-1, level light); sample: 37 traceable methods (was 9 operations); 2 local deviations decided under delegation |
| **Open** | Binding ADRs `2026-12-16.chain_for_every_contract_method` and `2026-12-16.method_chains_key` are PENDING; DD-6, DD-7, DD-12 are MATERIAL — unconfirmed; graduation proposal pending (autonomous run) |
| **Touches** | system-ontology, arch-ontology-components |
| **Origin bundle** | bundles/2026-12-16.service_contract_sidebar_and_consumer_highlighting_for_the_component_ontology_view (disposable; this node is the durable residue) |

| Related | |
| --- | --- |
| **Builds on** | [2026-12-14.design_language_for_the_component_ontology_view](../2026-12-14.design_language_for_the_component_ontology_view/node.md) |
| **Specification** | [specification.html](./specification.html) — intent |
| **Tests** | [test-register.md](./test-register.md) — every test, its class and its runs |
| **Produced** | none yet — the graduation proposal is pending |
